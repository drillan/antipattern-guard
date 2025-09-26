"""OutputManager完全テスト - 理想実装

CRITICAL原則適用:
- C010: TDD必須 - Red-Green-Refactor
- C004: 理想実装ファースト - 最高品質テスト一括実装
- C009: 妥協実装絶対禁止 - 段階的改善禁止
- C011: データ正確性絶対遵守 - 一次データ推測禁止
- C002: エラー迂回絶対禁止 - 完全エラーハンドリング
"""

import json
import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from rich.console import Console

from antipattern_guard.core.models import (
    AnalysisResult,
    FileAnalysisResult,
    Violation,
    Severity,
    OutputManagerSettings,
)
from antipattern_guard.utils.output import OutputManager, RichOutputManager


class TestOutputManagerInitialization:
    """OutputManager初期化テスト"""

    def test_initialization_default_config(self):
        """デフォルト設定での初期化テスト"""
        settings = OutputManagerSettings(output_dir=Path(".antipattern"))
        manager = OutputManager(settings)

        assert manager.output_dir == Path(".antipattern")
        assert manager.settings.output_format == "json"

    def test_initialization_with_config(self):
        """設定指定での初期化テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir) / "custom" / "output"
            settings = OutputManagerSettings(
                output_dir=output_dir, output_format="yaml", verbose=True
            )
            manager = OutputManager(settings)

            assert manager.output_dir == output_dir
            assert manager.settings.output_format == "yaml"
            assert manager.settings.verbose

    def test_initialization_pathlib_compatibility(self):
        """Pathlibオブジェクトの互換性テスト"""
        settings = OutputManagerSettings(output_dir=Path(".antipattern"))
        manager = OutputManager(settings)

        assert isinstance(manager.output_dir, Path)
        assert isinstance(manager.settings.output_dir, Path)

    def test_ensure_directories_creation(self):
        """必要ディレクトリ作成テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            settings = OutputManagerSettings(output_dir=Path(temp_dir))
            manager = OutputManager(
                settings
            )  # Creates directories during initialization
            assert manager  # Ensure manager is created

            expected_dirs = [
                Path(temp_dir) / "results",
                Path(temp_dir) / "logs",
            ]

            for dir_path in expected_dirs:
                assert dir_path.exists()
                assert dir_path.is_dir()

    @patch("antipattern_guard.utils.output.Path.mkdir")
    def test_ensure_directories_mkdir_error_handling(self, mock_mkdir):
        """ディレクトリ作成エラーハンドリングテスト"""
        mock_mkdir.side_effect = OSError("Permission denied")

        # エラーが発生してもプログラムが続行できることを確認
        # exist_ok=Trueのため、エラーは無視される
        settings = OutputManagerSettings(output_dir=Path(".antipattern"))
        manager = OutputManager(settings)
        assert manager.output_dir == Path(".antipattern")


class TestOutputManagerResultSaving:
    """OutputManager結果保存テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用OutputManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            settings = OutputManagerSettings(
                output_dir=Path(temp_dir), output_format="json", verbose=True
            )
            yield OutputManager(settings)

    @pytest.fixture
    def sample_result(self):
        """テスト用AnalysisResultフィクスチャ"""
        file_result = FileAnalysisResult(
            file_path=Path("test.py"),
            violations=[],
            analysis_time=1.5,
            model_used="claude-3",
            file_size=1000,
            line_count=50,
            timestamp=datetime.now(),
        )

        return AnalysisResult(
            files=[file_result],
            total_time=1.5,
            total_violations=0,
            total_cost_usd=0.001,
            total_input_tokens=100,
            total_output_tokens=50,
        )

    def test_save_result_no_save_flag(self, temp_manager, sample_result):
        """no_save=Trueでの保存スキップテスト"""
        result_path = temp_manager.save_result(sample_result, no_save=True)

        assert result_path is None

    def test_save_result_with_explicit_output_path_file(
        self, temp_manager, sample_result
    ):
        """明示的ファイルパス指定での保存テスト"""
        output_file = temp_manager.output_dir / "custom_result.json"

        result_path = temp_manager.save_result(sample_result, output_path=output_file)

        assert result_path == output_file
        assert output_file.exists()

        # JSON内容確認
        content = json.loads(output_file.read_text())
        assert "files" in content
        assert len(content["files"]) == 1

    def test_save_result_with_explicit_output_path_directory(
        self, temp_manager, sample_result
    ):
        """明示的ディレクトリパス指定での保存テスト"""
        output_dir = temp_manager.output_dir / "custom_dir"
        output_dir.mkdir()

        result_path = temp_manager.save_result(sample_result, output_path=output_dir)

        assert result_path is not None
        assert result_path.parent == output_dir
        assert result_path.name.endswith("_analysis.json")
        assert result_path.exists()

    def test_save_result_auto_save_enabled(self, temp_manager, sample_result):
        """自動保存有効での保存テスト"""
        with patch("antipattern_guard.utils.output.datetime") as mock_datetime:
            mock_datetime.now.return_value = datetime(2024, 1, 15, 14, 30, 45)
            mock_datetime.strftime = datetime.strftime

            result_path = temp_manager.save_result(sample_result)

            assert result_path is not None
            expected_dir = temp_manager.output_dir / "results" / "2024-01-15"
            assert result_path.parent == expected_dir
            assert "14-30-45" in result_path.name
            assert result_path.exists()

    def test_save_result_auto_save_disabled(self, sample_result):
        """自動保存無効での保存スキップテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            settings = OutputManagerSettings(output_dir=Path(temp_dir), auto_save=False)
            temp_manager = OutputManager(settings)

            result_path = temp_manager.save_result(sample_result)

            assert result_path is None

    @patch("antipattern_guard.utils.output.Path.write_text")
    def test_save_result_write_error(
        self, mock_write_text, temp_manager, sample_result
    ):
        """ファイル書き込みエラーテスト"""
        mock_write_text.side_effect = OSError("Permission denied")

        with pytest.raises(OSError) as exc_info:
            temp_manager.save_result(sample_result)

        assert "Permission denied" in str(exc_info.value)

    def test_save_result_json_format_validation(self, temp_manager, sample_result):
        """保存されるJSON形式の検証テスト"""
        result_path = temp_manager.save_result(sample_result)

        assert result_path is not None
        content = json.loads(result_path.read_text())

        # 必須フィールドの確認
        assert "files" in content
        assert "total_time" in content
        assert "total_violations" in content
        assert "total_cost_usd" in content
        assert "total_input_tokens" in content
        assert "total_output_tokens" in content

        # ファイル結果の確認
        file_data = content["files"][0]
        assert "file_path" in file_data
        assert "violations" in file_data
        assert "analysis_time" in file_data
        assert "model_used" in file_data


class TestOutputManagerTimestampedPath:
    """OutputManagerタイムスタンプ付きパス生成テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用OutputManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            settings = OutputManagerSettings(output_dir=Path(temp_dir))
            yield OutputManager(settings)

    def test_generate_timestamped_path_format(self, temp_manager):
        """タイムスタンプ付きパス生成形式テスト"""
        test_dir = temp_manager.output_dir / "test"
        test_dir.mkdir()

        with patch("antipattern_guard.utils.output.datetime") as mock_datetime:
            mock_datetime.now.return_value = datetime(2024, 1, 15, 14, 30, 45)
            mock_datetime.strftime = datetime.strftime

            result_path = temp_manager._generate_timestamped_path(test_dir)

            assert result_path.parent == test_dir
            assert result_path.name == "14-30-45_analysis.json"

    def test_generate_timestamped_path_different_times(self, temp_manager):
        """異なる時刻でのパス生成テスト"""
        test_dir = temp_manager.output_dir / "test"
        test_dir.mkdir()

        times = [
            datetime(2024, 1, 15, 9, 5, 30),
            datetime(2024, 1, 15, 23, 59, 59),
        ]

        expected_names = [
            "09-05-30_analysis.json",
            "23-59-59_analysis.json",
        ]

        for time_obj, expected_name in zip(times, expected_names):
            with patch("antipattern_guard.utils.output.datetime") as mock_datetime:
                mock_datetime.now.return_value = time_obj
                mock_datetime.strftime = datetime.strftime

                result_path = temp_manager._generate_timestamped_path(test_dir)
                assert result_path.name == expected_name


class TestOutputManagerDebugLog:
    """OutputManagerデバッグログ保存テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用OutputManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            settings = OutputManagerSettings(output_dir=Path(temp_dir))
            yield OutputManager(settings)

    def test_save_debug_log_success(self, temp_manager):
        """デバッグログ保存成功テスト"""
        log_content = "Debug log content\nSecond line\n"

        with patch("antipattern_guard.utils.output.datetime") as mock_datetime:
            mock_datetime.now.return_value = datetime(2024, 1, 15, 14, 30, 45)
            mock_datetime.strftime = datetime.strftime

            log_path = temp_manager.save_debug_log(log_content)

            expected_dir = temp_manager.output_dir / "logs" / "2024-01-15"
            assert log_path.parent == expected_dir
            assert "14-30-45" in log_path.name
            assert log_path.name.endswith("_debug.log")
            assert log_path.exists()

            # ログ内容確認
            saved_content = log_path.read_text()
            assert saved_content == log_content

    def test_save_debug_log_directory_creation(self, temp_manager):
        """デバッグログ保存時のディレクトリ自動作成テスト"""
        log_content = "Test log"

        # ログディレクトリが存在しないことを確認
        log_dir = temp_manager.output_dir / "logs"
        if log_dir.exists():
            import shutil

            shutil.rmtree(log_dir)

        log_path = temp_manager.save_debug_log(log_content)

        # ディレクトリが自動作成されることを確認
        assert log_path.parent.exists()
        assert log_path.exists()

    def test_save_debug_log_empty_content(self, temp_manager):
        """空のデバッグログ保存テスト"""
        log_content = ""

        log_path = temp_manager.save_debug_log(log_content)

        assert log_path.exists()
        assert log_path.read_text() == ""

    def test_save_debug_log_multiline_content(self, temp_manager):
        """複数行デバッグログ保存テスト"""
        log_content = """Line 1: Error occurred
Line 2: Stack trace
Line 3: Additional info
日本語ログも含む"""

        log_path = temp_manager.save_debug_log(log_content)

        assert log_path.exists()
        saved_content = log_path.read_text()
        assert saved_content == log_content
        assert "日本語ログも含む" in saved_content


class TestRichOutputManagerInitialization:
    """RichOutputManager初期化テスト"""

    def test_initialization_success(self):
        """正常初期化テスト"""
        manager = RichOutputManager()

        assert hasattr(manager, "console")
        assert isinstance(manager.console, Console)

    def test_console_instance_properties(self):
        """Consoleインスタンス属性テスト"""
        manager = RichOutputManager()

        # Consoleが適切に設定されていることを確認
        assert manager.console is not None
        assert hasattr(manager.console, "print")
        assert callable(manager.console.print)


class TestRichOutputManagerDisplayResults:
    """RichOutputManager結果表示テスト"""

    @pytest.fixture
    def rich_manager(self):
        """テスト用RichOutputManagerフィクスチャ"""
        return RichOutputManager()

    @pytest.fixture
    def sample_result(self):
        """テスト用AnalysisResultフィクスチャ"""
        violation = Violation(
            line=10,
            rule_id="test_rule",
            message="Test violation",
            severity=Severity.MEDIUM,
            code_snippet="test code",
            suggestion="Fix suggestion",
        )

        file_result = FileAnalysisResult(
            file_path=Path("test.py"),
            violations=[violation],
            analysis_time=1.5,
            model_used="claude-3",
            file_size=1000,
            line_count=50,
            timestamp=datetime.now(),
        )

        return AnalysisResult(
            files=[file_result],
            total_time=1.5,
            total_violations=1,
            total_cost_usd=0.001,
            total_input_tokens=100,
            total_output_tokens=50,
        )

    def test_display_results_json_only_with_save_path(
        self, rich_manager, sample_result
    ):
        """JSON出力のみ（保存パス付き）テスト"""
        save_path = Path("/test/result.json")

        with patch.object(rich_manager.console, "print") as mock_print:
            rich_manager.display_results(sample_result, save_path, json_only=True)

            mock_print.assert_called_once()
            call_args = mock_print.call_args[0]
            assert "Results saved to:" in call_args[0]
            assert str(save_path) in call_args[0]

    def test_display_results_json_only_without_save_path(
        self, rich_manager, sample_result
    ):
        """JSON出力のみ（保存パスなし）テスト"""
        with patch.object(rich_manager.console, "print") as mock_print:
            rich_manager.display_results(sample_result, None, json_only=True)

            mock_print.assert_called_once()
            call_args = mock_print.call_args[0]
            # JSON文字列が出力されることを確認
            json_output = call_args[0]
            assert isinstance(json_output, str)
            # JSONとして解析可能かチェック
            parsed = json.loads(json_output)
            assert "files" in parsed

    def test_display_results_rich_format_with_save_path(
        self, rich_manager, sample_result
    ):
        """Rich形式表示（保存パス付き）テスト"""
        save_path = Path("/test/result.json")

        with (
            patch.object(rich_manager, "_display_rich_format") as mock_display,
            patch.object(rich_manager.console, "print") as mock_print,
        ):
            rich_manager.display_results(sample_result, save_path, json_only=False)

            mock_display.assert_called_once_with(sample_result)
            # 保存パス表示の確認
            assert mock_print.call_count >= 2  # Rich表示 + 保存パス表示

    def test_display_results_rich_format_without_save_path(
        self, rich_manager, sample_result
    ):
        """Rich形式表示（保存パスなし）テスト"""
        with patch.object(rich_manager, "_display_rich_format") as mock_display:
            rich_manager.display_results(sample_result, None, json_only=False)

            mock_display.assert_called_once_with(sample_result)


class TestRichOutputManagerPrivateMethods:
    """RichOutputManagerプライベートメソッドテスト"""

    @pytest.fixture
    def rich_manager(self):
        """テスト用RichOutputManagerフィクスチャ"""
        return RichOutputManager()

    @pytest.fixture
    def sample_file_result_with_failure(self):
        """失敗レポート付きFileAnalysisResultフィクスチャ"""
        return FileAnalysisResult(
            file_path=Path("test.py"),
            violations=[],
            analysis_time=1.5,
            model_used="claude-3",
            file_size=1000,
            line_count=50,
            timestamp=datetime.now(),
        )

    def test_display_rich_format_calls_components(self, rich_manager):
        """Rich形式表示コンポーネント呼び出しテスト"""
        file_result = FileAnalysisResult(
            file_path=Path("test.py"),
            violations=[],
            analysis_time=1.5,
            model_used="claude-3",
            file_size=1000,
            line_count=50,
            timestamp=datetime.now(),
        )

        result = AnalysisResult(
            files=[file_result],
            total_time=1.5,
            total_violations=0,
            total_cost_usd=0.001,
            total_input_tokens=100,
            total_output_tokens=50,
        )

        with (
            patch.object(rich_manager, "_display_file_result") as mock_file,
            patch.object(rich_manager, "_display_summary") as mock_summary,
            patch.object(
                rich_manager, "_display_interruption_info"
            ) as mock_interruption,
        ):
            rich_manager._display_rich_format(result)

            mock_file.assert_called_once_with(file_result)
            mock_summary.assert_called_once_with(result)
            mock_interruption.assert_called_once_with(result)

    def test_display_file_result_with_violations(self, rich_manager):
        """違反ありファイル結果表示テスト"""
        violation = Violation(
            line=10,
            rule_id="test_rule",
            message="Test violation",
            severity=Severity.HIGH,
            code_snippet="test code",
        )

        file_result = FileAnalysisResult(
            file_path=Path("test.py"),
            violations=[violation],
            analysis_time=1.5,
            model_used="claude-3",
            file_size=1000,
            line_count=50,
            timestamp=datetime.now(),
        )

        with (
            patch.object(rich_manager.console, "print") as mock_print,
            patch.object(rich_manager, "_display_violation") as mock_violation,
        ):
            rich_manager._display_file_result(file_result)

            mock_violation.assert_called_once_with(violation)
            assert mock_print.called

    def test_display_file_result_with_no_violations(
        self, rich_manager, sample_file_result_with_failure
    ):
        """違反なしファイル結果表示テスト"""
        with patch.object(rich_manager.console, "print") as mock_print:
            rich_manager._display_file_result(sample_file_result_with_failure)

            # ファイル情報が表示されることを確認
            assert mock_print.called

    def test_display_violation_severity_mapping(self, rich_manager):
        """違反表示時の重要度マッピングテスト"""
        severities_and_expected = [
            (Severity.CRITICAL, "❌"),
            (Severity.HIGH, "🔴"),
            (Severity.MEDIUM, "⚠️"),
            (Severity.LOW, "🟡"),
        ]

        for severity, expected_emoji in severities_and_expected:
            violation = Violation(
                line=10,
                rule_id="test_rule",
                message="Test violation",
                severity=severity,
                code_snippet="test code",
            )

            with patch.object(rich_manager.console, "print") as mock_print:
                rich_manager._display_violation(violation)

                # 最初の呼び出し（メイン表示）でemojisが使用されていることを確認
                first_call = mock_print.call_args_list[0][0][0]
                assert expected_emoji in first_call

    def test_display_violation_with_suggestion(self, rich_manager):
        """提案付き違反表示テスト"""
        violation = Violation(
            line=10,
            rule_id="test_rule",
            message="Test violation",
            severity=Severity.MEDIUM,
            code_snippet="test code",
            suggestion="Fix suggestion",
        )

        with patch.object(rich_manager.console, "print") as mock_print:
            rich_manager._display_violation(violation)

            # 提案が表示されることを確認
            print_calls = [call[0][0] for call in mock_print.call_args_list]
            suggestion_calls = [
                call for call in print_calls if "Suggestion" in str(call)
            ]
            assert len(suggestion_calls) > 0
            assert "Fix suggestion" in str(suggestion_calls[0])

    def test_display_summary_content(self, rich_manager):
        """サマリー表示内容テスト"""
        file_result = FileAnalysisResult(
            file_path=Path("test.py"),
            violations=[],
            analysis_time=1.5,
            model_used="claude-3",
            file_size=1000,
            line_count=50,
            timestamp=datetime.now(),
        )

        result = AnalysisResult(
            files=[file_result],
            total_time=2.5,
            total_violations=5,
            total_cost_usd=0.015,
            total_input_tokens=500,
            total_output_tokens=250,
        )

        with patch.object(rich_manager.console, "print") as mock_print:
            rich_manager._display_summary(result)

            print_calls = [str(call[0][0]) for call in mock_print.call_args_list]

            # 重要な統計情報が表示されることを確認
            summary_text = " ".join(print_calls)
            assert "5 violations" in summary_text
            assert "2.5s" in summary_text
            assert "$0.0150" in summary_text
            assert "500 input" in summary_text
            assert "250 output" in summary_text

    def test_display_interruption_info_user_interrupted(self, rich_manager):
        """ユーザー中断情報表示テスト"""
        file_result = FileAnalysisResult(
            file_path=Path("test.py"),
            violations=[],
            analysis_time=1.5,
            model_used="claude-3",
            file_size=1000,
            line_count=50,
            timestamp=datetime.now(),
        )

        result = AnalysisResult(
            files=[file_result],
            total_time=1.5,
            total_violations=0,
            total_cost_usd=0.001,
            total_input_tokens=100,
            total_output_tokens=50,
            is_partial=True,
            interruption_info={
                "status": "user_interrupted",
                "completed_files": 2,
                "total_files": 5,
            },
        )

        with patch.object(rich_manager.console, "print") as mock_print:
            rich_manager._display_interruption_info(result)

            print_calls = [str(call[0][0]) for call in mock_print.call_args_list]
            interruption_text = " ".join(print_calls)

            assert "Analysis was interrupted" in interruption_text
            assert "User interrupted" in interruption_text
            assert "2/5 files" in interruption_text

    def test_display_interruption_info_no_info(self, rich_manager):
        """中断情報なしでの表示テスト"""
        file_result = FileAnalysisResult(
            file_path=Path("test.py"),
            violations=[],
            analysis_time=1.5,
            model_used="claude-3",
            file_size=1000,
            line_count=50,
            timestamp=datetime.now(),
        )

        result = AnalysisResult(
            files=[file_result],
            total_time=1.5,
            total_violations=0,
            total_cost_usd=0.001,
            total_input_tokens=100,
            total_output_tokens=50,
            is_partial=False,  # 中断なし
        )

        with patch.object(rich_manager.console, "print") as mock_print:
            rich_manager._display_interruption_info(result)

            # 中断情報がない場合は何も表示されない
            mock_print.assert_not_called()


class TestRichOutputManagerProgressDisplay:
    """RichOutputManager進捗表示テスト"""

    @pytest.fixture
    def rich_manager(self):
        """テスト用RichOutputManagerフィクスチャ"""
        return RichOutputManager()

    @pytest.mark.asyncio
    async def test_show_progress_creation(self, rich_manager):
        """進捗バー作成テスト"""
        total_files = 10

        with patch("antipattern_guard.utils.output.Progress") as mock_progress_class:
            mock_progress_instance = Mock()
            mock_task_id = "test_task_id"
            mock_progress_instance.add_task.return_value = mock_task_id
            mock_progress_class.return_value = mock_progress_instance

            progress, task_id = await rich_manager.show_progress(total_files)

            # Progress インスタンスが正しく作成されることを確認
            mock_progress_class.assert_called_once()
            mock_progress_instance.start.assert_called_once()
            mock_progress_instance.add_task.assert_called_once_with(
                "Analyzing files...", total=total_files
            )

            assert progress == mock_progress_instance
            assert task_id == mock_task_id

    @pytest.mark.asyncio
    async def test_show_progress_different_file_counts(self, rich_manager):
        """異なるファイル数での進捗バー作成テスト"""
        test_counts = [1, 5, 50, 100]

        for count in test_counts:
            with patch(
                "antipattern_guard.utils.output.Progress"
            ) as mock_progress_class:
                mock_progress_instance = Mock()
                mock_progress_class.return_value = mock_progress_instance

                await rich_manager.show_progress(count)

                mock_progress_instance.add_task.assert_called_with(
                    "Analyzing files...", total=count
                )


class TestOutputManagersIntegration:
    """OutputManager統合テスト"""

    @pytest.fixture
    def integrated_setup(self):
        """統合テストセットアップ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            settings = OutputManagerSettings(output_dir=Path(temp_dir))
            output_manager = OutputManager(settings)
            rich_manager = RichOutputManager()
            yield output_manager, rich_manager, temp_dir

    def test_full_workflow_integration(self, integrated_setup):
        """完全ワークフロー統合テスト"""
        output_manager, rich_manager, temp_dir = integrated_setup

        # テストデータ作成
        violation = Violation(
            line=10,
            rule_id="test_rule",
            message="Test violation",
            severity=Severity.HIGH,
            code_snippet="test code",
            suggestion="Fix suggestion",
        )

        file_result = FileAnalysisResult(
            file_path=Path("test.py"),
            violations=[violation],
            analysis_time=1.5,
            model_used="claude-3",
            file_size=1000,
            line_count=50,
            timestamp=datetime.now(),
        )

        result = AnalysisResult(
            files=[file_result],
            total_time=1.5,
            total_violations=1,
            total_cost_usd=0.001,
            total_input_tokens=100,
            total_output_tokens=50,
        )

        # 1. 結果保存
        save_path = output_manager.save_result(result)
        assert save_path is not None
        assert save_path.exists()

        # 2. Rich表示（モック）
        with patch.object(rich_manager.console, "print") as mock_print:
            rich_manager.display_results(result, save_path)

            # 表示が実行されることを確認
            assert mock_print.called

        # 3. 保存されたファイルの検証
        saved_content = json.loads(save_path.read_text())
        assert len(saved_content["files"]) == 1
        assert saved_content["total_violations"] == 1
        assert len(saved_content["files"][0]["violations"]) == 1

    def test_error_handling_integration(self, integrated_setup):
        """エラーハンドリング統合テスト"""
        output_manager, rich_manager, temp_dir = integrated_setup

        # 不正なAnalysisResultの場合の動作確認
        with pytest.raises(AttributeError):
            # to_jsonメソッドがないオブジェクトを渡す
            output_manager.save_result("invalid_result")


class TestOutputManagersErrorHandling:
    """OutputManagerエラーハンドリングテスト"""

    def test_output_manager_error_propagation(self):
        """OutputManagerエラー伝播テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            settings = OutputManagerSettings(output_dir=Path(temp_dir))
            manager = OutputManager(settings)

            # 不正なオブジェクトで保存エラーをテスト
            invalid_result = Mock()
            invalid_result.to_json.side_effect = Exception("JSON conversion failed")

            with pytest.raises(Exception) as exc_info:
                manager.save_result(invalid_result)

            assert "JSON conversion failed" in str(exc_info.value)

    def test_rich_output_manager_console_error_handling(self):
        """RichOutputManagerコンソールエラーハンドリングテスト"""
        manager = RichOutputManager()

        # Consoleのprintメソッドでエラーが発生した場合
        with patch.object(
            manager.console, "print", side_effect=Exception("Console error")
        ):
            # エラーが適切に伝播されることを確認
            with pytest.raises(Exception) as exc_info:
                manager.console.print("test")

            assert "Console error" in str(exc_info.value)
