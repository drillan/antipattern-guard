"""CLIエントリポイント（typerベース）"""

import logging
import sys
from pathlib import Path
from typing import Annotated, List, Optional

import typer
from rich.console import Console
from click.exceptions import Exit as ClickExit

from . import __version__
from .commands.init import init_command
from .core.cache import AnalysisCache
from .core.exceptions import AnalysisError, ClaudeAnalysisError
from .core.models import CacheConfig
from .core.orchestrator import AnalysisOrchestrator
from .utils.output import OutputManager, RichOutputManager

# ロギング設定
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# Typerアプリケーション初期化
app = typer.Typer(
    name="antipattern",
    help="AI時代のアンチパターン検出システム",
    no_args_is_help=True,
    add_completion=False,  # 初期版では無効
)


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
        antipattern init              プロジェクトを初期化
        antipattern check <path>      ファイル/ディレクトリを分析（未実装）
        antipattern cache stats       キャッシュ統計を表示（未実装）

    詳細はコマンドごとのヘルプを参照:
        antipattern init --help
    """
    pass


# initコマンドを登録
app.command(name="init", help="プロジェクトを初期化し、.antipatternディレクトリを作成")(
    init_command
)


# checkコマンド（本実装）
@app.command(name="check")
def check_command(
    path: Annotated[
        Path,
        typer.Argument(
            help="分析対象ファイル/ディレクトリ",
            exists=True,
            file_okay=True,
            dir_okay=True,
            readable=True,
        ),
    ],
    rules: Annotated[
        List[Path],
        typer.Option(
            "--rules",
            "-r",
            help="アンチパターンルールファイル（複数指定可）",
            exists=True,
            file_okay=True,
            dir_okay=False,
            readable=True,
        ),
    ],
    model: Annotated[
        Optional[str],
        typer.Option(
            "--model",
            "-m",
            help="使用するClaudeモデル (haiku/sonnet/opus). 省略時はClaude CLIデフォルト",
        ),
    ] = None,
    system_prompt: Annotated[
        Optional[str],
        typer.Option(
            "--system-prompt",
            help="カスタムシステムプロンプト",
        ),
    ] = None,
    system_prompt_file: Annotated[
        Optional[Path],
        typer.Option(
            "--system-prompt-file",
            help="システムプロンプトファイル",
            exists=True,
            file_okay=True,
            dir_okay=False,
        ),
    ] = None,
    output: Annotated[
        Optional[Path],
        typer.Option(
            "--output",
            "-o",
            help="出力ファイル/ディレクトリ",
        ),
    ] = None,
    no_save: Annotated[
        bool,
        typer.Option(
            "--no-save",
            help="ファイル保存せずRich出力のみ",
        ),
    ] = False,
    json_only: Annotated[
        bool,
        typer.Option(
            "--json-only",
            help="JSON保存のみ（Rich出力なし）",
        ),
    ] = False,
    timeout: Annotated[
        float,
        typer.Option(
            "--timeout",
            "-t",
            help="分析タイムアウト（秒）",
            min=1.0,
            max=3600.0,
        ),
    ] = 60.0,
    max_workers: Annotated[
        Optional[int],
        typer.Option(
            "--max-workers",
            help="最大並列数（ディレクトリ分析時）",
            min=1,
            max=16,
        ),
    ] = None,
    recursive: Annotated[
        bool,
        typer.Option(
            "--recursive/--no-recursive",
            help="ディレクトリを再帰的に検索",
        ),
    ] = True,
    include: Annotated[
        Optional[List[str]],
        typer.Option(
            "--include",
            help="対象ファイルパターン（例: *.py）",
        ),
    ] = None,
    exclude: Annotated[
        Optional[List[str]],
        typer.Option(
            "--exclude",
            help="除外ファイルパターン（例: *test*）",
        ),
    ] = None,
    debug: Annotated[
        bool,
        typer.Option(
            "--debug",
            help="デバッグモード",
        ),
    ] = False,
    dry_run: Annotated[
        bool,
        typer.Option(
            "--dry-run",
            help="実行せずに設定を表示",
        ),
    ] = False,
) -> None:
    """ファイル/ディレクトリのアンチパターン分析を実行

    Examples:
        # 単一ファイル分析
        antipattern check myfile.py --rules rules.md

        # ディレクトリ分析
        antipattern check src/ --rules rules/*.md --recursive

        # モデル指定
        antipattern check src/ --rules rules.md --model sonnet

        # JSON出力のみ
        antipattern check src/ --rules rules.md --json-only
    """

    # デバッグモード設定
    if debug:
        logging.getLogger().setLevel(logging.DEBUG)

    # バリデーション
    if not rules:
        typer.echo("❌ エラー: --rules オプションは必須です", err=True)
        typer.echo("使用法: antipattern check <path> --rules <rule_file>", err=True)
        raise typer.Exit(1)

    # モデル検証
    if model and model not in ["haiku", "sonnet", "opus"]:
        typer.echo(f"❌ エラー: 無効なモデル '{model}'", err=True)
        typer.echo("有効なモデル: haiku, sonnet, opus", err=True)
        raise typer.Exit(1)

    # システムプロンプト読み込み
    if system_prompt_file:
        try:
            system_prompt = system_prompt_file.read_text(encoding="utf-8")
        except Exception as e:
            typer.echo(f"❌ システムプロンプトファイル読み込みエラー: {e}", err=True)
            raise typer.Exit(1)

    # ドライラン
    if dry_run:
        typer.echo("🔍 設定確認 (Dry Run):")
        typer.echo(f"  分析対象: {path}")
        typer.echo(f"  ルール: {', '.join(str(r) for r in rules)}")
        typer.echo(f"  モデル: {model or 'Claude CLIデフォルト'}")
        typer.echo(f"  タイムアウト: {timeout}秒")
        typer.echo(f"  再帰的検索: {recursive}")
        typer.echo(f"  最大並列数: {max_workers or '自動'}")
        if include:
            typer.echo(f"  含むパターン: {', '.join(include)}")
        if exclude:
            typer.echo(f"  除外パターン: {', '.join(exclude)}")
        return

    # 設定作成
    config = {
        "include_patterns": include,
        "exclude_patterns": exclude,
        "auto_save": not no_save,
        "output_dir": ".antipattern",
    }

    # 実行開始メッセージ
    typer.echo(f"🔍 分析開始: {path}")
    typer.echo(f"📋 ルール: {', '.join(r.name for r in rules)}")
    if model:
        typer.echo(f"🤖 モデル: {model}")

    # 分析実行
    orchestrator = AnalysisOrchestrator(config)
    output_manager = OutputManager(config)
    rich_manager = RichOutputManager()

    try:
        if path.is_file():
            # 単一ファイル分析
            result = orchestrator.analyze_file(
                file_path=path,
                rules=rules,
                model=model,
                system_prompt=system_prompt,
                timeout=timeout,
            )
        else:
            # ディレクトリ分析
            result = orchestrator.analyze_directory(
                dir_path=path,
                rules=rules,
                model=model,
                system_prompt=system_prompt,
                timeout=timeout,
                max_workers=max_workers,
                recursive=recursive,
            )

        # 結果保存
        save_path = None
        if not no_save:
            save_path = output_manager.save_result(result, output, no_save)

        # 結果表示
        rich_manager.display_results(result, save_path, json_only)

        # 違反があった場合は終了コード1
        if result.total_violations > 0:
            raise typer.Exit(1)

    except ClaudeAnalysisError as e:
        typer.echo(f"\n❌ Claude CLI エラー: {e}", err=True)
        typer.echo("\n💡 トラブルシューティング:", err=True)
        typer.echo(
            "  • Claude CLIがインストールされているか確認: claude --version", err=True
        )
        typer.echo("  • Claude CLIにログイン済みか確認: claude auth status", err=True)
        typer.echo("  • 別のモデルを試す: --model sonnet または --model opus", err=True)
        raise typer.Exit(1)

    except AnalysisError as e:
        typer.echo(f"\n❌ 分析エラー: {e}", err=True)
        raise typer.Exit(1)

    except KeyboardInterrupt:
        typer.echo("\n⚠️  分析が中断されました (Ctrl+C)", err=True)
        raise typer.Exit(130)  # 標準的なSIGINT終了コード

    except ClickExit:
        # typer.Exit例外は再発生させる（正常な終了処理）
        raise

    except Exception as e:
        typer.echo(f"\n❌ 予期しないエラー: {e}", err=True)
        if debug:
            import traceback

            traceback.print_exc()
        raise typer.Exit(1)


# cacheコマンドグループ（スタブ）
cache_app = typer.Typer(help="キャッシュ管理コマンド")
app.add_typer(cache_app, name="cache")


@cache_app.command(name="stats")
def cache_stats_command() -> None:
    """キャッシュ統計を表示"""
    try:
        # デフォルトキャッシュ設定でキャッシュインスタンス作成
        cache_config = CacheConfig()
        cache = AnalysisCache(cache_config)

        # 統計取得
        stats = cache.get_statistics()

        console = Console()
        console.print("📊 Cache Statistics", style="bold blue")
        console.print(f"   Entries: {stats.total_entries}", style="white")

        if stats.total_entries > 0:
            console.print(
                f"   Hit Rate: {stats.hit_rate:.1%}",
                style="green" if stats.hit_rate > 0.5 else "yellow",
            )
            console.print(f"   Disk Usage: {stats.disk_usage_mb:.1f}MB", style="white")

            if stats.oldest_entry:
                console.print(
                    f"   Oldest Entry: {stats.oldest_entry.strftime('%Y-%m-%d %H:%M:%S')}",
                    style="dim",
                )
            if stats.newest_entry:
                console.print(
                    f"   Newest Entry: {stats.newest_entry.strftime('%Y-%m-%d %H:%M:%S')}",
                    style="dim",
                )

            console.print(f"   Hit Count: {stats.hit_count}", style="green")
            console.print(f"   Miss Count: {stats.miss_count}", style="red")

            if stats.expired_count > 0:
                console.print(f"   Expired: {stats.expired_count}", style="yellow")

            if stats.last_cleanup:
                console.print(
                    f"   Last Cleanup: {stats.last_cleanup.strftime('%Y-%m-%d %H:%M:%S')}",
                    style="dim",
                )
        else:
            console.print("   No cache entries found", style="dim")

    except Exception as e:
        typer.echo(f"❌ Failed to get cache statistics: {e}", err=True)
        raise typer.Exit(1)


@cache_app.command(name="clear")
def cache_clear_command(
    expired_only: Annotated[
        bool, typer.Option("--expired-only", help="期限切れエントリのみ削除")
    ] = False,
    confirm: Annotated[
        bool, typer.Option("--yes", "-y", help="確認なしで実行")
    ] = False,
) -> None:
    """キャッシュをクリア"""
    try:
        # デフォルトキャッシュ設定でキャッシュインスタンス作成
        cache_config = CacheConfig()
        cache = AnalysisCache(cache_config)

        console = Console()

        if expired_only:
            # 期限切れのみ削除
            import asyncio

            deleted = asyncio.run(cache.cleanup_expired())
            console.print(f"🗑️  Deleted {deleted} expired cache entries", style="green")
        else:
            # 全削除の確認
            if not confirm:
                stats = cache.get_statistics()
                if stats.total_entries == 0:
                    console.print("No cache entries to clear", style="dim")
                    return

                console.print(
                    f"⚠️  This will delete all {stats.total_entries} cache entries ({stats.disk_usage_mb:.1f}MB)",
                    style="yellow",
                )
                confirmed = typer.confirm("Are you sure?")
                if not confirmed:
                    console.print("Operation cancelled", style="dim")
                    return

            # 全削除実行
            deleted = cache.clear_all()
            console.print(
                f"🗑️  Cleared all cache entries: {deleted} files deleted", style="green"
            )

    except Exception as e:
        typer.echo(f"❌ Failed to clear cache: {e}", err=True)
        raise typer.Exit(1)


@cache_app.command(name="cleanup")
def cache_cleanup_command() -> None:
    """期限切れキャッシュを自動クリーンアップ"""
    try:
        # デフォルトキャッシュ設定でキャッシュインスタンス作成
        cache_config = CacheConfig()
        cache = AnalysisCache(cache_config)

        console = Console()
        console.print("🧹 Cleaning up expired cache entries...", style="blue")

        import asyncio

        deleted = asyncio.run(cache.cleanup_expired())

        if deleted > 0:
            console.print(f"✅ Deleted {deleted} expired entries", style="green")
        else:
            console.print("✅ No expired entries found", style="dim")

    except Exception as e:
        typer.echo(f"❌ Cache cleanup failed: {e}", err=True)
        raise typer.Exit(1)


# エントリポイント
def run() -> None:
    """CLIアプリケーションを実行"""
    try:
        app()
    except KeyboardInterrupt:
        typer.echo("\n⚠️  操作が中断されました", err=True)
        sys.exit(130)  # 標準的なCtrl+C終了コード
    except ClickExit as e:
        # typer.Exit例外は正常な終了処理（違反検出時など）
        # エントリーポイント経由では例外を投げずに直接終了する
        sys.exit(e.exit_code)
    except SystemExit:
        # sys.exit()呼び出しはそのまま再発生させる
        raise
    except Exception as e:
        typer.secho(
            f"❌ 予期しないエラー (run函数): {e}", fg=typer.colors.RED, err=True
        )
        logging.exception("予期しないエラー")
        sys.exit(1)


if __name__ == "__main__":
    run()
