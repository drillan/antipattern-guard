"""DirectoryManager完全テスト - 理想実装

CRITICAL原則適用:
- C010: TDD必須 - Red-Green-Refactor
- C004: 理想実装ファースト - 最高品質テスト一括実装
- C009: 妥協実装絶対禁止 - 段階的改善禁止
- C011: データ正確性絶対遵守 - 一次データ推測禁止
- C002: エラー迂回絶対禁止 - 完全エラーハンドリング
"""

import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from antipattern_guard.core.exceptions import (
    DirectoryCreationError,
    FileWriteError,
    GitignoreUpdateError,
)
from antipattern_guard.core.models import DirectoryManagerSettings
from antipattern_guard.utils.directory import DirectoryManager


class TestDirectoryManagerInitialization:
    """DirectoryManager初期化テスト"""

    def test_initialization_with_default_path(self):
        """デフォルトパスでの初期化テスト"""
        with patch("antipattern_guard.utils.directory.Path.cwd") as mock_cwd:
            mock_cwd.return_value = Path("/test/project")

            with (
                patch.object(Path, "exists", return_value=True),
                patch.object(Path, "is_dir", return_value=True),
            ):
                settings = DirectoryManagerSettings(project_root=Path("/test/project"))
                manager = DirectoryManager(settings)

                assert manager.project_root == Path("/test/project")
                assert manager.base_dir == Path("/test/project") / ".antipattern"

    def test_initialization_with_custom_path(self):
        """カスタムパスでの初期化テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)

            settings = DirectoryManagerSettings(project_root=project_root)
            manager = DirectoryManager(settings)

            assert manager.project_root == project_root
            assert manager.base_dir == project_root / ".antipattern"

    def test_initialization_nonexistent_project_root(self):
        """存在しないプロジェクトルートでの初期化エラーテスト"""
        nonexistent_path = Path("/nonexistent/path")

        settings = DirectoryManagerSettings(project_root=nonexistent_path)
        with pytest.raises(DirectoryCreationError) as exc_info:
            DirectoryManager(settings)

        assert "プロジェクトルートが存在しません" in str(exc_info.value)
        assert str(nonexistent_path) in str(exc_info.value)

    def test_initialization_project_root_not_directory(self):
        """プロジェクトルートがファイルの場合のエラーテスト"""
        with tempfile.NamedTemporaryFile() as temp_file:
            file_path = Path(temp_file.name)

            settings = DirectoryManagerSettings(project_root=file_path)
            with pytest.raises(DirectoryCreationError) as exc_info:
                DirectoryManager(settings)

            assert "プロジェクトルートがディレクトリではありません" in str(
                exc_info.value
            )
            assert str(file_path) in str(exc_info.value)

    def test_initialization_pathlib_compatibility(self):
        """Pathlibオブジェクトの互換性テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)

            settings = DirectoryManagerSettings(project_root=project_root)
            manager = DirectoryManager(settings)

            assert isinstance(manager.project_root, Path)
            assert isinstance(manager.base_dir, Path)


class TestDirectoryManagerStructureInitialization:
    """DirectoryManager構造初期化テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用DirectoryManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)
            settings = DirectoryManagerSettings(project_root=project_root)
            yield DirectoryManager(settings)

    def test_initialize_structure_new_directory(self, temp_manager):
        """新規ディレクトリ構造初期化テスト"""
        temp_manager.initialize_structure()

        # 必須ディレクトリの存在確認
        expected_dirs = [
            temp_manager.base_dir,
            temp_manager.base_dir / "rules",
            temp_manager.base_dir / "prompts",
            temp_manager.base_dir / "cache" / "rules",
            temp_manager.base_dir / "cache" / "analysis",
            temp_manager.base_dir / "results",
            temp_manager.base_dir / "logs",
        ]

        for directory in expected_dirs:
            assert directory.exists()
            assert directory.is_dir()

    def test_initialize_structure_existing_directory_without_force(self, temp_manager):
        """既存ディレクトリの強制上書きなしエラーテスト"""
        # 既存ディレクトリ作成
        temp_manager.base_dir.mkdir()

        with pytest.raises(DirectoryCreationError) as exc_info:
            temp_manager.initialize_structure(force=False)

        assert ".antipattern already exists" in str(exc_info.value)
        assert "Use --force to overwrite" in str(exc_info.value)

    def test_initialize_structure_existing_directory_with_force(self, temp_manager):
        """既存ディレクトリの強制上書きテスト"""
        # 既存ディレクトリ作成
        temp_manager.base_dir.mkdir()
        existing_file = temp_manager.base_dir / "existing_file.txt"
        existing_file.write_text("existing content")

        # 強制初期化
        temp_manager.initialize_structure(force=True)

        # 必須ディレクトリの存在確認
        expected_dirs = [
            temp_manager.base_dir / "rules",
            temp_manager.base_dir / "prompts",
            temp_manager.base_dir / "cache" / "rules",
            temp_manager.base_dir / "cache" / "analysis",
            temp_manager.base_dir / "results",
            temp_manager.base_dir / "logs",
        ]

        for directory in expected_dirs:
            assert directory.exists()
            assert directory.is_dir()

        # 既存ファイルは保持される
        assert existing_file.exists()

    @patch("antipattern_guard.utils.directory.Path.mkdir")
    def test_initialize_structure_mkdir_error(self, mock_mkdir, temp_manager):
        """ディレクトリ作成エラーテスト"""
        mock_mkdir.side_effect = OSError("Permission denied")

        with pytest.raises(DirectoryCreationError) as exc_info:
            temp_manager.initialize_structure()

        assert "ディレクトリ作成失敗" in str(exc_info.value)
        assert "Permission denied" in str(exc_info.value)

    def test_initialize_structure_nested_directories(self, temp_manager):
        """ネストしたディレクトリ構造の初期化テスト"""
        temp_manager.initialize_structure()

        # ネストしたディレクトリの確認
        cache_rules = temp_manager.base_dir / "cache" / "rules"
        cache_analysis = temp_manager.base_dir / "cache" / "analysis"

        assert cache_rules.exists()
        assert cache_rules.is_dir()
        assert cache_analysis.exists()
        assert cache_analysis.is_dir()

        # 親ディレクトリも存在
        cache_dir = temp_manager.base_dir / "cache"
        assert cache_dir.exists()
        assert cache_dir.is_dir()


class TestDirectoryManagerGitignoreUpdate:
    """DirectoryManager .gitignore更新テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用DirectoryManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)
            settings = DirectoryManagerSettings(project_root=project_root)
            yield DirectoryManager(settings)

    def test_update_gitignore_new_file(self, temp_manager):
        """新規.gitignoreファイル更新テスト"""
        temp_manager.update_gitignore()

        gitignore_path = temp_manager.project_root / ".gitignore"
        assert gitignore_path.exists()

        content = gitignore_path.read_text(encoding="utf-8")
        assert "# Antipattern Guard" in content
        assert ".antipattern/cache/" in content
        assert ".antipattern/results/" in content
        assert ".antipattern/logs/" in content

    def test_update_gitignore_existing_file_without_antipattern(self, temp_manager):
        """既存.gitignoreファイル（antipattern設定なし）の更新テスト"""
        gitignore_path = temp_manager.project_root / ".gitignore"
        existing_content = "*.pyc\n__pycache__/\n"
        gitignore_path.write_text(existing_content, encoding="utf-8")

        temp_manager.update_gitignore()

        content = gitignore_path.read_text(encoding="utf-8")
        assert existing_content.strip() in content
        assert "# Antipattern Guard" in content
        assert ".antipattern/cache/" in content

    def test_update_gitignore_existing_file_with_antipattern(self, temp_manager):
        """既存.gitignoreファイル（antipattern設定あり）の重複更新防止テスト"""
        gitignore_path = temp_manager.project_root / ".gitignore"
        existing_content = "*.pyc\n# Antipattern Guard\n.antipattern/cache/\n"
        gitignore_path.write_text(existing_content, encoding="utf-8")

        original_content = gitignore_path.read_text(encoding="utf-8")
        temp_manager.update_gitignore()
        updated_content = gitignore_path.read_text(encoding="utf-8")

        # 内容が変更されないことを確認
        assert original_content == updated_content

    def test_update_gitignore_skip_when_no_gitignore_flag(self, temp_manager):
        """.gitignore更新スキップテスト"""
        temp_manager.update_gitignore(no_gitignore=True)

        gitignore_path = temp_manager.project_root / ".gitignore"
        assert not gitignore_path.exists()

    def test_update_gitignore_content_format(self, temp_manager):
        """.gitignore内容フォーマットテスト"""
        temp_manager.update_gitignore()

        gitignore_path = temp_manager.project_root / ".gitignore"
        content = gitignore_path.read_text(encoding="utf-8")
        lines = content.split("\n")

        # 空行で始まり空行で終わる
        assert lines[0] == ""  # 空行
        assert lines[-1] == ""  # 空行
        assert "# Antipattern Guard" in lines
        assert ".antipattern/cache/" in lines
        assert ".antipattern/results/" in lines
        assert ".antipattern/logs/" in lines

    @patch("antipattern_guard.utils.directory.Path.write_text")
    def test_update_gitignore_write_error(self, mock_write_text, temp_manager):
        """.gitignore更新書き込みエラーテスト"""
        mock_write_text.side_effect = OSError("Permission denied")

        with pytest.raises(GitignoreUpdateError) as exc_info:
            temp_manager.update_gitignore()

        assert ".gitignore更新失敗" in str(exc_info.value)
        assert "Permission denied" in str(exc_info.value)

    @patch("antipattern_guard.utils.directory.Path.read_text")
    def test_update_gitignore_read_error(self, mock_read_text, temp_manager):
        """.gitignore更新読み込みエラーテスト"""
        # ファイルは存在するが読み込みエラー
        gitignore_path = temp_manager.project_root / ".gitignore"
        gitignore_path.touch()
        mock_read_text.side_effect = OSError("Permission denied")

        with pytest.raises(GitignoreUpdateError) as exc_info:
            temp_manager.update_gitignore()

        assert ".gitignore更新失敗" in str(exc_info.value)
        assert "Permission denied" in str(exc_info.value)


class TestDirectoryManagerSampleRulesCreation:
    """DirectoryManagerサンプルルール作成テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用DirectoryManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)
            settings = DirectoryManagerSettings(project_root=project_root)
            manager = DirectoryManager(settings)
            manager.initialize_structure()  # ディレクトリ構造作成
            yield manager

    def test_create_sample_rules_success(self, temp_manager):
        """サンプルルール作成成功テスト"""
        temp_manager.create_sample_rules()

        sample_file = temp_manager.base_dir / "rules" / "dry_violation.md"
        assert sample_file.exists()

        content = sample_file.read_text(encoding="utf-8")
        assert "# Code Duplication (DRY違反) アンチパターン" in content
        assert "概要" in content
        assert "Don't Repeat Yourself (DRY) 原則" in content
        assert "検出対象パターン" in content

    def test_create_sample_rules_content_structure(self, temp_manager):
        """サンプルルール内容構造テスト"""
        temp_manager.create_sample_rules()

        sample_file = temp_manager.base_dir / "rules" / "dry_violation.md"
        content = sample_file.read_text(encoding="utf-8")

        # 主要セクションの存在確認
        assert "なぜ問題なのか" in content
        assert "検出対象パターン" in content
        assert "違反例" in content
        assert "改善例" in content
        assert "リファクタリング手法" in content
        assert "重要度" in content
        assert "**CRITICAL**" in content

    def test_create_sample_rules_code_examples(self, temp_manager):
        """サンプルルールコード例テスト"""
        temp_manager.create_sample_rules()

        sample_file = temp_manager.base_dir / "rules" / "dry_violation.md"
        content = sample_file.read_text(encoding="utf-8")

        # コード例の存在確認
        assert "```python" in content
        assert "validate_email_for_user" in content
        assert "validate_email_for_admin" in content
        assert "❌" in content  # 違反例マーカー
        assert "✅" in content  # 改善例マーカー

    @patch("antipattern_guard.utils.directory.Path.write_text")
    def test_create_sample_rules_write_error(self, mock_write_text, temp_manager):
        """サンプルルール作成書き込みエラーテスト"""
        mock_write_text.side_effect = OSError("Permission denied")

        with pytest.raises(FileWriteError) as exc_info:
            temp_manager.create_sample_rules()

        assert "サンプルルール作成失敗" in str(exc_info.value)
        assert "Permission denied" in str(exc_info.value)

    def test_create_sample_rules_file_path_correctness(self, temp_manager):
        """サンプルルールファイルパス正確性テスト"""
        temp_manager.create_sample_rules()

        expected_path = temp_manager.base_dir / "rules" / "dry_violation.md"
        assert expected_path.exists()
        assert expected_path.is_file()
        assert expected_path.name == "dry_violation.md"
        assert expected_path.parent.name == "rules"


class TestDirectoryManagerPromptTemplatesCreation:
    """DirectoryManagerプロンプトテンプレート作成テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用DirectoryManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)
            settings = DirectoryManagerSettings(project_root=project_root)
            manager = DirectoryManager(settings)
            manager.initialize_structure()  # ディレクトリ構造作成
            yield manager

    def test_create_prompt_templates_success(self, temp_manager):
        """プロンプトテンプレート作成成功テスト"""
        temp_manager.create_prompt_templates()

        prompts_dir = temp_manager.base_dir / "prompts"
        expected_files = ["system.md", "detection.md", "compression.md"]

        for filename in expected_files:
            file_path = prompts_dir / filename
            assert file_path.exists()
            assert file_path.is_file()

    def test_create_prompt_templates_system_content(self, temp_manager):
        """システムプロンプト内容テスト"""
        temp_manager.create_prompt_templates()

        system_file = temp_manager.base_dir / "prompts" / "system.md"
        content = system_file.read_text(encoding="utf-8")

        assert "経験豊富なソフトウェアエンジニア" in content
        assert "データの真正性" in content
        assert "エラーの透明性" in content
        assert "コードの保守性" in content
        assert "アンチパターンを検出" in content

    def test_create_prompt_templates_detection_content(self, temp_manager):
        """検出プロンプト内容テスト"""
        temp_manager.create_prompt_templates()

        detection_file = temp_manager.base_dir / "prompts" / "detection.md"
        content = detection_file.read_text(encoding="utf-8")

        assert "コードを分析し" in content
        assert "アンチパターンを検出" in content
        assert "{file_name}" in content
        assert "{language}" in content
        assert "{rules}" in content
        assert "{content}" in content
        assert "JSON形式" in content
        assert '"violations"' in content

    def test_create_prompt_templates_compression_content(self, temp_manager):
        """圧縮プロンプト内容テスト"""
        temp_manager.create_prompt_templates()

        compression_file = temp_manager.base_dir / "prompts" / "compression.md"
        content = compression_file.read_text(encoding="utf-8")

        assert "アンチパターンルールを圧縮" in content
        assert "トークン数を削減" in content
        assert "重複する説明を統合" in content
        assert "検出パターンの本質は維持" in content
        assert "{rules}" in content

    def test_create_prompt_templates_json_format_validation(self, temp_manager):
        """プロンプト内JSON形式検証テスト"""
        temp_manager.create_prompt_templates()

        detection_file = temp_manager.base_dir / "prompts" / "detection.md"
        content = detection_file.read_text(encoding="utf-8")

        # JSON構造の必須フィールド確認
        assert '"severity"' in content
        assert '"line"' in content
        assert '"column"' in content
        assert '"matched_text"' in content
        assert '"message"' in content
        assert '"suggestion"' in content
        assert '"confidence"' in content

        # 重要度レベルの確認
        assert "critical|high|medium|low" in content

    @patch("antipattern_guard.utils.directory.Path.write_text")
    def test_create_prompt_templates_write_error(self, mock_write_text, temp_manager):
        """プロンプトテンプレート作成書き込みエラーテスト"""
        mock_write_text.side_effect = OSError("Permission denied")

        with pytest.raises(FileWriteError) as exc_info:
            temp_manager.create_prompt_templates()

        assert "プロンプトテンプレート作成失敗" in str(exc_info.value)
        assert "Permission denied" in str(exc_info.value)

    def test_create_prompt_templates_file_encoding(self, temp_manager):
        """プロンプトテンプレートファイルエンコーディングテスト"""
        temp_manager.create_prompt_templates()

        # 日本語文字が正しく読み込まれることを確認
        system_file = temp_manager.base_dir / "prompts" / "system.md"
        content = system_file.read_text(encoding="utf-8")

        # UTF-8で正しくエンコードされていることを確認
        assert isinstance(content, str)
        assert len(content) > 0
        assert "経験" in content  # 日本語文字のテスト


class TestDirectoryManagerUtilityMethods:
    """DirectoryManagerユーティリティメソッドテスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用DirectoryManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)
            settings = DirectoryManagerSettings(project_root=project_root)
            yield DirectoryManager(settings)

    def test_check_exists_false_when_not_exists(self, temp_manager):
        """ディレクトリ未存在時のcheck_existsテスト"""
        result = temp_manager.check_exists()

        assert result is False

    def test_check_exists_true_when_exists(self, temp_manager):
        """ディレクトリ存在時のcheck_existsテスト"""
        temp_manager.base_dir.mkdir()

        result = temp_manager.check_exists()

        assert result is True

    def test_get_directory_paths_completeness(self, temp_manager):
        """ディレクトリパス一覧取得完全性テスト"""
        paths = temp_manager.get_directory_paths()

        expected_paths = [
            temp_manager.base_dir,
            temp_manager.base_dir / "rules",
            temp_manager.base_dir / "prompts",
            temp_manager.base_dir / "cache" / "rules",
            temp_manager.base_dir / "cache" / "analysis",
            temp_manager.base_dir / "results",
            temp_manager.base_dir / "logs",
        ]

        assert len(paths) == len(expected_paths)
        for expected_path in expected_paths:
            assert expected_path in paths

    def test_get_directory_paths_types(self, temp_manager):
        """ディレクトリパス一覧タイプテスト"""
        paths = temp_manager.get_directory_paths()

        assert isinstance(paths, list)
        for path in paths:
            assert isinstance(path, Path)

    def test_get_directory_paths_consistency_with_initialize(self, temp_manager):
        """ディレクトリパス一覧と初期化の一貫性テスト"""
        # 初期化実行
        temp_manager.initialize_structure()

        # パス一覧取得
        paths = temp_manager.get_directory_paths()

        # 全てのパスが実際に作成されていることを確認
        for path in paths:
            assert path.exists()
            assert path.is_dir()


class TestDirectoryManagerIntegration:
    """DirectoryManager統合テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用DirectoryManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)
            settings = DirectoryManagerSettings(project_root=project_root)
            yield DirectoryManager(settings)

    def test_full_initialization_workflow(self, temp_manager):
        """全初期化ワークフローテスト"""
        # 1. ディレクトリ構造初期化
        temp_manager.initialize_structure()

        # 2. .gitignore更新
        temp_manager.update_gitignore()

        # 3. サンプルルール作成
        temp_manager.create_sample_rules()

        # 4. プロンプトテンプレート作成
        temp_manager.create_prompt_templates()

        # 結果検証
        assert temp_manager.check_exists()

        # ディレクトリ構造確認
        for path in temp_manager.get_directory_paths():
            assert path.exists()

        # .gitignore確認
        gitignore_path = temp_manager.project_root / ".gitignore"
        assert gitignore_path.exists()

        # サンプルルール確認
        sample_rule = temp_manager.base_dir / "rules" / "dry_violation.md"
        assert sample_rule.exists()

        # プロンプトテンプレート確認
        prompt_files = ["system.md", "detection.md", "compression.md"]
        for filename in prompt_files:
            prompt_file = temp_manager.base_dir / "prompts" / filename
            assert prompt_file.exists()

    def test_repeated_operations_idempotency(self, temp_manager):
        """操作の再実行時のべ等性テスト"""
        # 初回実行
        temp_manager.initialize_structure()
        temp_manager.update_gitignore()
        temp_manager.create_sample_rules()
        temp_manager.create_prompt_templates()

        # 状態保存
        gitignore_content_1 = (temp_manager.project_root / ".gitignore").read_text(
            encoding="utf-8"
        )
        sample_rule_content_1 = (
            temp_manager.base_dir / "rules" / "dry_violation.md"
        ).read_text(encoding="utf-8")

        # 再実行（force=Trueでディレクトリ初期化）
        temp_manager.initialize_structure(force=True)
        temp_manager.update_gitignore()  # 既存の場合はスキップされる
        temp_manager.create_sample_rules()  # 上書き
        temp_manager.create_prompt_templates()  # 上書き

        # 結果確認
        gitignore_content_2 = (temp_manager.project_root / ".gitignore").read_text(
            encoding="utf-8"
        )
        sample_rule_content_2 = (
            temp_manager.base_dir / "rules" / "dry_violation.md"
        ).read_text(encoding="utf-8")

        # .gitignoreは変更なし（既に存在するため）
        assert gitignore_content_1 == gitignore_content_2

        # サンプルルールは同じ内容
        assert sample_rule_content_1 == sample_rule_content_2

    def test_error_recovery_scenarios(self, temp_manager):
        """エラー後の復旧シナリオテスト"""
        # 部分的に初期化（ディレクトリのみ）
        temp_manager.initialize_structure()

        # 一部のディレクトリを意図的に削除
        rules_dir = temp_manager.base_dir / "rules"
        if rules_dir.exists():
            import shutil

            shutil.rmtree(rules_dir)

        # 再初期化で復旧
        temp_manager.initialize_structure(force=True)

        # 復旧確認
        assert rules_dir.exists()
        assert rules_dir.is_dir()

        # 完全なワークフローを続行可能
        temp_manager.create_sample_rules()
        sample_rule = temp_manager.base_dir / "rules" / "dry_violation.md"
        assert sample_rule.exists()


class TestDirectoryManagerErrorHandling:
    """DirectoryManagerエラーハンドリングテスト"""

    def test_initialization_error_propagation(self):
        """初期化エラーの適切な伝播テスト"""
        settings = DirectoryManagerSettings(project_root=Path("/nonexistent"))
        with pytest.raises(DirectoryCreationError):
            DirectoryManager(settings)

    def test_structure_initialization_error_propagation(self):
        """構造初期化エラーの適切な伝播テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)
            settings = DirectoryManagerSettings(project_root=project_root)
            manager = DirectoryManager(settings)

            # 既存ディレクトリ作成
            manager.base_dir.mkdir()

            with pytest.raises(DirectoryCreationError):
                manager.initialize_structure(force=False)

    def test_gitignore_update_error_propagation(self):
        """.gitignore更新エラーの適切な伝播テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)
            settings = DirectoryManagerSettings(project_root=project_root)
            manager = DirectoryManager(settings)

            with patch(
                "antipattern_guard.utils.directory.Path.write_text"
            ) as mock_write:
                mock_write.side_effect = OSError("Permission denied")

                with pytest.raises(GitignoreUpdateError):
                    manager.update_gitignore()

    def test_sample_rules_creation_error_propagation(self):
        """サンプルルール作成エラーの適切な伝播テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)
            settings = DirectoryManagerSettings(project_root=project_root)
            manager = DirectoryManager(settings)
            manager.initialize_structure()

            with patch(
                "antipattern_guard.utils.directory.Path.write_text"
            ) as mock_write:
                mock_write.side_effect = OSError("Permission denied")

                with pytest.raises(FileWriteError):
                    manager.create_sample_rules()

    def test_prompt_templates_creation_error_propagation(self):
        """プロンプトテンプレート作成エラーの適切な伝播テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)
            settings = DirectoryManagerSettings(project_root=project_root)
            manager = DirectoryManager(settings)
            manager.initialize_structure()

            with patch(
                "antipattern_guard.utils.directory.Path.write_text"
            ) as mock_write:
                mock_write.side_effect = OSError("Permission denied")

                with pytest.raises(FileWriteError):
                    manager.create_prompt_templates()
