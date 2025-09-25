"""initコマンド実装（プロジェクト初期化）"""

import logging
from pathlib import Path
from typing import Optional

import typer
from typing_extensions import Annotated

from ..core.exceptions import AntipatternGuardError, DirectoryCreationError
from ..utils.config import ConfigGenerator
from ..utils.directory import DirectoryManager

logger = logging.getLogger(__name__)


def init_command(
    interactive: Annotated[
        bool, typer.Option("--interactive", "-i", help="対話式設定モード")
    ] = False,
    with_samples: Annotated[
        bool, typer.Option("--with-samples", help="サンプルルールを含める")
    ] = False,
    with_prompts: Annotated[
        bool, typer.Option("--with-prompts", help="デフォルトプロンプトファイルを生成")
    ] = False,
    force: Annotated[
        bool, typer.Option("--force", "-f", help="既存設定を上書き")
    ] = False,
    migrate_from: Annotated[
        Optional[Path],
        typer.Option("--migrate-from", help="既存設定からマイグレーション"),
    ] = None,
    model: Annotated[
        Optional[str],
        typer.Option(
            "--model", help="デフォルトモデル設定（省略時はconfig.yamlにmodel記載なし）"
        ),
    ] = None,
    no_gitignore: Annotated[
        bool, typer.Option("--no-gitignore", help=".gitignore更新をスキップ")
    ] = False,
) -> None:
    """プロジェクトを初期化し、.antipatternディレクトリ構造を作成します。

    基本使用法:
        antipattern init

    オプション使用例:
        antipattern init --with-samples --with-prompts
        antipattern init --force
    """
    try:
        # 対話式モードのチェック
        if interactive:
            typer.echo("対話式設定モード（現在未実装）")
            # 将来的な対話式設定の実装位置

        # マイグレーションのチェック
        if migrate_from:
            typer.echo(f"マイグレーション機能（現在未実装）: {migrate_from}")
            # 将来的なマイグレーション機能の実装位置

        # モデル検証（指定された場合のみ）
        if model and model not in ["haiku", "sonnet", "opus"]:
            raise typer.BadParameter(
                f"無効なモデル: {model}. 使用可能: haiku, sonnet, opus"
            )

        # ディレクトリマネージャー初期化
        dir_manager = DirectoryManager()

        # 既存チェック（forceオプション無しの場合）
        if dir_manager.check_exists() and not force:
            typer.secho(
                "⚠️  .antipattern already exists. Use --force to overwrite.",
                fg=typer.colors.YELLOW,
                err=True,
            )
            raise typer.Exit(1)

        # forceオプション付きの場合の確認
        if force and dir_manager.check_exists():
            typer.echo("✅ Overwriting existing configuration...")

        # ディレクトリ構造作成
        typer.echo("📁 Creating .antipattern directory structure...")
        dir_manager.initialize_structure(force=force)
        typer.secho(
            "✅ Created .antipattern directory structure", fg=typer.colors.GREEN
        )

        # 設定ファイル生成
        config_gen = ConfigGenerator(dir_manager.base_dir)
        config = config_gen.generate_config(model=model, with_prompts=with_prompts)
        config_gen.save_config(config, force=force)
        typer.secho(
            "✅ Generated config.yaml with default settings", fg=typer.colors.GREEN
        )

        # サンプルルール作成（オプション）
        if with_samples:
            typer.echo("📝 Creating sample rules...")
            dir_manager.create_sample_rules()
            typer.secho(
                "✅ Created sample rules in .antipattern/rules/", fg=typer.colors.GREEN
            )

        # プロンプトテンプレート作成（オプション）
        if with_prompts:
            typer.echo("📝 Creating prompt templates...")
            dir_manager.create_prompt_templates()
            typer.secho(
                "✅ Generated prompt templates in .antipattern/prompts/",
                fg=typer.colors.GREEN,
            )

        # .gitignore更新
        if not no_gitignore:
            typer.echo("📝 Updating .gitignore...")
            dir_manager.update_gitignore(no_gitignore=no_gitignore)
            typer.secho("✅ Added .antipattern to .gitignore", fg=typer.colors.GREEN)

        # 完了メッセージ
        typer.echo("")
        typer.secho(
            "✅ Initialization complete! Run 'antipattern check --help' to get started.",
            fg=typer.colors.GREEN,
            bold=True,
        )

        # 次のステップの案内
        typer.echo("")
        typer.echo("📚 Next steps:")
        typer.echo("   1. Add your antipattern rules to .antipattern/rules/")
        typer.echo(
            "   2. Run: antipattern check <file_or_directory> --rules .antipattern/rules/*.md"
        )
        if with_prompts:
            typer.echo("   3. Customize prompts in .antipattern/prompts/")

    except DirectoryCreationError as e:
        typer.secho(f"❌ ディレクトリ作成エラー: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)

    except AntipatternGuardError as e:
        typer.secho(f"❌ 初期化エラー: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)

    except Exception as e:
        # 予期しないエラーも透明に報告（Fail Fast）
        typer.secho(f"❌ 予期しないエラー: {e}", fg=typer.colors.RED, err=True)
        logger.exception("初期化中の予期しないエラー")
        raise typer.Exit(1)
