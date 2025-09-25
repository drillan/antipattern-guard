"""CLIエントリポイント（typerベース）"""

import logging
import sys
from typing import Optional

import typer

from .commands.init import init_command

# ロギング設定
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# Typerアプリケーション初期化
app = typer.Typer(
    name="apg",
    help="AI時代のアンチパターン検出システム",
    no_args_is_help=True,
    add_completion=False,  # 初期版では無効
)

# バージョン情報
__version__ = "0.0.1"


def version_callback(value: bool) -> None:
    """バージョン情報を表示"""
    if value:
        typer.echo(f"antipattern-guard version {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        "-v",
        callback=version_callback,
        is_eager=True,
        help="バージョン情報を表示",
    ),
) -> None:
    """antipattern-guard: AI時代のアンチパターン検出システム

    Claude CLIを基盤とした高速・高精度なコード分析ツールです。

    基本使用法:
        apg init              プロジェクトを初期化
        apg check <path>      ファイル/ディレクトリを分析（未実装）
        apg cache stats       キャッシュ統計を表示（未実装）

    詳細はコマンドごとのヘルプを参照:
        apg init --help
    """
    pass


# initコマンドを登録
app.command(name="init", help="プロジェクトを初期化し、.antipatternディレクトリを作成")(
    init_command
)


# checkコマンド（スタブ）
@app.command(name="check")
def check_command(
    path: str = typer.Argument(..., help="分析対象ファイル/ディレクトリ"),
) -> None:
    """ファイル/ディレクトリのアンチパターン分析を実行（未実装）"""
    typer.echo("⚠️  checkコマンドは現在未実装です。")
    typer.echo("📚 実装予定: ファイル/ディレクトリのアンチパターン分析")
    raise typer.Exit(1)


# cacheコマンドグループ（スタブ）
cache_app = typer.Typer(help="キャッシュ管理コマンド")
app.add_typer(cache_app, name="cache")


@cache_app.command(name="stats")
def cache_stats_command() -> None:
    """キャッシュ統計を表示（未実装）"""
    typer.echo("⚠️  cache statsコマンドは現在未実装です。")
    typer.echo("📚 実装予定: キャッシュ使用量・ヒット率の表示")
    raise typer.Exit(1)


@cache_app.command(name="clear")
def cache_clear_command() -> None:
    """キャッシュをクリア（未実装）"""
    typer.echo("⚠️  cache clearコマンドは現在未実装です。")
    typer.echo("📚 実装予定: キャッシュのクリア機能")
    raise typer.Exit(1)


# エントリポイント
def run() -> None:
    """CLIアプリケーションを実行"""
    try:
        app()
    except KeyboardInterrupt:
        typer.echo("\n⚠️  操作が中断されました", err=True)
        sys.exit(130)  # 標準的なCtrl+C終了コード
    except Exception as e:
        typer.secho(f"❌ 予期しないエラー: {e}", fg=typer.colors.RED, err=True)
        logging.exception("予期しないエラー")
        sys.exit(1)


if __name__ == "__main__":
    run()
