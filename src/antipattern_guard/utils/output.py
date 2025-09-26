"""出力管理システム - Rich出力とJSON保存"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.text import Text

from ..core.models import (
    AnalysisResult,
    FileAnalysisResult,
    OutputManagerSettings,
    Violation,
)

logger = logging.getLogger(__name__)


class OutputManager:
    """出力管理クラス

    JSON保存とRich出力の統合管理
    """

    def __init__(self, settings: OutputManagerSettings):
        """初期化

        Args:
            settings: OutputManager設定オブジェクト
        """
        self.settings = settings
        self.output_dir = settings.output_dir
        self._ensure_directories()

    def _ensure_directories(self) -> None:
        """必要なディレクトリを作成"""
        directories = [
            self.output_dir / "results",
            self.output_dir / "logs",
        ]
        for dir_path in directories:
            dir_path.mkdir(parents=True, exist_ok=True)

    def save_result(
        self,
        result: AnalysisResult,
        output_path: Optional[Path] = None,
        no_save: bool = False,
    ) -> Optional[Path]:
        """結果を保存

        Args:
            result: 分析結果
            output_path: 出力パス（Noneの場合は自動生成）
            no_save: 保存しない場合True

        Returns:
            Optional[Path]: 保存先パス（保存した場合）
        """
        if no_save:
            return None

        # auto_save設定のチェック
        if output_path is None and not self.settings.auto_save:
            return None

        if output_path:
            # 明示的な出力先指定
            if output_path.is_dir():
                output_path = self._generate_timestamped_path(output_path)
        else:
            # デフォルト自動保存
            date_dir = self.output_dir / "results" / datetime.now().strftime("%Y-%m-%d")
            date_dir.mkdir(parents=True, exist_ok=True)
            output_path = self._generate_timestamped_path(date_dir)

        # JSONとして保存
        try:
            output_path.write_text(result.to_json())
            logger.info(f"Results saved to {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Failed to save results: {e}")
            raise

    def _generate_timestamped_path(self, directory: Path) -> Path:
        """タイムスタンプ付きファイル名生成

        Args:
            directory: 保存先ディレクトリ

        Returns:
            Path: タイムスタンプ付きパス
        """
        timestamp = datetime.now().strftime("%H-%M-%S")
        return directory / f"{timestamp}_analysis.json"

    def save_debug_log(self, log_content: str) -> Path:
        """デバッグログ保存

        Args:
            log_content: ログ内容

        Returns:
            Path: 保存先パス
        """
        date_dir = self.output_dir / "logs" / datetime.now().strftime("%Y-%m-%d")
        date_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%H-%M-%S")
        log_path = date_dir / f"{timestamp}_debug.log"
        log_path.write_text(log_content)
        return log_path


class RichOutputManager:
    """Rich出力管理"""

    def __init__(self) -> None:
        """初期化"""
        self.console = Console()

    def display_results(
        self,
        result: AnalysisResult,
        save_path: Optional[Path] = None,
        json_only: bool = False,
    ) -> None:
        """結果を表示

        Args:
            result: 分析結果
            save_path: 保存先パス
            json_only: JSON出力のみの場合True
        """
        if json_only:
            # JSON出力のみ
            if save_path:
                self.console.print(f"✅ Results saved to: {save_path}", style="green")
            else:
                # 標準出力にJSON出力
                self.console.print(result.to_json())
            return

        # Rich形式で表示
        self._display_rich_format(result)

        # 保存パスを表示
        if save_path:
            self.console.print(
                "\\n✅ Analysis complete. Results saved to:", style="green bold"
            )
            self.console.print(f"   {save_path}", style="dim")

    def _display_rich_format(self, result: AnalysisResult) -> None:
        """Rich形式で結果表示

        Args:
            result: 分析結果
        """
        for file_result in result.files:
            self._display_file_result(file_result)

        # サマリー表示
        self._display_summary(result)

        # 中断情報がある場合
        if result.is_partial:
            self._display_interruption_info(result)

    def _display_file_result(self, file_result: FileAnalysisResult) -> None:
        """単一ファイルの結果表示

        Args:
            file_result: ファイル分析結果
        """
        # ヘッダーパネル
        header_text = Text()
        header_text.append("📁 File: ", style="bold blue")
        header_text.append(str(file_result.file_path))
        header_text.append("\\n")
        header_text.append("⚡ Model: ", style="bold yellow")
        header_text.append(
            f"{file_result.model_used} ({file_result.analysis_time:.1f}s)"
        )
        header_text.append("\\n")
        header_text.append("🔍 Found ", style="bold")
        header_text.append(
            f"{len(file_result.violations)} violations", style="bold red"
        )

        self.console.print(Panel(header_text, title="Antipattern Analysis Report"))

        # 失敗レポートの表示
        if file_result.failure_report and file_result.failure_report.failed_rules:
            report = file_result.failure_report
            self.console.print(f"\\n{report.to_user_message()}", style="yellow")

            # 失敗詳細（簡潔に）
            self.console.print("\\n❌ Failed rules:", style="red")
            for rule_id, error in report.failed_rules:
                # エラーメッセージを要約
                error_summary = error.split("\\n")[0][:60]
                self.console.print(f"   • {rule_id}: {error_summary}...", style="dim")

            self.console.print("\\n💡 Troubleshooting:", style="green bold")
            self.console.print("   • Check debug logs: .antipattern/logs/failed_*.json")
            self.console.print(
                "   • Try different model: --model sonnet or --model opus"
            )
            self.console.print("   • Simplify rule descriptions")

        # 違反詳細
        for violation in file_result.violations:
            self._display_violation(violation)

    def _display_violation(self, violation: Violation) -> None:
        """違反の表示

        Args:
            violation: 違反情報
        """
        severity_emoji = {
            "critical": "❌",
            "high": "🔴",
            "medium": "⚠️",
            "low": "🟡",
        }.get(violation.severity.value, "ℹ️")

        severity_color = {
            "critical": "red bold",
            "high": "red",
            "medium": "yellow",
            "low": "green",
        }.get(violation.severity.value, "white")

        self.console.print(
            f"\\n{severity_emoji} {violation.severity.value.upper()}: "
            f"{violation.message} [Line {violation.line}]",
            style=severity_color,
        )
        self.console.print(f"   └─ {violation.code_snippet}", style="dim")
        if violation.suggestion:
            self.console.print(
                f"   💡 Suggestion: {violation.suggestion}", style="cyan"
            )

    def _display_summary(self, result: AnalysisResult) -> None:
        """サマリー表示

        Args:
            result: 分析結果
        """
        summary = result._generate_summary()
        by_severity = summary.get("by_severity", {})

        self.console.print(
            f"\\n📊 Summary: {result.total_violations} violations ", style="bold"
        )
        if isinstance(by_severity, dict):
            self.console.print(
                f"   ({by_severity.get('critical', 0)} critical, "
                f"{by_severity.get('high', 0)} high, "
                f"{by_severity.get('medium', 0)} medium, "
                f"{by_severity.get('low', 0)} low)"
            )

        # 実行時間とコスト（利用可能な場合）
        self.console.print(f"\\n⏱️  Total time: {result.total_time:.1f}s")
        if result.total_cost_usd > 0:
            self.console.print(f"💰 Total cost: ${result.total_cost_usd:.4f}")
        if result.total_input_tokens > 0:
            self.console.print(
                f"📊 Tokens: {result.total_input_tokens} input, "
                f"{result.total_output_tokens} output"
            )

    def _display_interruption_info(self, result: AnalysisResult) -> None:
        """中断情報表示

        Args:
            result: 分析結果
        """
        info = result.interruption_info
        if not info:
            return

        self.console.print("\\n⚠️  Analysis was interrupted:", style="yellow bold")

        if info.get("status") == "user_interrupted":
            self.console.print("   User interrupted (Ctrl+C)", style="yellow")
        elif info.get("status") == "partial_failure":
            self.console.print("   Some files failed analysis", style="yellow")

        completed = info.get("completed_files", 0)
        total = info.get("total_files", "?")
        self.console.print(f"   Completed: {completed}/{total} files", style="dim")

        if "failed_files" in info and isinstance(info["failed_files"], list):
            self.console.print("\\n   Failed files:", style="red")
            failed_files = info["failed_files"][:5]  # 最初の5つのみ表示
            for item in failed_files:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    file_path, error = item[0], item[1]
                    error_str = str(error)[:50] if error else "Unknown error"
                    self.console.print(
                        f"     • {file_path}: {error_str}...", style="dim"
                    )

    async def show_progress(self, total_files: int) -> tuple[Any, Any]:
        """進捗バーを表示

        Args:
            total_files: 総ファイル数

        Returns:
            tuple: (Progress, task_id)
        """
        progress = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            console=self.console,
        )
        progress.start()
        task = progress.add_task("Analyzing files...", total=total_files)
        return progress, task
