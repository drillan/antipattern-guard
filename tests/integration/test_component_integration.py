"""コンポーネント間統合テスト - 理想実装

CRITICAL原則適用:
- C010: TDD必須 - Red-Green-Refactor
- C004: 理想実装ファースト - 最高品質テスト一括実装
- C009: 妥協実装絶対禁止 - 段階的改善禁止
- C011: データ正確性絶対遵守 - 一次データ推測禁止
- C002: エラー迂回絶対禁止 - 完全エラーハンドリング
"""

import time
import asyncio
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from antipattern_guard.core.models import (
    AnalysisResult,
    FileAnalysisResult,
    Violation,
)
from antipattern_guard.core.orchestrator import AnalysisOrchestrator
from antipattern_guard.utils.config import ConfigGenerator
from antipattern_guard.utils.directory import DirectoryManager
from antipattern_guard.utils.output import OutputManager
from antipattern_guard.utils.prompt_manager import PromptManager


@pytest.fixture
def integrated_setup(tmp_path):
    """統合テストセットアップ（全テストクラス共通）"""
    project_root = tmp_path / "test_project"
    project_root.mkdir()

    # テストファイル作成
    test_file1 = project_root / "test1.py"
    test_file1.write_text("print('Hello World')\n", encoding="utf-8")

    test_file2 = project_root / "test2.py"
    test_file2.write_text("def test(): pass\n", encoding="utf-8")

    # コンポーネントの初期化
    config = {
        "include_patterns": ["*.py"],
        "exclude_patterns": [],
        "cache": {"enabled": True, "ttl": 3600, "directory": str(tmp_path / "cache")},
    }

    orchestrator = AnalysisOrchestrator(config)
    file_handler = orchestrator.file_handler  # 作成されたfile_handlerを取得

    return orchestrator, file_handler, project_root, [test_file1, test_file2]


@pytest.fixture
def sample_rules(tmp_path):
    """サンプルルールファイル"""
    rules_dir = tmp_path / "rules"
    rules_dir.mkdir()

    rule_file = rules_dir / "sample_rule.md"
    rule_file.write_text(
        """
# Sample Rule

## Description
This is a sample rule for testing.

## Examples
- Avoid using default values
- Proper error handling
""",
        encoding="utf-8",
    )

    return rule_file


class TestOrchestratorFileHandlerIntegration:
    """Orchestrator-FileHandler統合テスト"""

    def test_orchestrator_uses_file_handler_for_discovery(
        self, integrated_setup, sample_rules
    ):
        """Orchestratorがファイル発見にFileHandlerを使用することをテスト"""
        orchestrator, file_handler, project_root, test_files = integrated_setup

        # FileHandlerのdiscover_filesをmockして、実際のファイルディスカバリをテスト
        with patch.object(
            file_handler, "discover_files", return_value=test_files[:2]
        ) as mock_discover:
            # ClaudeInterfaceをmockして実際のAPI呼び出しを回避
            with patch(
                "antipattern_guard.core.orchestrator.ClaudeInterface"
            ) as mock_claude_cls:
                # mock Claude interfaceを設定
                mock_claude = Mock()
                mock_claude_cls.return_value = mock_claude

                # 分析結果をmock
                async def mock_analyze_file(file_path, rules_content, timeout):
                    return FileAnalysisResult(
                        file_path=file_path,
                        violations=[
                            Violation(
                                rule_id="test_rule",
                                line=1,
                                column=1,
                                severity="medium",
                                message="Test violation",
                                matched_text="test context",
                                suggestion="Fix this",
                            )
                        ],
                        analysis_time=0.1,
                        model_used="sonnet",
                        file_size=100,
                        line_count=5,
                    )

                mock_claude.analyze_file = mock_analyze_file

                # analyze_directoryを実行
                result = orchestrator.analyze_directory(
                    dir_path=project_root, rules=[sample_rules], recursive=True
                )

                # アサーション
                assert isinstance(result, AnalysisResult)
                mock_discover.assert_called_once_with(project_root, recursive=True)
                assert (
                    len(result.files) == 2
                )  # mock_discoverで2ファイルを返すように設定
                assert all(isinstance(f, FileAnalysisResult) for f in result.files)

    def test_orchestrator_file_handler_filtering_integration(
        self, integrated_setup, sample_rules
    ):
        """OrchestratorとFileHandlerのフィルタリング統合をテスト"""
        orchestrator, file_handler, project_root, test_files = integrated_setup

        # フィルタ設定済みのOrchestratorを再作成
        filtered_config = {"include_patterns": ["*.py"], "exclude_patterns": ["test_*"]}
        filtered_orchestrator = AnalysisOrchestrator(filtered_config)
        file_handler = filtered_orchestrator.file_handler

        # ClaudeInterfaceをmockして実際のAPI呼び出しを回避
        with patch(
            "antipattern_guard.core.orchestrator.ClaudeInterface"
        ) as mock_claude_cls:
            mock_claude = Mock()
            mock_claude_cls.return_value = mock_claude

            async def mock_analyze_file(file_path, rules_content, timeout):
                return FileAnalysisResult(
                    file_path=file_path,
                    violations=[],
                    analysis_time=0.1,
                    model_used="sonnet",
                    file_size=100,
                    line_count=5,
                )

            mock_claude.analyze_file = mock_analyze_file

            # FileHandlerのdiscover_filesがフィルタを適用することを確認
            with patch.object(file_handler, "discover_files") as mock_discover:
                # フィルタ後のファイルを返すように設定
                filtered_files = [
                    f
                    for f in test_files
                    if f.suffix == ".py" and not f.name.startswith("test_")
                ]
                mock_discover.return_value = filtered_files

                result = filtered_orchestrator.analyze_directory(
                    dir_path=project_root, rules=[sample_rules], recursive=True
                )

                # フィルタリングが正しく動作することを確認
                mock_discover.assert_called_once_with(project_root, recursive=True)
                assert len(result.files) == len(filtered_files)

    def test_orchestrator_file_handler_error_propagation(
        self, integrated_setup, sample_rules
    ):
        """OrchestratorがFileHandlerからのエラーを適切に伝播することをテスト"""
        orchestrator, file_handler, project_root, test_files = integrated_setup

        # FileHandlerがエラーを発生させるように設定
        with patch.object(file_handler, "discover_files") as mock_discover:
            mock_discover.side_effect = FileNotFoundError("Directory not found")

            # Orchestratorがエラーを適切に伝播することを確認
            with pytest.raises(FileNotFoundError, match="Directory not found"):
                orchestrator.analyze_directory(
                    dir_path=project_root, rules=[sample_rules], recursive=True
                )

    def test_orchestrator_file_handler_large_project_integration(
        self, integrated_setup, sample_rules
    ):
        """Orchestratorが大規模プロジェクトでFileHandlerと効率的に連携することをテスト"""
        orchestrator, file_handler, project_root, test_files = integrated_setup

        # 大量のファイルを模擬
        large_file_list = []
        for i in range(100):
            fake_file = project_root / f"file_{i:03d}.py"
            large_file_list.append(fake_file)

        with patch.object(file_handler, "discover_files", return_value=large_file_list):
            # ClaudeInterfaceをmockして実際のAPI呼び出しを回避
            with patch(
                "antipattern_guard.core.orchestrator.ClaudeInterface"
            ) as mock_claude_cls:
                mock_claude = Mock()
                mock_claude_cls.return_value = mock_claude

                async def mock_analyze_file(file_path, rules_content, timeout):
                    return FileAnalysisResult(
                        file_path=file_path,
                        violations=[],
                        analysis_time=0.01,
                        model_used="sonnet",
                        file_size=100,
                        line_count=5,
                    )

                mock_claude.analyze_file = mock_analyze_file

                # 大量ファイルの分析を実行
                result = orchestrator.analyze_directory(
                    dir_path=project_root,
                    rules=[sample_rules],
                    recursive=True,
                    max_workers=2,  # 並列数を制限
                )

                # 結果の検証
                assert isinstance(result, AnalysisResult)
                assert len(result.files) == 100
                assert result.total_time > 0
                assert all(isinstance(f, FileAnalysisResult) for f in result.files)


class TestCLIOrchestratorIntegration:
    """CLI-Orchestrator統合テスト"""

    def test_cli_orchestrator_integration_single_file(
        self, integrated_setup, sample_rules, capsys
    ):
        """CLI-Orchestrator統合：単一ファイル分析"""
        orchestrator, file_handler, project_root, test_files = integrated_setup
        test_file = test_files[0]

        # ClaudeInterfaceをmockして実際のAPI呼び出しを回避
        with patch(
            "antipattern_guard.core.orchestrator.ClaudeInterface"
        ) as mock_claude_cls:
            mock_claude = Mock()
            mock_claude_cls.return_value = mock_claude

            async def mock_analyze_file(file_path, rules_content, timeout):
                return FileAnalysisResult(
                    file_path=file_path,
                    violations=[
                        Violation(
                            rule_id="test_rule",
                            line=10,
                            column=5,
                            severity="medium",
                            message="CLI integration test violation",
                            matched_text="def example_function():",
                            suggestion="Apply best practices",
                        )
                    ],
                    analysis_time=0.2,
                    model_used="sonnet",
                    file_size=200,
                    line_count=10,
                )

            mock_claude.analyze_file = mock_analyze_file

            # CLIから分析実行（有効なモデル名を使用）
            result = orchestrator.analyze_file(
                file_path=test_file,
                rules=[sample_rules],
                model="sonnet",  # 有効なモデル名に修正
            )

            # 結果の検証
            assert isinstance(result, AnalysisResult)
            assert len(result.files) == 1
            assert len(result.files[0].violations) == 1
            assert (
                result.files[0].violations[0].message
                == "CLI integration test violation"
            )

    def test_cli_orchestrator_integration_directory(
        self, integrated_setup, sample_rules, capsys
    ):
        """CLI-Orchestrator統合：ディレクトリ分析"""
        orchestrator, file_handler, project_root, test_files = integrated_setup

        # ClaudeInterfaceをmockして実際のAPI呼び出しを回避
        with patch(
            "antipattern_guard.core.orchestrator.ClaudeInterface"
        ) as mock_claude_cls:
            mock_claude = Mock()
            mock_claude_cls.return_value = mock_claude

            async def mock_analyze_file(file_path, rules_content, timeout):
                return FileAnalysisResult(
                    file_path=file_path,
                    violations=[
                        Violation(
                            rule_id="directory_test_rule",
                            line=1,
                            column=1,
                            severity="low",
                            message=f"Directory integration violation in {file_path.name}",
                            matched_text="# Sample code",
                            suggestion="Review code structure",
                        )
                    ],
                    analysis_time=0.1,
                    model_used="sonnet",
                    file_size=150,
                    line_count=8,
                )

            mock_claude.analyze_file = mock_analyze_file

            # ディレクトリ分析実行（有効なモデル名を使用）
            result = orchestrator.analyze_directory(
                dir_path=project_root,
                rules=[sample_rules],
                recursive=True,
                model="sonnet",  # 有効なモデル名に修正
            )

            # 結果の検証
            assert isinstance(result, AnalysisResult)
            assert len(result.files) > 0
            assert result.total_violations > 0
            assert all(len(f.violations) > 0 for f in result.files)

    def test_cli_orchestrator_output_integration(
        self, integrated_setup, sample_rules, tmp_path, capsys
    ):
        """CLI-Orchestrator-Output統合テスト"""
        orchestrator, file_handler, project_root, test_files = integrated_setup
        test_file = test_files[0]

        # 出力ディレクトリ設定（統一アーキテクチャ）
        from antipattern_guard.core.models import OutputManagerSettings

        output_settings = OutputManagerSettings(output_dir=tmp_path, verbose=False)
        output_manager = OutputManager(output_settings)

        # ClaudeInterfaceをmockして実際のAPI呼び出しを回避
        with patch(
            "antipattern_guard.core.orchestrator.ClaudeInterface"
        ) as mock_claude_cls:
            mock_claude = Mock()
            mock_claude_cls.return_value = mock_claude

            async def mock_analyze_file(file_path, rules_content, timeout):
                return FileAnalysisResult(
                    file_path=file_path,
                    violations=[
                        Violation(
                            rule_id="output_integration_rule",
                            line=15,
                            column=10,
                            severity="high",
                            message="Output integration test violation",
                            matched_text="critical_function()",
                            suggestion="Implement proper error handling",
                        )
                    ],
                    analysis_time=0.3,
                    model_used="sonnet",
                    file_size=300,
                    line_count=15,
                )

            mock_claude.analyze_file = mock_analyze_file

            # 分析実行
            result = orchestrator.analyze_file(
                file_path=test_file,
                rules=[sample_rules],
                model="sonnet",  # 有効なモデル名に修正
            )

            # 出力保存
            saved_path = output_manager.save_result(result)

            # 結果とファイル出力の検証
            assert isinstance(result, AnalysisResult)
            assert len(result.files[0].violations) == 1
            assert saved_path is not None
            assert saved_path.exists()

            # 保存されたファイル内容の検証
            content = saved_path.read_text(encoding="utf-8")
            assert "Output integration test violation" in content
            assert "high" in content


class TestUtilsIntegration:
    """Utils統合テスト"""

    def test_directory_config_integration(self, tmp_path):
        """DirectoryManagerとConfigGeneratorの統合をテスト"""
        # DirectoryManagerの初期化
        from antipattern_guard.core.models import DirectoryManagerSettings

        directory_settings = DirectoryManagerSettings(project_root=tmp_path)
        directory_manager = DirectoryManager(directory_settings)
        directory_manager.initialize_structure()

        # ConfigGeneratorの初期化
        from antipattern_guard.core.models import ConfigGeneratorSettings

        config_settings = ConfigGeneratorSettings(base_dir=tmp_path / ".antipattern")
        config_generator = ConfigGenerator(config_settings)

        # 設定生成と保存
        _ = {
            "model": "sonnet",
            "prompts": {
                "system": "Test system prompt",
                "detection": "Test detection prompt",
            },
        }

        config = config_generator.generate_config(model="sonnet", with_prompts=True)
        config_generator.save_config(config)

        # 統合の検証
        assert config_generator.config_path.exists()
        assert directory_manager.base_dir.exists()

        # 設定ファイル内容の確認
        content = config_generator.config_path.read_text(encoding="utf-8")
        assert "sonnet" in content
        assert "system" in content

    def test_directory_prompt_manager_integration(self, tmp_path):
        """DirectoryManagerとPromptManagerの統合をテスト"""
        # DirectoryManagerでプロジェクト構造を作成
        from antipattern_guard.core.models import DirectoryManagerSettings

        directory_settings = DirectoryManagerSettings(project_root=tmp_path)
        directory_manager = DirectoryManager(directory_settings)
        directory_manager.initialize_structure()

        # PromptManagerの初期化
        from antipattern_guard.core.models import PromptManagerSettings

        prompt_settings = PromptManagerSettings(
            prompts_dir=tmp_path / ".antipattern" / "prompts"
        )
        prompt_manager = PromptManager(prompt_settings)
        prompt_manager.create_default_prompts()

        # プロンプトのロードとテスト
        detection_prompt = prompt_manager.load_prompt(
            "detection",
            {
                "file_name": "test.py",
                "language": "python",
                "rules": "Sample rules",
                "content": "def test(): pass",
            },
        )

        # 統合の検証
        assert detection_prompt is not None
        assert len(detection_prompt) > 0
        assert "test.py" in detection_prompt
        assert "python" in detection_prompt

    def test_output_prompt_manager_integration(self, tmp_path):
        """OutputManagerとPromptManagerの統合をテスト"""
        # PromptManagerの初期化
        from antipattern_guard.core.models import PromptManagerSettings

        prompt_settings = PromptManagerSettings(
            prompts_dir=tmp_path / ".antipattern" / "prompts"
        )
        prompt_manager = PromptManager(prompt_settings)
        prompt_manager.create_default_prompts()

        # OutputManagerの初期化（統一アーキテクチャ）
        from antipattern_guard.core.models import OutputManagerSettings

        output_settings = OutputManagerSettings(output_dir=tmp_path, verbose=True)
        output_manager = OutputManager(output_settings)

        # プロンプトをロード
        detection_prompt = prompt_manager.load_prompt(
            "detection",
            {
                "file_name": "test.py",
                "language": "python",
                "rules": "Test rules content",
                "content": "def test(): pass",
            },
        )

        # 分析結果を作成（プロンプト情報を含む）
        result = AnalysisResult(
            files=[
                FileAnalysisResult(
                    file_path=Path("test.py"),
                    violations=[
                        Violation(
                            rule_id="prompt_integration_rule",
                            line=1,
                            column=5,
                            severity="medium",
                            message="Prompt-Output integration test",
                            matched_text=detection_prompt[
                                :50
                            ],  # プロンプトの一部を含める
                            suggestion="Use proper prompt integration",
                        )
                    ],
                    analysis_time=0.2,
                    model_used="sonnet",
                    file_size=250,
                    line_count=12,
                )
            ],
            total_time=0.2,
            total_violations=1,
            timestamp=datetime.now(),
        )

        # 結果を保存
        saved_path = output_manager.save_result(result)

        # 統合の検証
        assert saved_path is not None
        assert saved_path.exists()

        # 保存されたファイル内容にプロンプト関連情報が含まれることを確認
        content = saved_path.read_text(encoding="utf-8")
        assert "Prompt-Output integration test" in content
        assert "prompt_integration_rule" in content


class TestEndToEndIntegration:
    """エンドツーエンド統合テスト"""

    def test_complete_analysis_workflow(self, tmp_path):
        """完全な分析ワークフローの統合テスト"""
        # プロジェクト構造の作成
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()

        # テストファイルの作成
        test_file = project_dir / "example.py"
        test_file.write_text(
            """
def problematic_function():
    # This function has issues
    if data is None:
        return "default_value"  # This is an antipattern
    return data.process()
""",
            encoding="utf-8",
        )

        # ルールファイルの作成
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()
        rule_file = rules_dir / "test_rule.md"
        rule_file.write_text(
            """
# Test Rule

## Description
Test rule for end-to-end integration

## Examples
- Returning default values when data is None
""",
            encoding="utf-8",
        )

        # コンポーネント初期化
        config = {
            "include_patterns": ["*.py"],
            "exclude_patterns": [],
            "cache": {
                "enabled": True,
                "ttl": 3600,
                "directory": str(tmp_path / "cache"),
            },
        }
        orchestrator = AnalysisOrchestrator(config)

        from antipattern_guard.core.models import OutputManagerSettings

        output_settings = OutputManagerSettings(
            output_dir=tmp_path / "output", verbose=False
        )
        output_manager = OutputManager(output_settings)

        # ClaudeInterfaceをmockして実際のAPI呼び出しを回避
        with patch(
            "antipattern_guard.core.orchestrator.ClaudeInterface"
        ) as mock_claude_cls:
            mock_claude = Mock()
            mock_claude_cls.return_value = mock_claude

            async def mock_analyze_file(file_path, rules_content, timeout):
                return FileAnalysisResult(
                    file_path=file_path,
                    violations=[
                        Violation(
                            rule_id="end_to_end_test_rule",
                            line=5,
                            column=16,
                            severity="high",
                            message="End-to-end workflow test violation",
                            matched_text='return "default_value"',
                            suggestion="Raise exception instead of returning default",
                        )
                    ],
                    analysis_time=0.5,
                    model_used="sonnet",
                    file_size=400,
                    line_count=20,
                )

            mock_claude.analyze_file = mock_analyze_file

            # 完全な分析ワークフロー実行
            analysis_result = orchestrator.analyze_directory(
                dir_path=project_dir,
                rules=[rule_file],
                model="sonnet",  # 有効なモデル名
                recursive=True,
            )

            # 結果の保存
            saved_path = output_manager.save_result(analysis_result)

            # エンドツーエンドの検証
            assert isinstance(analysis_result, AnalysisResult)
            assert len(analysis_result.files) == 1
            assert analysis_result.total_violations == 1
            assert analysis_result.files[0].file_path == test_file
            assert len(analysis_result.files[0].violations) == 1

            # 出力ファイルの検証
            assert saved_path is not None
            assert saved_path.exists()

            content = saved_path.read_text(encoding="utf-8")
            assert "End-to-end workflow test violation" in content
            assert "high" in content

    def test_error_handling_integration(self, tmp_path):
        """エラーハンドリング統合テスト"""
        # 存在しないプロジェクト
        nonexistent_dir = tmp_path / "nonexistent"

        # Orchestratorの初期化
        config = {
            "include_patterns": ["*.py"],
            "exclude_patterns": [],
            "cache": {
                "enabled": True,
                "ttl": 3600,
                "directory": str(tmp_path / "cache"),
            },
        }
        orchestrator = AnalysisOrchestrator(config)

        # ルールファイルの作成
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()
        rule_file = rules_dir / "test_rule.md"
        rule_file.write_text("# Test Rule\n\nTest content", encoding="utf-8")

        # 存在しないディレクトリの分析でエラーハンドリングをテスト
        from antipattern_guard.core.exceptions import AnalysisError

        with pytest.raises(AnalysisError, match="No analyzable files found"):
            orchestrator.analyze_directory(
                dir_path=nonexistent_dir, rules=[rule_file], recursive=True
            )

    def test_performance_integration(self, tmp_path):
        """パフォーマンス統合テスト"""
        # プロジェクト構造の作成
        project_dir = tmp_path / "perf_project"
        project_dir.mkdir()

        # 複数のテストファイルを作成
        for i in range(5):
            test_file = project_dir / f"perf_test_{i}.py"
            test_file.write_text(
                f"""
def performance_test_function_{i}():
    # Performance test function {i}
    data = get_data()
    if data is None:
        return "default_{i}"
    return data.process()
""",
                encoding="utf-8",
            )

        # ルールファイルを作成
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()
        rule_file = rules_dir / "perf_rule.md"
        rule_file.write_text(
            """
# Performance Rule

## Description
Performance test rule

## Examples
- Default value returns in performance tests
""",
            encoding="utf-8",
        )

        # コンポーネント初期化
        config = {
            "include_patterns": ["*.py"],
            "exclude_patterns": [],
            "cache": {
                "enabled": True,
                "ttl": 3600,
                "directory": str(tmp_path / "cache"),
            },
        }
        orchestrator = AnalysisOrchestrator(config)

        # ClaudeInterfaceをmockして実際のAPI呼び出しを回避
        with patch(
            "antipattern_guard.core.orchestrator.ClaudeInterface"
        ) as mock_claude_cls:
            mock_claude = Mock()
            mock_claude_cls.return_value = mock_claude

            async def mock_analyze_file(file_path, rules_content, timeout):
                # 少し時間をかけて処理を模擬
                await asyncio.sleep(0.01)
                return FileAnalysisResult(
                    file_path=file_path,
                    violations=[
                        Violation(
                            rule_id="performance_rule",
                            line=5,
                            column=16,
                            severity="medium",
                            message=f"Performance test violation in {file_path.name}",
                            matched_text=f'return "default_{file_path.stem[-1]}"',
                            suggestion="Use proper error handling",
                        )
                    ],
                    analysis_time=0.01,
                    model_used="sonnet",
                    file_size=200,
                    line_count=10,
                )

            mock_claude.analyze_file = mock_analyze_file

            # パフォーマンス測定
            start_time = time.time()

            result = orchestrator.analyze_directory(
                dir_path=project_dir,
                rules=[rule_file],
                model="sonnet",  # 有効なモデル名
                recursive=True,
                max_workers=2,
            )

            end_time = time.time()
            execution_time = end_time - start_time

            # パフォーマンス検証
            assert isinstance(result, AnalysisResult)
            assert len(result.files) == 5
            assert result.total_violations == 5
            assert execution_time < 5.0  # 5秒以内での完了を期待
            assert result.total_time > 0

            # 各ファイルが正常に分析されたことを確認
            for file_result in result.files:
                assert len(file_result.violations) == 1
                assert file_result.analysis_time > 0
