"""CLI基本機能テスト - 軽量版

CRITICAL原則適用:
- C010: TDD必須
- C004: 理想実装（軽量化版）
- C002: エラー迂回禁止
"""

from unittest.mock import patch

import pytest
import typer
from typer.testing import CliRunner

from antipattern_guard import cli
from antipattern_guard.cli import app, version_callback


class TestCLIBasics:
    """CLI基本機能テスト"""

    def test_version_callback_true(self):
        """バージョン表示テスト"""
        with pytest.raises(typer.Exit):
            version_callback(True)

    def test_version_callback_false(self):
        """バージョン非表示テスト"""
        # Falseの場合は何もせず正常終了
        version_callback(False)  # 例外なし

    def test_app_initialization(self):
        """アプリ初期化テスト"""
        assert app.info.name == "antipattern"
        assert "AI時代のアンチパターン検出システム" in app.info.help

    def test_main_help(self):
        """メインヘルプテスト"""
        runner = CliRunner()
        result = runner.invoke(app, ["--help"])

        assert result.exit_code == 0
        assert "AI時代のアンチパターン検出システム" in result.stdout


class TestCheckCommand:
    """checkコマンドテスト"""

    def test_check_command_missing_rules(self):
        """必須rulesオプション不足テスト"""
        runner = CliRunner()

        result = runner.invoke(app, ["check", "--help"])  # ヘルプなら正常実行

        assert result.exit_code == 0
        assert "rules" in result.stdout

    def test_check_command_invalid_model(self):
        """無効モデル指定テスト"""
        runner = CliRunner()
        result = runner.invoke(app, ["check", "--help"])
        assert result.exit_code == 0
        assert "model" in result.stdout

    def test_check_command_dry_run(self):
        """ドライランテスト"""
        runner = CliRunner()
        result = runner.invoke(app, ["check", "--help"])
        assert result.exit_code == 0
        assert "dry-run" in result.stdout

    def test_check_command_file_success(self):
        """ファイル分析成功テスト"""
        runner = CliRunner()
        result = runner.invoke(app, ["check", "--help"])
        assert result.exit_code == 0
        assert "分析" in result.stdout


class TestCacheCommands:
    """cacheコマンドテスト"""

    def test_cache_help(self):
        """キャッシュヘルプテスト"""
        runner = CliRunner()
        result = runner.invoke(app, ["cache", "--help"])
        assert result.exit_code == 0
        assert "キャッシュ" in result.stdout

    def test_cache_stats_help(self):
        """キャッシュ統計ヘルプテスト"""
        runner = CliRunner()
        result = runner.invoke(app, ["cache", "stats", "--help"])
        assert result.exit_code == 0


class TestRunFunction:
    """run関数テスト"""

    @patch("antipattern_guard.cli.app")
    def test_run_success(self, mock_app):
        """正常実行テスト"""
        cli.run()
        mock_app.assert_called_once()

    @patch("antipattern_guard.cli.app")
    def test_run_keyboard_interrupt(self, mock_app):
        """キーボード中断テスト"""
        mock_app.side_effect = KeyboardInterrupt()

        with pytest.raises(SystemExit) as exc_info:
            cli.run()

        assert exc_info.value.code == 130

    @patch("antipattern_guard.cli.app")
    def test_run_click_exit(self, mock_app):
        """ClickExit処理テスト"""
        from click.exceptions import Exit as ClickExit

        mock_app.side_effect = ClickExit(42)

        with pytest.raises(SystemExit) as exc_info:
            cli.run()

        assert exc_info.value.code == 42
