"""Init Command完全テスト - 理想実装

CRITICAL原則適用:
- C010: TDD必須 - Red-Green-Refactor
- C004: 理想実装ファースト - 最高品質テスト一括実装
- C009: 妥協実装絶対禁止 - 段階的改善禁止
- C011: データ正確性絶対遵守 - 一次データ推測禁止
- C002: エラー迂回絶対禁止 - 完全エラーハンドリング
"""

import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

from typer.testing import CliRunner

from antipattern_guard.cli import app
from antipattern_guard.core.exceptions import (
    AntipatternGuardError,
    DirectoryCreationError,
)


class TestInitCommandBasics:
    """Init Command基本機能テスト"""

    def test_init_command_exists_in_cli(self):
        """CLI appにinit commandが登録されていることを確認"""
        runner = CliRunner()
        result = runner.invoke(app, ["init", "--help"])

        assert result.exit_code == 0
        assert "プロジェクトを初期化" in result.stdout

    def test_init_command_help_display(self):
        """init commandのヘルプ表示テスト"""
        runner = CliRunner()
        result = runner.invoke(app, ["init", "--help"])

        assert result.exit_code == 0
        assert "--interactive" in result.stdout
        assert "--with-samples" in result.stdout
        assert "--with-prompts" in result.stdout
        assert "--force" in result.stdout
        assert "--migrate-from" in result.stdout
        assert "--model" in result.stdout
        assert "--no-gitignore" in result.stdout

    def test_init_command_default_execution(self):
        """デフォルト設定での初期化テスト"""
        runner = CliRunner()

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
                with patch(
                    "antipattern_guard.commands.init.ConfigGenerator"
                ) as mock_cg:
                    # DirectoryManagerのモック設定
                    mock_dm_instance = Mock()
                    mock_dm_instance.check_exists.return_value = False
                    mock_dm.return_value = mock_dm_instance

                    # ConfigGeneratorのモック設定
                    mock_cg_instance = Mock()
                    mock_config = {"version": "0.0.2"}
                    mock_cg_instance.generate_config.return_value = mock_config
                    mock_cg.return_value = mock_cg_instance

                    result = runner.invoke(app, ["init"])

                    assert result.exit_code == 0
                    assert "Creating .antipattern directory structure" in result.stdout
                    assert "Generated config.yaml" in result.stdout
                    assert "Initialization complete" in result.stdout

                    # 各メソッドの呼び出し確認
                    mock_dm_instance.check_exists.assert_called_once()
                    mock_dm_instance.initialize_structure.assert_called_once_with(
                        force=False
                    )
                    mock_cg_instance.generate_config.assert_called_once_with(
                        model="",
                        with_prompts=False,
                        max_workers=4,
                        valid_models=["haiku", "sonnet", "opus"],
                    )
                    mock_cg_instance.save_config.assert_called_once_with(
                        mock_config, force=False
                    )

    def test_init_command_with_all_options(self):
        """全オプション付きで初期化テスト"""
        runner = CliRunner()

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
                with patch(
                    "antipattern_guard.commands.init.ConfigGenerator"
                ) as mock_cg:
                    # DirectoryManagerのモック設定
                    mock_dm_instance = Mock()
                    mock_dm_instance.check_exists.return_value = False
                    mock_dm_instance.base_dir = Path(".antipattern")
                    mock_dm.return_value = mock_dm_instance

                    # ConfigGeneratorのモック設定
                    mock_cg_instance = Mock()
                    mock_config = {"version": "0.0.2", "model": "sonnet"}
                    mock_cg_instance.generate_config.return_value = mock_config
                    mock_cg.return_value = mock_cg_instance

                    result = runner.invoke(
                        app,
                        [
                            "init",
                            "--interactive",
                            "--with-samples",
                            "--with-prompts",
                            "--force",
                            "--model",
                            "sonnet",
                            "--no-gitignore",
                        ],
                    )

                    assert result.exit_code == 0
                    assert "対話式設定モード" in result.stdout
                    assert "Creating sample rules" in result.stdout
                    assert "Creating prompt templates" in result.stdout

                    # オプション通りの呼び出し確認
                    mock_cg_instance.generate_config.assert_called_once_with(
                        model="sonnet",
                        with_prompts=True,
                        max_workers=4,
                        valid_models=["haiku", "sonnet", "opus"],
                    )
                    mock_dm_instance.create_sample_rules.assert_called_once()
                    mock_dm_instance.create_prompt_templates.assert_called_once()
                    mock_dm_instance.update_gitignore.assert_not_called()  # --no-gitignore


class TestInitCommandValidation:
    """初期化コマンドバリデーションテスト"""

    def test_invalid_model_parameter(self):
        """無効なモデルパラメータエラーテスト"""
        runner = CliRunner()

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.return_value = False
                mock_dm.return_value = mock_dm_instance

                result = runner.invoke(app, ["init", "--model", "invalid_model"])

                assert result.exit_code == 1
                assert (
                    "無効なモデル" in result.stderr or "無効なモデル" in result.stdout
                )

    def test_valid_model_parameters(self):
        """有効なモデルパラメータテスト"""
        runner = CliRunner()

        valid_models = ["haiku", "sonnet", "opus"]

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            for model in valid_models:
                with patch(
                    "antipattern_guard.commands.init.DirectoryManager"
                ) as mock_dm:
                    with patch(
                        "antipattern_guard.commands.init.ConfigGenerator"
                    ) as mock_cg:
                        mock_dm_instance = Mock()
                        mock_dm_instance.check_exists.return_value = False
                        mock_dm.return_value = mock_dm_instance

                        mock_cg_instance = Mock()
                        mock_cg_instance.generate_config.return_value = {"model": model}
                        mock_cg.return_value = mock_cg_instance

                        result = runner.invoke(app, ["init", "--model", model])

                        assert result.exit_code == 0, f"Model {model} should be valid"
                        mock_cg_instance.generate_config.assert_called_once_with(
                            model=model,
                            with_prompts=False,
                            max_workers=4,
                            valid_models=["haiku", "sonnet", "opus"],
                        )

    def test_existing_project_without_force(self):
        """既存プロジェクト・forceなしエラーテスト"""
        runner = CliRunner()

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.return_value = True  # 既存プロジェクト
                mock_dm.return_value = mock_dm_instance

                result = runner.invoke(app, ["init"])

                assert result.exit_code == 1
                assert ".antipattern already exists" in result.stderr
                assert "Use --force to overwrite" in result.stderr

    def test_existing_project_with_force(self):
        """既存プロジェクト・force付きテスト"""
        runner = CliRunner()

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
                with patch(
                    "antipattern_guard.commands.init.ConfigGenerator"
                ) as mock_cg:
                    mock_dm_instance = Mock()
                    mock_dm_instance.check_exists.return_value = (
                        True  # 既存プロジェクト
                    )
                    mock_dm.return_value = mock_dm_instance

                    mock_cg_instance = Mock()
                    mock_cg_instance.generate_config.return_value = {"version": "0.0.2"}
                    mock_cg.return_value = mock_cg_instance

                    result = runner.invoke(app, ["init", "--force"])

                    assert result.exit_code == 0
                    assert "Overwriting existing configuration" in result.stdout

                    # forceオプション付きで呼び出されることを確認
                    mock_dm_instance.initialize_structure.assert_called_once_with(
                        force=True
                    )
                    mock_cg_instance.save_config.assert_called_once_with(
                        {"version": "0.0.2"}, force=True
                    )


class TestInitCommandErrorHandling:
    """エラーハンドリングテスト"""

    def test_directory_creation_error(self):
        """ディレクトリ作成エラーテスト"""
        runner = CliRunner()

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.return_value = False
                mock_dm_instance.initialize_structure.side_effect = (
                    DirectoryCreationError(
                        "Permission denied: cannot create .antipattern"
                    )
                )
                mock_dm.return_value = mock_dm_instance

                result = runner.invoke(app, ["init"])

                assert result.exit_code == 1
                assert "ディレクトリ作成エラー" in result.stderr
                assert "Permission denied" in result.stderr

    def test_config_generation_error(self):
        """設定生成エラーテスト"""
        runner = CliRunner()

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
                with patch(
                    "antipattern_guard.commands.init.ConfigGenerator"
                ) as mock_cg:
                    mock_dm_instance = Mock()
                    mock_dm_instance.check_exists.return_value = False
                    mock_dm.return_value = mock_dm_instance

                    mock_cg_instance = Mock()
                    mock_cg_instance.generate_config.side_effect = (
                        AntipatternGuardError("Config generation failed")
                    )
                    mock_cg.return_value = mock_cg_instance

                    result = runner.invoke(app, ["init"])

                    assert result.exit_code == 1
                    assert "初期化エラー" in result.stderr
                    assert "Config generation failed" in result.stderr

    def test_unexpected_error_handling(self):
        """予期しないエラーハンドリングテスト"""
        runner = CliRunner()

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.side_effect = RuntimeError(
                    "Unexpected system error"
                )
                mock_dm.return_value = mock_dm_instance

                result = runner.invoke(app, ["init"])

                assert result.exit_code == 1
                assert "予期しないエラー" in result.stderr
                assert "Unexpected system error" in result.stderr


class TestInitCommandFeatureOptions:
    """機能オプションテスト"""

    def test_interactive_mode_message(self):
        """対話式モードメッセージテスト"""
        runner = CliRunner()

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
                with patch(
                    "antipattern_guard.commands.init.ConfigGenerator"
                ) as mock_cg:
                    mock_dm_instance = Mock()
                    mock_dm_instance.check_exists.return_value = False
                    mock_dm.return_value = mock_dm_instance

                    mock_cg_instance = Mock()
                    mock_cg_instance.generate_config.return_value = {}
                    mock_cg.return_value = mock_cg_instance

                    result = runner.invoke(app, ["init", "--interactive"])

                assert result.exit_code == 0
                assert "対話式設定モード（現在未実装）" in result.stdout

    def test_migration_message(self):
        """マイグレーションメッセージテスト"""
        runner = CliRunner()

        with runner.isolated_filesystem():
            with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
                with patch(
                    "antipattern_guard.commands.init.DirectoryManager"
                ) as mock_dm:
                    with patch(
                        "antipattern_guard.commands.init.ConfigGenerator"
                    ) as mock_cg:
                        mock_dm_instance = Mock()
                        mock_dm_instance.check_exists.return_value = False
                        mock_dm_instance.base_dir = Path(".antipattern")
                        mock_dm.return_value = mock_dm_instance

                        mock_cg_instance = Mock()
                        mock_cg_instance.generate_config.return_value = {}
                        mock_cg_instance.save_config.return_value = None
                        # Mock the config_path attribute to have exists() return False
                        mock_config_path = Mock()
                        mock_config_path.exists.return_value = False
                        mock_cg_instance.config_path = mock_config_path
                        mock_cg.return_value = mock_cg_instance

                        old_config_path = "/path/to/old/config"
                        result = runner.invoke(
                            app, ["init", "--migrate-from", old_config_path]
                        )

                        if result.exit_code != 0:
                            print(f"Exit code: {result.exit_code}")
                            print(f"Output: {result.stdout}")
                            if hasattr(result, "stderr"):
                                print(f"Stderr: {result.stderr}")

                        assert result.exit_code == 0
                        assert "マイグレーション機能（現在未実装）" in result.stdout
                        assert old_config_path in result.stdout

    def test_with_samples_option(self):
        """サンプルルール作成オプションテスト"""
        runner = CliRunner()

        with patch("os.environ", {"ANTIPATTERN_VALID_MODELS": "haiku,sonnet,opus"}):
            with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
                with patch(
                    "antipattern_guard.commands.init.ConfigGenerator"
                ) as mock_cg:
                    mock_dm_instance = Mock()
                    mock_dm_instance.check_exists.return_value = False
                    mock_dm.return_value = mock_dm_instance

                    mock_cg_instance = Mock()
                    mock_cg_instance.generate_config.return_value = {}
                    mock_cg.return_value = mock_cg_instance

                    result = runner.invoke(app, ["init", "--with-samples"])

                assert result.exit_code == 0
                assert "Creating sample rules" in result.stdout
                assert "Created sample rules in .antipattern/rules/" in result.stdout
                mock_dm_instance.create_sample_rules.assert_called_once()

    def test_with_prompts_option(self):
        """プロンプトテンプレート作成オプションテスト"""
        runner = CliRunner()

        with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
            with patch("antipattern_guard.commands.init.ConfigGenerator") as mock_cg:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.return_value = False
                mock_dm.return_value = mock_dm_instance

                mock_cg_instance = Mock()
                mock_cg_instance.generate_config.return_value = {}
                mock_cg.return_value = mock_cg_instance

                result = runner.invoke(app, ["init", "--with-prompts"])

                assert result.exit_code == 0
                assert "Creating prompt templates" in result.stdout
                assert "Generated prompt templates" in result.stdout
                mock_dm_instance.create_prompt_templates.assert_called_once()

    def test_gitignore_update_default(self):
        """.gitignore更新デフォルト動作テスト"""
        runner = CliRunner()

        with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
            with patch("antipattern_guard.commands.init.ConfigGenerator") as mock_cg:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.return_value = False
                mock_dm.return_value = mock_dm_instance

                mock_cg_instance = Mock()
                mock_cg_instance.generate_config.return_value = {}
                mock_cg.return_value = mock_cg_instance

                result = runner.invoke(app, ["init"])

                assert result.exit_code == 0
                assert "Updating .gitignore" in result.stdout
                assert "Added .antipattern to .gitignore" in result.stdout
                mock_dm_instance.update_gitignore.assert_called_once_with(
                    no_gitignore=False
                )

    def test_no_gitignore_option(self):
        """.gitignore更新スキップオプションテスト"""
        runner = CliRunner()

        with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
            with patch("antipattern_guard.commands.init.ConfigGenerator") as mock_cg:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.return_value = False
                mock_dm.return_value = mock_dm_instance

                mock_cg_instance = Mock()
                mock_cg_instance.generate_config.return_value = {}
                mock_cg.return_value = mock_cg_instance

                result = runner.invoke(app, ["init", "--no-gitignore"])

                assert result.exit_code == 0
                assert "Updating .gitignore" not in result.stdout
                mock_dm_instance.update_gitignore.assert_not_called()


class TestInitCommandOutput:
    """出力メッセージテスト"""

    def test_completion_messages(self):
        """完了メッセージテスト"""
        runner = CliRunner()

        with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
            with patch("antipattern_guard.commands.init.ConfigGenerator") as mock_cg:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.return_value = False
                mock_dm.return_value = mock_dm_instance

                mock_cg_instance = Mock()
                mock_cg_instance.generate_config.return_value = {}
                mock_cg.return_value = mock_cg_instance

                result = runner.invoke(app, ["init"])

                assert result.exit_code == 0

                # 完了メッセージの確認
                assert "Initialization complete!" in result.stdout
                assert "antipattern check --help" in result.stdout

                # 次のステップガイダンス
                assert "Next steps:" in result.stdout
                assert "Add your antipattern rules" in result.stdout
                assert "Run: antipattern check" in result.stdout

    def test_next_steps_with_prompts(self):
        """プロンプト付き次ステップガイダンステスト"""
        runner = CliRunner()

        with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
            with patch("antipattern_guard.commands.init.ConfigGenerator") as mock_cg:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.return_value = False
                mock_dm.return_value = mock_dm_instance

                mock_cg_instance = Mock()
                mock_cg_instance.generate_config.return_value = {}
                mock_cg.return_value = mock_cg_instance

                result = runner.invoke(app, ["init", "--with-prompts"])

                assert result.exit_code == 0
                assert "Customize prompts in .antipattern/prompts/" in result.stdout

    def test_progress_indicators(self):
        """進行状況インジケーターテスト"""
        runner = CliRunner()

        with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
            with patch("antipattern_guard.commands.init.ConfigGenerator") as mock_cg:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.return_value = False
                mock_dm.return_value = mock_dm_instance

                mock_cg_instance = Mock()
                mock_cg_instance.generate_config.return_value = {}
                mock_cg.return_value = mock_cg_instance

                result = runner.invoke(app, ["init"])

                assert result.exit_code == 0

                # 各ステップの進行状況表示確認
                assert "📁 Creating .antipattern directory structure" in result.stdout
                assert "✅ Created .antipattern directory structure" in result.stdout
                assert "✅ Generated config.yaml" in result.stdout
                assert "📝 Updating .gitignore" in result.stdout
                assert "✅ Added .antipattern to .gitignore" in result.stdout


class TestInitCommandIntegration:
    """統合テスト - 実際の動作シミュレーション"""

    def test_real_directory_initialization_simulation(self):
        """実ディレクトリ初期化シミュレーション"""
        with tempfile.TemporaryDirectory() as temp_dir:
            original_cwd = Path.cwd()

            try:
                # 一時ディレクトリに移動
                import os

                os.chdir(temp_dir)

                runner = CliRunner()

                with patch(
                    "antipattern_guard.commands.init.DirectoryManager"
                ) as mock_dm:
                    with patch(
                        "antipattern_guard.commands.init.ConfigGenerator"
                    ) as mock_cg:
                        # 実際的な動作をモック
                        mock_dm_instance = Mock()
                        mock_dm_instance.check_exists.return_value = False
                        mock_dm_instance.base_dir = Path(temp_dir) / ".antipattern"
                        mock_dm.return_value = mock_dm_instance

                        mock_cg_instance = Mock()
                        mock_config = {
                            "version": "0.0.2",
                            "cache": {"enabled": True, "ttl_hours": 24},
                            "rules": {"include_patterns": ["*.py"]},
                        }
                        mock_cg_instance.generate_config.return_value = mock_config
                        mock_cg.return_value = mock_cg_instance

                        result = runner.invoke(
                            app, ["init", "--with-samples", "--with-prompts"]
                        )

                        assert result.exit_code == 0

                        # 各段階で適切なメソッドが呼ばれることを確認
                        mock_dm_instance.initialize_structure.assert_called_once_with(
                            force=False
                        )
                        mock_cg_instance.generate_config.assert_called_once_with(
                            model="",
                            with_prompts=True,
                            max_workers=4,
                            valid_models=["haiku", "sonnet", "opus"],
                        )
                        mock_cg_instance.save_config.assert_called_once_with(
                            mock_config, force=False
                        )
                        mock_dm_instance.create_sample_rules.assert_called_once()
                        mock_dm_instance.create_prompt_templates.assert_called_once()
                        mock_dm_instance.update_gitignore.assert_called_once()

            finally:
                os.chdir(original_cwd)

    def test_full_workflow_with_different_model(self):
        """異なるモデルでの完全ワークフローテスト"""
        runner = CliRunner()

        with patch("antipattern_guard.commands.init.DirectoryManager") as mock_dm:
            with patch("antipattern_guard.commands.init.ConfigGenerator") as mock_cg:
                mock_dm_instance = Mock()
                mock_dm_instance.check_exists.return_value = False
                mock_dm.return_value = mock_dm_instance

                mock_cg_instance = Mock()
                mock_config = {"version": "0.0.2", "model": "opus"}
                mock_cg_instance.generate_config.return_value = mock_config
                mock_cg.return_value = mock_cg_instance

                result = runner.invoke(
                    app, ["init", "--model", "opus", "--with-samples", "--force"]
                )

                assert result.exit_code == 0

                # opusモデルでconfig生成されることを確認
                mock_cg_instance.generate_config.assert_called_once_with(
                    model="opus",
                    with_prompts=False,
                    max_workers=4,
                    valid_models=["haiku", "sonnet", "opus"],
                )

                # forceオプションが適切に伝播されることを確認
                mock_dm_instance.initialize_structure.assert_called_once_with(
                    force=True
                )
                mock_cg_instance.save_config.assert_called_once_with(
                    mock_config, force=True
                )
