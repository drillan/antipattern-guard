# 実装ガイド仕様書

## 実装概要

antipattern-guard の実装ガイドです。Claude CLI基盤のシンプルアーキテクチャにより、保守しやすいコードベースを構築します。

## 開発環境セットアップ

### 必要環境

- Python 3.12+
- uv (パッケージマネージャー)
- Claude CLI (`claude` コマンド)
- Git

### プロジェクト初期化

```bash
# プロジェクトクローン
git clone https://github.com/user/antipattern-guard2.git
cd antipattern-guard2

# 依存関係インストール
uv sync

# Claude CLI確認
claude --version
```

## プロジェクト構造

```
antipattern-guard/
├── src/
│   └── antipattern_guard/
│       ├── __init__.py
│       ├── cli.py              # CLI エントリポイント
│       ├── core/
│       │   ├── __init__.py
│       │   ├── orchestrator.py # 分析統合管理
│       │   ├── models.py       # データモデル
│       │   └── exceptions.py   # カスタム例外
│       ├── integration/
│       │   ├── __init__.py
│       │   ├── claude_cli.py   # Claude CLI インターフェース
│       │   └── prompt_builder.py # プロンプト構築
│       ├── data/
│       │   ├── __init__.py
│       │   ├── rule_processor.py # ルール処理（継承）
│       │   ├── cache_manager.py  # キャッシュ管理（継承）
│       │   └── file_handler.py   # ファイル操作
│       └── utils/
│           ├── __init__.py
│           ├── config.py       # 設定管理
│           └── logging.py      # ログ設定
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── docs/
│   └── specs/                  # 仕様書（このディレクトリ）
├── pyproject.toml
└── README.md
```

## 実装フェーズ

### Phase 1: 基盤実装（Week 1）

#### 1.1 プロジェクト基盤

**目標**: 基本的なプロジェクト構造とCLIフレームワーク

**実装内容**:

```python
# src/antipattern_guard/__init__.py
"""antipattern-guard: AI時代のアンチパターン検出システム"""

__version__ = "0.0.2"
__author__ = "antipattern-guard team"

from .core.models import AnalysisResult, Violation
from .core.orchestrator import AnalysisOrchestrator

__all__ = ["AnalysisResult", "Violation", "AnalysisOrchestrator"]
```

**受け入れ条件**:
- パッケージとして正常にインポート可能
- バージョン情報が取得可能
- 基本的な型ヒントが定義済み

#### 1.2 CLI基盤実装

**目標**: typerベースの基本CLIフレームワーク

**実装内容**:

```python
# src/antipattern_guard/cli.py
import typer
from typing import Annotated, List
from pathlib import Path
from enum import Enum

from .utils.config import load_config
from .utils.logging import setup_logging
from .core.orchestrator import AnalysisOrchestrator

app = typer.Typer(
    name="antipattern",
    help="AI時代のアンチパターン検出システム",
    no_args_is_help=True
)

class ClaudeModel(str, Enum):
    HAIKU = "haiku"
    SONNET = "sonnet"
    OPUS = "opus"

@app.command()
def check(
    path: Annotated[Path, typer.Argument(
        help="分析対象ファイル/ディレクトリ",
        exists=True,
        file_okay=True,
        dir_okay=True
    )],
    rules: Annotated[List[Path], typer.Option(
        "--rules", "-r",
        help="アンチパターンルールファイル",
        exists=True,
        file_okay=True
    )],
    model: Annotated[Optional[ClaudeModel], typer.Option(
        "--model", "-m",
        help="使用するClaudeモデル（省略時はClaude CLIデフォルト）"
    )] = None,
    json_output: Annotated[bool, typer.Option(
        "--json/--no-json",
        help="JSON形式で出力（デフォルト：有効）"
    )] = True,
    timeout: Annotated[float, typer.Option(
        "--timeout", "-t",
        help="分析タイムアウト（秒）",
        min=1.0,
        max=3600.0
    )] = 60.0,
) -> None:
    """ファイル/ディレクトリのアンチパターン分析を実行"""

    # ロギングセットアップ
    setup_logging()

    output_manager = OutputManager(load_config())
    result = None

    try:
        # 設定読み込み
        config = load_config()

        # 分析実行
        orchestrator = AnalysisOrchestrator(config)

        if path.is_file():
            result = orchestrator.analyze_file(path, rules, model, timeout)
        else:
            result = orchestrator.analyze_directory(path, rules, model, timeout)

    except Exception as e:
        # エラー時でも部分結果があれば保存
        if hasattr(e, 'partial_result') and e.partial_result:
            result = e.partial_result
            typer.echo(f"⚠️  Analysis interrupted: {e}", err=True)
            typer.echo(f"📁 Saving partial results...", err=True)
        else:
            typer.echo(f"❌ Analysis failed: {e}", err=True)
            raise typer.Exit(1)

    # 結果保存と出力（正常時も中断時も）
    if result:
        # JSON保存を優先実行
        save_path = None
        try:
            save_path = output_manager.save_result(result, output_path, no_save)
        except Exception as save_error:
            typer.echo(f"⚠️  Failed to save results: {save_error}", err=True)

        # 出力表示
        if json_only:
            if save_path:
                typer.echo(f"✅ Results saved to: {save_path}")
            else:
                # 保存に失敗した場合は標準出力にJSON出力
                typer.echo(result.to_json())
        else:
            # Rich表示
            rich_manager = RichOutputManager()
            rich_manager.display_results(result, save_path, json_only)

            # 中断時の追加情報表示
            if result.is_partial:
                info = result.interruption_info
                typer.echo(f"\n⚠️  Analysis was interrupted:", err=True)
                typer.echo(f"   Completed: {info['completed_files']}/{info.get('total_files', '?')} files", err=True)
                if save_path:
                    typer.echo(f"   Partial results saved to: {save_path}", err=True)

def main():
    app()

if __name__ == "__main__":
    main()
```

**受け入れ条件**:
- `antipattern check --help` が正常に動作
- 引数・オプションの型チェックが機能
- エラー時の適切な終了コード

#### 1.3 データモデル定義

**目標**: 型安全なデータ構造定義

**実装内容**:

```python
# src/antipattern_guard/core/models.py
from pydantic import BaseModel, BaseSettings, Field, validator, ValidationError
from typing import List, Dict, Any, Optional
from pathlib import Path
from enum import Enum
import json
from datetime import datetime

class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

# Claude CLI応答の完全モデル化
class ServerToolUse(BaseModel):
    """Claude CLI server tool use情報"""
    web_search_requests: int

class CacheCreation(BaseModel):
    """Claude CLIキャッシュ作成情報"""
    ephemeral_1h_input_tokens: int
    ephemeral_5m_input_tokens: int

class Usage(BaseModel):
    """Claude CLI使用量統計"""
    input_tokens: int
    cache_creation_input_tokens: int
    cache_read_input_tokens: int
    output_tokens: int
    server_tool_use: ServerToolUse
    service_tier: str
    cache_creation: CacheCreation

class ModelUsage(BaseModel):
    """モデル別使用量統計"""
    inputTokens: int
    outputTokens: int
    cacheReadInputTokens: int
    cacheCreationInputTokens: int
    webSearchRequests: int
    costUSD: float
    contextWindow: int

class ClaudeResponse(BaseModel):
    """Claude CLI応答の完全なデータモデル"""
    type: str
    subtype: str
    is_error: bool
    duration_ms: int
    duration_api_ms: int
    num_turns: int
    result: str
    session_id: str
    total_cost_usd: float
    usage: Usage
    modelUsage: Dict[str, ModelUsage]
    permission_denials: List[str]
    uuid: str

class Violation(BaseModel):
    """アンチパターン違反情報"""
    rule_id: str
    severity: Severity
    line: int = Field(ge=0, description="行番号（0は不明）")
    column: int = Field(ge=0, default=0, description="列番号（0は不明）")
    message: str = Field(description="違反内容の説明")
    code_snippet: str = Field(min_length=1, alias="matched_text", description="問題となるコード")
    suggestion: str = Field(default="", description="改善提案")
    confidence: float = Field(ge=0.0, le=1.0, default=1.0, description="信頼度")

    @validator('code_snippet')
    def validate_code_snippet(cls, v):
        """必須フィールドの厳格バリデーション"""
        if not v or not v.strip():
            raise ValueError('matched_text is required and must be non-empty')
        return v.strip()

    @validator('message')
    def validate_message(cls, v):
        """メッセージの正規化"""
        return v.strip() if v else ""

    class Config:
        # フィールドエイリアス対応（LLMの応答揺れに対応）
        allow_population_by_field_name = True

class AnalysisFailureReport(BaseModel):
    """分析失敗レポート"""
    total_rules: int = Field(ge=0, description="総ルール数")
    successful_rules: int = Field(ge=0, description="成功ルール数")
    failed_rules: List[Tuple[str, str]] = Field(default_factory=list, description="失敗ルール詳細")

    @validator('successful_rules')
    def validate_successful_rules(cls, v, values):
        """成功ルール数が総数を超えないことを確認"""
        total = values.get('total_rules', 0)
        if v > total:
            raise ValueError(f"successful_rules ({v}) cannot exceed total_rules ({total})")
        return v

    @property
    def success_rate(self) -> float:
        return self.successful_rules / self.total_rules if self.total_rules > 0 else 0.0

    @property
    def has_any_results(self) -> bool:
        return self.successful_rules > 0

    def to_user_message(self) -> str:
        """ユーザー向けメッセージ"""
        if self.success_rate == 1.0:
            return f"✅ All {self.total_rules} rules analyzed successfully"
        elif self.success_rate == 0.0:
            return f"❌ All {self.total_rules} rules failed analysis"
        else:
            return f"⚠️  {self.successful_rules}/{self.total_rules} rules succeeded ({self.success_rate:.1%})"

class FileAnalysisResult(BaseModel):
    """単一ファイルの分析結果（Claude メトリクス対応）"""
    file_path: Path
    violations: List[Violation]
    analysis_time: float = Field(ge=0.0, description="分析実行時間（秒）")
    model_used: str = Field(description="使用したモデル名")
    cache_hit: bool = Field(default=False, description="キャッシュヒットの有無")
    file_size: int = Field(ge=0, description="ファイルサイズ（バイト）")
    line_count: int = Field(ge=0, description="行数")
    failure_report: Optional[AnalysisFailureReport] = None

    # Claude CLI メトリクス（新規追加）
    claude_metrics: Optional['ClaudeExecutionMetrics'] = Field(None, description="Claude実行詳細")

    model_config = ConfigDict(
        # Path型のJSON対応
        json_encoders={
            Path: str
        }
    )

class ClaudeExecutionMetrics(BaseModel):
    """Claude CLI実行メトリクス"""
    duration_ms: int = Field(ge=0, description="総実行時間（ミリ秒）")
    duration_api_ms: int = Field(ge=0, description="API通信時間（ミリ秒）")
    num_turns: int = Field(ge=1, description="対話ターン数")
    total_cost_usd: float = Field(ge=0.0, description="総コスト（USD）")
    session_id: str = Field(description="セッションID")

    # 使用量統計
    input_tokens: int = Field(ge=0, description="入力トークン数")
    output_tokens: int = Field(ge=0, description="出力トークン数")
    cache_creation_tokens: int = Field(ge=0, description="キャッシュ作成トークン数")
    cache_read_tokens: int = Field(ge=0, description="キャッシュ読み取りトークン数")

    # モデル別詳細使用量
    model_usage: Dict[str, ModelUsage] = Field(description="モデル別使用統計")

    # エラー・権限情報
    is_error: bool = Field(description="エラー発生の有無")
    permission_denials: List[str] = Field(default_factory=list, description="権限拒否一覧")
    uuid: str = Field(description="実行UUID")

    @classmethod
    def from_claude_response(cls, response: ClaudeResponse) -> 'ClaudeExecutionMetrics':
        """Claude応答からメトリクスを抽出"""
        return cls(
            duration_ms=response.duration_ms,
            duration_api_ms=response.duration_api_ms,
            num_turns=response.num_turns,
            total_cost_usd=response.total_cost_usd,
            session_id=response.session_id,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            cache_creation_tokens=response.usage.cache_creation_input_tokens,
            cache_read_tokens=response.usage.cache_read_input_tokens,
            model_usage=response.modelUsage,
            is_error=response.is_error,
            permission_denials=response.permission_denials,
            uuid=response.uuid
        )

class AnalysisResult(BaseModel):
    """分析結果の統合情報"""
    files: List[FileAnalysisResult]
    total_time: float = Field(ge=0.0, description="総実行時間（秒）")
    total_violations: int = Field(ge=0, description="総違反数")
    timestamp: datetime = Field(default_factory=datetime.now, description="分析実行時刻")
    version: str = Field(default="0.0.2", description="バージョン")
    interruption_info: Optional[Dict[str, Any]] = Field(None, description="中断情報")

    @property
    def is_partial(self) -> bool:
        """部分結果かどうかを判定"""
        return self.interruption_info is not None

    @property
    def completion_status(self) -> str:
        """完了状態を取得"""
        if not self.interruption_info:
            return "completed"
        return self.interruption_info.get("status", "interrupted")

    @property
    def total_cost_usd(self) -> float:
        """総コストを計算"""
        return sum(
            f.claude_metrics.total_cost_usd
            for f in self.files
            if f.claude_metrics
        )

    @property
    def total_input_tokens(self) -> int:
        """総入力トークン数を計算"""
        return sum(
            f.claude_metrics.input_tokens
            for f in self.files
            if f.claude_metrics
        )

    @property
    def total_output_tokens(self) -> int:
        """総出力トークン数を計算"""
        return sum(
            f.claude_metrics.output_tokens
            for f in self.files
            if f.claude_metrics
        )

    model_config = ConfigDict(
        # 自動JSON出力対応
        json_encoders={
            datetime: lambda v: v.isoformat(),
            Path: str
        }
    )

    def display_rich(self, console: Optional['Console'] = None) -> None:
        """リッチフォーマットでコンソール出力"""
        from rich.console import Console
        from rich.panel import Panel
        from rich.table import Table
        from rich.text import Text

        if console is None:
            console = Console()

        # ヘッダーパネル
        for file_result in self.files:
            header_text = Text()
            header_text.append("📁 File: ", style="bold blue")
            header_text.append(str(file_result.file_path))
            header_text.append("\n")
            header_text.append("⚡ Model: ", style="bold yellow")
            header_text.append(f"{file_result.model_used} ({file_result.analysis_time:.1f}s)")
            header_text.append("\n")
            header_text.append("🔍 Found ", style="bold")
            header_text.append(f"{len(file_result.violations)} violations", style="bold red")

            console.print(Panel(header_text, title="Antipattern Analysis Report"))

            # 失敗レポートの表示
            if file_result.failure_report and file_result.failure_report.failed_rules:
                report = file_result.failure_report
                console.print(f"\n{report.to_user_message()}", style="yellow")

                # 失敗詳細（簡潔に）
                console.print("\n❌ Failed rules:", style="red")
                for rule_id, error in report.failed_rules:
                    # エラーメッセージを要約
                    error_summary = error.split('\n')[0][:60]
                    console.print(f"   • {rule_id}: {error_summary}...", style="dim")

                console.print("\n💡 Troubleshooting:", style="green bold")
                console.print("   • Check debug logs: .antipattern/logs/failed_*.json")
                console.print("   • Try different model: --model sonnet or --model opus")
                console.print("   • Simplify rule descriptions")

            # 違反詳細
            for violation in file_result.violations:
                severity_emoji = {
                    "critical": "❌",
                    "high": "🔴",
                    "medium": "⚠️",
                    "low": "🟡"
                }.get(violation.severity.value, "ℹ️")

                severity_color = {
                    "critical": "red bold",
                    "high": "red",
                    "medium": "yellow",
                    "low": "green"
                }.get(violation.severity.value, "white")

                console.print(f"\n{severity_emoji} {violation.severity.value.upper()}: {violation.message}",
                            style=severity_color)
                console.print(f"   └─ {violation.code_snippet}", style="dim")
                if violation.suggestion:
                    console.print(f"   💡 Suggestion: {violation.suggestion}", style="cyan")

        # サマリー
        summary = self._generate_summary()
        console.print(f"\n📊 Summary: {self.total_violations} violations ", style="bold")
        console.print(f"   ({summary['by_severity']['critical']} critical, "
                     f"{summary['by_severity']['high']} high, "
                     f"{summary['by_severity']['medium']} medium, "
                     f"{summary['by_severity']['low']} low)")

    def _generate_summary(self) -> Dict[str, Any]:
        """サマリー統計生成"""
        by_severity = {"critical": 0, "high": 0, "medium": 0, "low": 0}

        for file_result in self.files:
            for violation in file_result.violations:
                by_severity[violation.severity.value] += 1

        return {
            "total_violations": self.total_violations,
            "files_with_violations": len([f for f in self.files if f.violations]),
            "by_severity": by_severity
        }
```

**受け入れ条件**:
- すべてのデータクラスが型安全
- JSON/人間可読形式の出力が正常
- immutableなデータ構造

### Phase 2: Claude CLI統合（Week 1後半）

#### 2.1 Claude CLIインターフェース

**目標**: Claude CLI直接呼び出し機能

**実装内容**:

```python
# src/antipattern_guard/integration/claude_cli.py
import asyncio
import json
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional
import logging

from ..core.models import FileAnalysisResult, Violation, Severity
from ..core.exceptions import ClaudeAnalysisError

logger = logging.getLogger(__name__)

# カスタム例外の定義
class AnalysisError(Exception):
    """分析エラーの基底クラス"""
    pass

class CriticalFieldMissing(AnalysisError):
    """必須フィールドが存在しない"""
    pass

class CriticalFieldInvalid(AnalysisError):
    """必須フィールドが無効"""
    pass

class LLMResponseError(AnalysisError):
    """LLM応答の解析エラー"""

    def __init__(self, message: str, rule_id: str, raw_response: str = ""):
        super().__init__(message)
        self.rule_id = rule_id
        self.raw_response = raw_response[:500]  # 先頭500文字のみ保存

class PartialAnalysisError(AnalysisError):
    """部分結果を含む分析エラー"""

    def __init__(self, message: str, partial_result: AnalysisResult):
        super().__init__(message)
        self.partial_result = partial_result

# ViolationValidatorクラスは削除 - Pydanticが自動処理

class ClaudeInterface:
    """Claude CLI直接呼び出しインターフェース"""

    def __init__(self, model: Optional[str] = None, system_prompt: Optional[str] = None):
        self.model = model
        self.system_prompt = system_prompt
        self._validate_cli_availability()

    def _validate_cli_availability(self) -> None:
        """Claude CLI利用可能性チェック"""
        try:
            result = subprocess.run(
                ["claude", "--version"],
                capture_output=True,
                timeout=5
            )
            if result.returncode != 0:
                raise ClaudeAnalysisError("Claude CLI not available")
        except FileNotFoundError:
            raise ClaudeAnalysisError("Claude CLI not found. Please install: pip install claude-cli")

    async def analyze_file(
        self,
        file_path: Path,
        rules_content: str,
        timeout: float = 60.0
    ) -> FileAnalysisResult:
        """ファイル分析実行"""

        start_time = asyncio.get_event_loop().time()

        try:
            # ファイル読み込み
            content = file_path.read_text(encoding='utf-8')
            file_size = len(content)
            line_count = len(content.splitlines())

            # ルール別に分析を実行（各ルールのrule_idを管理）
            all_violations = []
            failed_rules = []
            claude_metrics_list = []
            rules_list = self._split_rules(rules_content)

            for rule_id, rule_content in rules_list:
                try:
                    # 単一ルールでの分析
                    prompt = self._build_prompt(file_path, content, rule_content)
                    result = await self._execute_claude_cli(prompt, timeout)
                    violations, metrics = self._parse_claude_response(result, rule_id)

                    all_violations.extend(violations)
                    claude_metrics_list.append(metrics)

                except LLMResponseError as e:
                    # ルール単位の失敗は記録し、他のルールは継続
                    failed_rules.append((rule_id, str(e)))
                    logger.warning(f"Rule '{rule_id}' analysis failed: {e}")

            # 失敗レポートの作成
            failure_report = AnalysisFailureReport(
                total_rules=len(rules_list),
                successful_rules=len(rules_list) - len(failed_rules),
                failed_rules=failed_rules
            )

            # Claude メトリクスの統合（最初の成功したルールのメトリクスを使用）
            primary_metrics = claude_metrics_list[0] if claude_metrics_list else None

            # 全ルールが失敗した場合のみ、ファイル分析失敗とする
            if not all_violations and failed_rules:
                error_details = "\n".join(f"  • {rule}: {error}" for rule, error in failed_rules)
                raise AnalysisError(
                    f"All rule analyses failed for {file_path}:\n{error_details}\n\n"
                    f"Troubleshooting:\n"
                    f"  • Try different model: --model sonnet or --model opus\n"
                    f"  • Simplify rule descriptions\n"
                    f"  • Check debug logs in .antipattern/logs/"
                )

            elapsed_time = asyncio.get_event_loop().time() - start_time

            return FileAnalysisResult(
                file_path=file_path,
                violations=all_violations,
                analysis_time=elapsed_time,
                model_used=self.model or "default",  # None対応
                cache_hit=False,
                file_size=file_size,
                line_count=line_count,
                failure_report=failure_report if failed_rules else None,
                claude_metrics=primary_metrics  # Claude CLI メトリクス追加
            )

        except Exception as e:
            logger.error(f"Analysis failed for {file_path}: {e}")
            raise ClaudeAnalysisError(f"Analysis failed: {e}")

    def _split_rules(self, rules_content: str) -> List[Tuple[str, str]]:
        """ルール文字列をルール別に分割"""
        # 複数ルールファイルが結合されている場合の分割
        # 形式: "## rule_name\n<content>\n\n## rule_name2\n<content>"
        rules = []

        if "## " in rules_content:
            # 複数ルールファイルの場合
            sections = rules_content.split("## ")
            for section in sections[1:]:  # 最初は空のため除外
                if '\n' in section:
                    rule_name, rule_content = section.split('\n', 1)
                    rules.append((rule_name.strip(), rule_content.strip()))
        else:
            # 単一ルールファイルの場合
            rules.append(("default", rules_content.strip()))

        return rules

    def _build_prompt(self, file_path: Path, content: str, rules: str) -> str:
        """分析プロンプト構築"""
        # PromptManagerを使用してプロンプトを読み込み
        prompt_manager = PromptManager()

        variables = {
            "file_name": file_path.name,
            "language": self._detect_language(file_path),
            "rules": rules,
            "content": content
        }

        # detectionプロンプトを読み込み、変数を展開
        prompt = prompt_manager.load_prompt("detection", variables)

        # 最小限のJSONスキーマを明確に指定
        prompt += """

以下のJSON形式で結果を返してください：

```json
{
  "violations": [
    {
      "severity": "critical|high|medium|low",
      "line": 行番号（数値）,
      "column": 列番号（数値、0でも可）,
      "matched_text": "問題となるコード文字列",
      "message": "違反内容の簡潔な説明",
      "suggestion": "具体的な改善提案",
      "confidence": 信頼度（0.0-1.0の数値）
    }
  ]
}
```

違反がない場合は `{"violations": []}` を返してください。"""

        return prompt

    async def _execute_claude_cli(self, prompt: str, timeout: float) -> str:
        """Claude CLI実行"""
        cmd = [
            "claude",
            "-p", prompt,
            "--output-format", "json"
        ]

        if self.model:  # modelが指定されている場合のみ追加
            cmd.extend(["--model", self.model])

        if self.system_prompt:
            cmd.extend(["--system-prompt", self.system_prompt])

        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout
            )
        except asyncio.TimeoutError:
            process.kill()
            raise ClaudeAnalysisError(f"Analysis timed out after {timeout} seconds")

        if process.returncode != 0:
            error_msg = stderr.decode('utf-8', errors='ignore')
            raise ClaudeAnalysisError(f"Claude CLI failed: {error_msg}")

        return stdout.decode('utf-8')

    def _parse_claude_response(self, response: str, rule_id: str) -> tuple[List[Violation], ClaudeExecutionMetrics]:
        """Pydantic自動解析 - 厳格でシンプル"""
        try:
            # Claude CLI応答の完全解析
            claude_response = ClaudeResponse.parse_raw(response)

            # LLM分析結果の抽出
            violations_data = self._extract_violations_json(claude_response.result)

            # Pydantic自動パース＋バリデーション
            violations = []
            for v_data in violations_data.get('violations', []):
                try:
                    # rule_idを自動注入
                    v_data['rule_id'] = rule_id
                    violation = Violation.parse_obj(v_data)  # Pydantic自動バリデーション
                    violations.append(violation)

                except ValidationError as e:
                    # Pydanticバリデーション失敗 = 必須データなし
                    self._save_failed_response(response, rule_id, str(e))
                    raise LLMResponseError(
                        f"Validation failed for rule '{rule_id}': {e}",
                        rule_id, response
                    )

            # メトリクス抽出
            metrics = ClaudeExecutionMetrics.from_claude_response(claude_response)

            return violations, metrics

        except (json.JSONDecodeError, ValidationError) as e:
            # パース失敗は明確にエラーとして処理
            self._save_failed_response(response, rule_id, str(e))
            raise LLMResponseError(
                f"Response parsing failed for rule '{rule_id}': {e}",
                rule_id, response
            )

    def _extract_violations_json(self, result_text: str) -> dict:
        """LLM結果からviolations JSONを抽出"""
        if '```json' in result_text:
            start = result_text.find('```json') + 7
            end = result_text.find('```', start)
            json_content = result_text[start:end].strip()
        else:
            json_content = result_text.strip()

        return json.loads(json_content)

    def _save_failed_response(self, response: str, rule_id: str, error: str) -> None:
        """失敗した応答を保存（デバッグ用）"""
        debug_info = {
            "timestamp": datetime.now().isoformat(),
            "rule_id": rule_id,
            "error": error,
            "raw_response": response[:1000],  # 先頭1000文字のみ
            "model": self.model or "default"
        }

        debug_file = Path(f".antipattern/logs/failed_analysis_{rule_id}_{int(time.time())}.json")
        debug_file.parent.mkdir(parents=True, exist_ok=True)
        debug_file.write_text(json.dumps(debug_info, indent=2, ensure_ascii=False))

        logger.info(f"Failed response saved to: {debug_file}")

    def _detect_language(self, file_path: Path) -> str:
        """ファイル拡張子から言語検出"""
        suffix_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.go': 'go',
            '.rs': 'rust',
            '.c': 'c',
            '.cpp': 'cpp',
            '.h': 'c'
        }
        return suffix_map.get(file_path.suffix.lower(), 'text')
```

**受け入れ条件**:
- Claude CLI実行が成功
- JSON応答の正確な解析
- エラー時の適切な例外処理
- タイムアウト制御の動作

#### 2.2 分析オーケストレーター

**目標**: 分析プロセスの統合管理

**実装内容**:

```python
# src/antipattern_guard/core/orchestrator.py
import asyncio
from pathlib import Path
from typing import List
from datetime import datetime
import logging

from .models import AnalysisResult, FileAnalysisResult
from ..integration.claude_cli import ClaudeInterface
from ..data.file_handler import FileHandler
from ..core.exceptions import AnalysisError

logger = logging.getLogger(__name__)

class AnalysisOrchestrator:
    """分析プロセスの統合管理"""

    def __init__(self, config: dict):
        self.config = config
        self.file_handler = FileHandler()

    def analyze_file(
        self,
        file_path: Path,
        rules: List[Path],
        model: str,
        timeout: float
    ) -> AnalysisResult:
        """単一ファイル分析"""
        return asyncio.run(self._analyze_file_async(file_path, rules, model, timeout))

    def analyze_directory(
        self,
        dir_path: Path,
        rules: List[Path],
        model: str,
        timeout: float
    ) -> AnalysisResult:
        """ディレクトリ分析"""
        return asyncio.run(self._analyze_directory_async(dir_path, rules, model, timeout))

    async def _analyze_file_async(
        self,
        file_path: Path,
        rules: List[Path],
        model: str,
        timeout: float
    ) -> AnalysisResult:
        """単一ファイル分析（非同期）"""
        start_time = asyncio.get_event_loop().time()

        # ルール読み込み・結合
        rules_content = self._load_and_combine_rules(rules)

        # Claude インターフェース作成
        claude = ClaudeInterface(model=model)

        # 分析実行
        file_result = await claude.analyze_file(file_path, rules_content, timeout)

        total_time = asyncio.get_event_loop().time() - start_time

        return AnalysisResult(
            files=[file_result],
            total_time=total_time,
            total_violations=len(file_result.violations),
            timestamp=datetime.now()
        )

    async def _analyze_directory_async(
        self,
        dir_path: Path,
        rules: List[Path],
        model: str,
        timeout: float
    ) -> AnalysisResult:
        """ディレクトリ分析（段階的保存対応）"""
        start_time = asyncio.get_event_loop().time()

        # ファイル検出
        target_files = self.file_handler.discover_files(dir_path)

        if not target_files:
            raise AnalysisError(f"No analyzable files found in {dir_path}")

        # ルール読み込み・結合
        rules_content = self._load_and_combine_rules(rules)

        # Claude インターフェース作成
        claude = ClaudeInterface(model=model)

        # 段階的保存マネージャー
        progressive_manager = ProgressiveOutputManager(self.config)
        completed_files = []

        try:
            semaphore = asyncio.Semaphore(4)  # 最大4並列

            for i, file_path in enumerate(target_files):
                try:
                    async with semaphore:
                        file_result = await claude.analyze_file(file_path, rules_content, timeout)
                        completed_files.append(file_result)

                        # 5ファイルごとに中間保存（オプション）
                        if len(completed_files) % 5 == 0:
                            await progressive_manager.save_progressive_results(
                                completed_files,
                                target_files[len(completed_files):]
                            )

                except Exception as e:
                    logger.error(f"File analysis failed for {file_path}: {e}")

                    # 途中結果を保存してから失敗処理
                    await progressive_manager.save_progressive_results(
                        completed_files,
                        target_files[len(completed_files):],
                        error_info=e
                    )

                    # 部分結果があれば部分結果として返す
                    if completed_files:
                        total_time = asyncio.get_event_loop().time() - start_time
                        return AnalysisResult(
                            files=completed_files,
                            total_time=total_time,
                            total_violations=sum(len(f.violations) for f in completed_files),
                            timestamp=datetime.now(),
                            interruption_info={
                                "completed_files": len(completed_files),
                                "total_files": len(target_files),
                                "remaining_files": [str(f) for f in target_files[len(completed_files):]],
                                "error": str(e),
                                "status": "interrupted",
                                "interruption_point": f"File {i+1}/{len(target_files)}: {file_path}"
                            }
                        )
                    else:
                        # 1つも成功していない場合は例外を再発生
                        raise

            # 正常完了
            total_time = asyncio.get_event_loop().time() - start_time
            return AnalysisResult(
                files=completed_files,
                total_time=total_time,
                total_violations=sum(len(f.violations) for f in completed_files),
                timestamp=datetime.now()
            )

        except KeyboardInterrupt as e:
            # Ctrl+C中断時の特別処理
            logger.info("Analysis interrupted by user")

            await progressive_manager.save_progressive_results(
                completed_files,
                target_files[len(completed_files):],
                error_info=e
            )

            if completed_files:
                total_time = asyncio.get_event_loop().time() - start_time
                return AnalysisResult(
                    files=completed_files,
                    total_time=total_time,
                    total_violations=sum(len(f.violations) for f in completed_files),
                    timestamp=datetime.now(),
                    interruption_info={
                        "completed_files": len(completed_files),
                        "total_files": len(target_files),
                        "remaining_files": [str(f) for f in target_files[len(completed_files):]],
                        "error": "User interrupted (Ctrl+C)",
                        "status": "user_interrupted"
                    }
                )
            else:
                raise

class OutputManager:
    """出力管理クラス"""

    def __init__(self, config: Config):
        self.config = config
        self.base_dir = Path(".antipattern")

    def _load_and_combine_rules(self, rule_files: List[Path]) -> str:
        """ルールファイル読み込み・結合"""
        combined_rules = []

        for rule_file in rule_files:
            try:
                content = rule_file.read_text(encoding='utf-8')
                combined_rules.append(f"## {rule_file.stem}\\n{content}")
            except Exception as e:
                logger.error(f"Failed to load rule file {rule_file}: {e}")
                raise AnalysisError(f"Failed to load rule file: {rule_file}")

        return "\\n\\n".join(combined_rules)
```

**受け入れ条件**:
- 単一ファイル分析が正常動作
- ディレクトリ並列分析が正常動作
- エラー時の適切な例外処理
- 並列度制限の動作

### Phase 3: 継承機能実装（Week 2）

#### 3.1 ルール圧縮システム移植

**目標**: 既存のルール圧縮機能を継承

**実装方針**:
- 既存プロジェクトの `core/json_cache.py` からRuleCompressor関連コードを移植
- 91%トークン削減機能を保持
- 新しいアーキテクチャに適応

#### 3.2 キャッシュシステム移植

**目標**: 既存のキャッシュ機能を継承

**実装方針**:
- 既存プロジェクトの `cache/` ディレクトリから選択的移植
- JSONCacheManagerを簡素化
- ハッシュベースキーイング維持

#### 3.3 設定管理システム

**目標**: 階層化設定システム実装

**実装内容**:

```python
# src/antipattern_guard/utils/config.py
from pathlib import Path
from typing import Dict, Any, Optional
import yaml
import os

class CacheConfig(BaseModel):
    """キャッシュ設定"""
    enabled: bool = Field(default=True, description="キャッシュ有効化")
    ttl: int = Field(default=3600, ge=1, description="TTL（秒）")
    directory: str = Field(default=".antipattern/cache", description="キャッシュディレクトリ")

class OutputConfig(BaseModel):
    """出力設定"""
    format: str = Field(default="json", regex="^(json|yaml)$", description="出力形式")
    indent: int = Field(default=2, ge=0, le=8, description="JSONインデント")
    auto_save: bool = Field(default=True, description="自動保存")
    default_dir: str = Field(default=".antipattern/results", description="デフォルト出力先")

class RulesConfig(BaseModel):
    """ルール設定"""
    sources: List[str] = Field(
        default_factory=lambda: [".antipattern/rules/*.md", ".antipattern/rules/*.yaml"],
        description="ルールファイルソース"
    )
    auto_discover: bool = Field(default=True, description="自動発見")

class Config(BaseSettings):
    """設定管理クラス（Pydanticベース・5層階層）"""
    model: Optional[str] = Field(None, regex="^(haiku|sonnet|opus)$", description="Claudeモデル")
    timeout: float = Field(default=60.0, ge=1.0, le=3600.0, description="タイムアウト（秒）")
    cache: CacheConfig = Field(default_factory=CacheConfig, description="キャッシュ設定")
    output: OutputConfig = Field(default_factory=OutputConfig, description="出力設定")
    rules: RulesConfig = Field(default_factory=RulesConfig, description="ルール設定")

    class Config:
        # 環境変数自動読み込み
        env_prefix = "ANTIPATTERN_"
        env_nested_delimiter = "__"

        # YAMLファイル読み込み用
        @classmethod
        def customise_sources(cls, init_settings, env_settings, file_secret_settings):
            return (
                init_settings,
                yaml_settings_source,
                env_settings,
                file_secret_settings,
            )

def yaml_settings_source(settings: BaseSettings) -> Dict[str, Any]:
    """YAML設定ファイルの読み込み"""
    config_data = {}

    # 5層階層の読み込み（優先度順）
    config_files = [
        Path.home() / '.antipattern' / 'config.yaml',  # ユーザー設定
        Path('.antipattern/config.yaml'),              # プロジェクト設定
    ]

    for config_file in config_files:
        if config_file.exists():
            try:
                import yaml
                with open(config_file) as f:
                    config_data.update(yaml.safe_load(f) or {})
            except Exception as e:
                logger.warning(f"Failed to load {config_file}: {e}")

    return config_data
```

#### 3.4 出力管理システム

**目標**: 自動保存機能付き出力管理

**実装内容**:

```python
# src/antipattern_guard/utils/output.py
from pathlib import Path
from datetime import datetime
from typing import Optional
import json
import time

class ProgressiveOutputManager:
    """段階的結果保存機能"""

    def __init__(self, config: Config):
        self.config = config
        self.base_dir = Path(".antipattern")
        self._ensure_directories()

    async def save_progressive_results(
        self,
        completed_files: List[FileAnalysisResult],
        remaining_files: List[Path],
        error_info: Optional[Exception] = None
    ) -> Path:
        """段階的結果保存（途中停止時も保存）"""

        # 部分的なAnalysisResultを作成
        partial_result = AnalysisResult(
            files=completed_files,
            total_time=sum(f.analysis_time for f in completed_files),
            total_violations=sum(len(f.violations) for f in completed_files),
            timestamp=datetime.now(),
            interruption_info={
                "completed_files": len(completed_files),
                "remaining_files": [str(f) for f in remaining_files],
                "error": str(error_info) if error_info else None,
                "status": "interrupted" if error_info else "partial_save"
            }
        )

        # 即座にJSON保存
        return await self._save_with_interruption_info(partial_result)

    async def _save_with_interruption_info(self, result: AnalysisResult) -> Path:
        """中断情報付きで結果を保存"""
        date_dir = self.base_dir / "results" / datetime.now().strftime("%Y-%m-%d")
        date_dir.mkdir(parents=True, exist_ok=True)

        # 中断時は特別なファイル名
        if result.is_partial:
            timestamp = datetime.now().strftime("%H-%M-%S")
            filename = f"{timestamp}_partial_analysis.json"
        else:
            timestamp = datetime.now().strftime("%H-%M-%S")
            filename = f"{timestamp}_analysis.json"

        output_path = date_dir / filename
        output_path.write_text(result.to_json())

        return output_path

class OutputManager:
    """出力管理クラス"""

    def __init__(self, config: Config):
        self.config = config
        self.base_dir = Path(".antipattern")
        self._ensure_directories()

    def _ensure_directories(self):
        """必要なディレクトリを作成"""
        directories = [
            self.base_dir / "results",
            self.base_dir / "logs",
            self.base_dir / "prompts",
            self.base_dir / "cache" / "rules",
            self.base_dir / "cache" / "analysis"
        ]
        for dir_path in directories:
            dir_path.mkdir(parents=True, exist_ok=True)

    def save_result(self, result: AnalysisResult,
                   output_path: Optional[Path] = None,
                   no_save: bool = False) -> Optional[Path]:
        """結果を保存"""
        if no_save:
            return None

        if output_path:
            # 明示的な出力先指定
            if output_path.is_dir():
                output_path = self._generate_timestamped_path(output_path)
        elif self.config.get("output.auto_save", True):
            # デフォルト自動保存
            date_dir = self.base_dir / "results" / datetime.now().strftime("%Y-%m-%d")
            date_dir.mkdir(parents=True, exist_ok=True)
            output_path = self._generate_timestamped_path(date_dir)
        else:
            return None

        output_path.write_text(result.to_json())
        return output_path

    def _generate_timestamped_path(self, directory: Path) -> Path:
        """タイムスタンプ付きファイル名生成"""
        timestamp = datetime.now().strftime("%H-%M-%S")
        return directory / f"{timestamp}_analysis.json"

    def save_debug_log(self, log_content: str):
        """デバッグログ保存"""
        date_dir = self.base_dir / "logs" / datetime.now().strftime("%Y-%m-%d")
        date_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%H-%M-%S")
        log_path = date_dir / f"{timestamp}_debug.log"
        log_path.write_text(log_content)
        return log_path
```

#### 3.5 プロンプト管理システム

**目標**: プロンプトファイルの読み込みと管理

**実装内容**:

```python
# src/antipattern_guard/utils/prompt_manager.py
from pathlib import Path
from typing import Dict, Optional
import re

class PromptManager:
    """プロンプトファイル管理"""

    def __init__(self, prompts_dir: Path = Path(".antipattern/prompts")):
        self.prompts_dir = prompts_dir
        self._cache: Dict[str, str] = {}

    def load_prompt(self, prompt_type: str,
                    variables: Optional[Dict[str, str]] = None) -> str:
        """プロンプトファイルを読み込み、変数を展開"""
        # キャッシュチェック
        if prompt_type not in self._cache:
            prompt_file = self.prompts_dir / f"{prompt_type}.md"

            if prompt_file.exists():
                self._cache[prompt_type] = prompt_file.read_text(encoding="utf-8")
            else:
                # デフォルトプロンプトを返す
                self._cache[prompt_type] = self._get_default_prompt(prompt_type)

        prompt = self._cache[prompt_type]

        # 変数展開
        if variables:
            for key, value in variables.items():
                prompt = prompt.replace(f"{{{key}}}", value)

        return prompt

    def _get_default_prompt(self, prompt_type: str) -> str:
        """デフォルトプロンプトを返す"""
        defaults = {
            "system": "あなたは経験豊富なソフトウェアエンジニアです。",
            "detection": """以下のコードを分析し、アンチパターンを検出してください。

ファイル: {file_name}
言語: {language}

適用ルール:
{rules}

コード:
```{language}
{content}
```""",
            "compression": "以下のルールを圧縮し、トークン数を削減してください。"
        }
        return defaults.get(prompt_type, "")

    def create_default_prompts(self):
        """デフォルトプロンプトファイルを生成"""
        self.prompts_dir.mkdir(parents=True, exist_ok=True)

        prompts = {
            "system.md": """あなたは経験豊富なソフトウェアエンジニアで、コードレビューの専門家です。
特に以下の観点に注目してください：
- セキュリティ上の問題
- パフォーマンスの問題
- 保守性の問題""",

            "detection.md": """以下のコードを分析し、アンチパターンを検出してください。

ファイル: {file_name}
言語: {language}

適用ルール:
{rules}

コード:
```{language}
{content}
```""",

            "compression.md": """以下のアンチパターンルールを圧縮し、重要な情報を保持しながらトークン数を削減してください。

圧縮基準:
- 重複する説明を統合
- 冗長な表現を簡潔に
- 例示は代表的なもののみ保持

元のルール:
{rules}"""
        }

        for filename, content in prompts.items():
            file_path = self.prompts_dir / filename
            if not file_path.exists():
                file_path.write_text(content, encoding="utf-8")
```

#### 3.6 Rich出力管理

**目標**: Richライブラリを使用した美しいコンソール出力

**実装内容**:

```python
# src/antipattern_guard/utils/rich_output.py
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.live import Live
from typing import Optional
import asyncio

class RichOutputManager:
    """リッチ出力管理"""

    def __init__(self):
        self.console = Console()

    def display_results(self, result: AnalysisResult,
                       save_path: Optional[Path] = None,
                       json_only: bool = False) -> None:
        """結果を表示"""
        if json_only:
            # JSON出力のみ
            if save_path:
                self.console.print(f"✅ Results saved to: {save_path}", style="green")
            return

        # Richフォーマットで表示
        result.display_rich(self.console)

        # 保存パスを表示
        if save_path:
            self.console.print(f"\n✅ Analysis complete. Results saved to:", style="green bold")
            self.console.print(f"   {save_path}", style="dim")

    async def show_progress(self, total_files: int) -> Progress:
        """進捗バーを表示"""
        progress = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            console=self.console
        )
        progress.start()
        task = progress.add_task("Analyzing files...", total=total_files)
        return progress, task
```

### Phase 4: 完成・テスト（Week 2後半）

#### 4.1 包括的テスト実装

**単体テスト例**:

```python
# tests/unit/test_claude_interface.py
import pytest
from unittest.mock import AsyncMock, patch
from pathlib import Path

from antipattern_guard.integration.claude_cli import ClaudeInterface
from antipattern_guard.core.exceptions import ClaudeAnalysisError

class TestClaudeInterface:

    @pytest.fixture
    def claude_interface(self):
        return ClaudeInterface()  # デフォルト動作（Claude CLIのデフォルトモデル）をテスト

    @patch('subprocess.run')
    def test_validate_cli_availability_success(self, mock_run, claude_interface):
        mock_run.return_value.returncode = 0
        claude_interface._validate_cli_availability()  # Should not raise

    @patch('subprocess.run')
    def test_validate_cli_availability_failure(self, mock_run):
        mock_run.side_effect = FileNotFoundError()

        with pytest.raises(ClaudeAnalysisError, match="Claude CLI not found"):
            ClaudeInterface()

    def test_build_prompt(self, claude_interface):
        file_path = Path("test.py")
        content = "def test(): pass"
        rules = "No empty functions"

        prompt = claude_interface._build_prompt(file_path, content, rules)

        assert "test.py" in prompt
        assert content in prompt
        assert rules in prompt
        assert "```python" in prompt
```

**統合テスト例**:

```python
# tests/integration/test_end_to_end.py
import pytest
from pathlib import Path
import tempfile

from antipattern_guard.cli import app
from typer.testing import CliRunner

class TestEndToEnd:

    def test_single_file_analysis(self, tmp_path):
        # テストファイル作成
        test_file = tmp_path / "test.py"
        test_file.write_text("def func(): return data.get('key', 0)")

        rule_file = tmp_path / "rule.md"
        rule_file.write_text("# Rule: No default values in get()")

        runner = CliRunner()
        result = runner.invoke(app, [
            "check", str(test_file),
            "--rules", str(rule_file),
            "--model", "haiku",
            "--json"
        ])

        assert result.exit_code == 0
        assert "violations" in result.stdout
```

#### 4.2 パフォーマンスベンチマーク

```python
# tests/performance/test_benchmarks.py
import time
from pathlib import Path

def test_performance_requirements():
    """パフォーマンス要件テスト"""

    # 単一ファイル15秒以内
    start = time.time()
    # analyze_file(small_file)
    elapsed = time.time() - start
    assert elapsed < 15.0, f"Single file analysis took {elapsed}s, expected <15s"

    # 100ファイル25分以内
    start = time.time()
    # analyze_directory(medium_project)
    elapsed = time.time() - start
    assert elapsed < 1500.0, f"100 files analysis took {elapsed}s, expected <1500s"
```

## コーディング規約

### Python スタイル

- **PEP 8** 準拠
- **Type hints** 必須
- **Docstrings** 全public関数に必須
- **Ruff** フォーマッター使用
- **Ruff** リンター使用

### ディレクトリ構造規約

```python
# Good: 明確な責任分離
src/antipattern_guard/
├── cli.py          # CLIのみ
├── core/           # ビジネスロジック
├── integration/    # 外部システム連携
├── data/           # データ処理
└── utils/          # 共通ユーティリティ

# Bad: 責任が曖昧
src/antipattern_guard/
├── main.py         # なんでも入っている
├── helpers/        # 責任不明
└── stuff/          # 目的不明
```

### エラーハンドリング規約

```python
# Good: 具体的な例外クラス
class ClaudeAnalysisError(Exception):
    """Claude分析関連エラー"""
    pass

class RuleProcessingError(Exception):
    """ルール処理関連エラー"""
    pass

# Bad: 汎用例外の多用
raise Exception("Something went wrong")
```

## パッケージング・デプロイメント

### pyproject.toml 設定

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "antipattern-guard"
version = "0.0.2"
description = "AI時代のアンチパターン検出システム"
authors = [{name = "antipattern-guard team"}]
dependencies = [
    "typer[all]>=0.12.0",
    "pydantic>=2.0.0",
    "pyyaml>=6.0.0",
    "rich>=13.0.0"
]
requires-python = ">=3.12"

[project.scripts]
antipattern = "antipattern_guard.cli:main"

[tool.ruff]
select = ["E", "F", "I", "N", "W", "UP"]
target-version = "py312"

[tool.mypy]
python_version = "3.12"
strict = true
```

### 品質チェック

Claude Code環境での品質チェックコマンド：

```bash
# テスト実行
uv run pytest

# 型チェック
uv run mypy src/

# リンター
uv run ruff check .

# フォーマッター
uv run ruff format .
```

## 品質保証チェックリスト

### 機能品質
- [ ] すべてのMust Have機能が実装済み
- [ ] JSON/人間可読形式出力が正常
- [ ] エラーハンドリングが適切
- [ ] 型安全性が保たれている

### パフォーマンス品質
- [ ] 単一ファイル分析15秒以内
- [ ] 並列処理が正常動作
- [ ] メモリ使用量1GB以内
- [ ] キャッシュ機能が動作

### コード品質
- [ ] テストカバレッジ90%以上
- [ ] 静的解析エラーなし
- [ ] ドキュメント完備
- [ ] PEP 8準拠

### 運用品質
- [ ] パッケージインストール可能
- [ ] CLI実行可能
- [ ] エラーメッセージが明確
- [ ] ヘルプが適切

## 実装優先度

### 最高優先度（MVP）
1. CLI基盤実装
2. Claude CLI統合
3. 基本的な分析機能
4. JSON出力

### 高優先度
1. 並列処理
2. エラーハンドリング
3. 基本的なキャッシュ
4. 人間可読出力

### 中優先度
1. ルール圧縮継承
2. 高度なキャッシュ
3. 設定管理
4. プロンプトカスタマイズ

### 低優先度（将来拡張）
1. プラグインシステム
2. Web API
3. GUI
4. 詳細統計

この実装ガイドに従って、段階的に高品質なantipattern-guardを構築します。各フェーズで適切なテストと品質チェックを行い、最終的にシンプルで高性能なツールを完成させます。

## 実装時の絶対原則

### 💯 最重要原則（絶対遵守）

1. **Claude SDK完全排除**
   - `import anthropic` は絶対禁止
   - 全てのClaude処理は`claude`コマンド経由で実行
   - `subprocess` / `asyncio.create_subprocess_exec` のみ使用

2. **フォールバック処理絶対禁止**
   - エラー時のデフォルト値設定を完全排除
   - 推測値・補完値・代替値の生成禁止
   - 失敗時は即座にエラーとして処理

3. **ハードコード絶対禁止**
   - マジックナンバー・固定文字列の排除
   - 全ての設定値を外部化（環境変数・設定ファイル・CLI引数）
   - 設定階層の厳守：CLI > 環境変数 > プロジェクト設定 > ユーザー設定 > デフォルト

### 🎯 設計品質原則

4. **Fail Fast原則**
   - 必須データなしは即座に失敗
   - 問題の早期発見と修正を優先

5. **データ真正性保証**
   - 「それらしい」データの生成を完全禁止
   - 確実に真実の情報のみを提供

6. **透明性最優先**
   - 失敗・部分結果の明確な報告
   - 処理状況のユーザーへの透明な通知

## 実装時の禁止パターン

### ❌ Claude SDK使用（絶対禁止）

```python
# ❌ 絶対禁止
import anthropic
from anthropic import Claude

client = anthropic.Anthropic(api_key="...")
response = client.messages.create(...)
```

### ❌ フォールバック・デフォルト値（絶対禁止）

```python
# ❌ 絶対禁止パターン
if not matched_text:
    matched_text = "Unknown code"  # デフォルト値代入

if parsing_failed:
    return []  # 空リスト返却

try:
    severity = Severity(data['severity'])
except ValueError:
    severity = Severity.MEDIUM  # フォールバック

if not config.model:
    model = "haiku"  # 隠れたデフォルト
```

### ❌ ハードコード（絶対禁止）

```python
# ❌ 絶対禁止パターン
timeout = 60.0  # マジックナンバー
cache_dir = ".antipattern/cache"  # パス固定
prompt += "JSON形式で出力してください"  # 固定文字列
max_workers = 4  # 固定値
```

### ❌ エラー隠蔽（絶対禁止）

```python
# ❌ 絶対禁止パターン
try:
    result = risky_operation()
except Exception:
    pass  # 黙って無視

except ValidationError:
    return {}  # 空の結果で隠蔽

except LLMResponseError:
    logger.debug("Minor error occurred")  # 軽微として処理
    return default_value  # デフォルト値で続行
```

## 必須実装パターン

### ✅ Claude CLI呼び出し（必須）

```python
# ✅ 必須実装パターン
async def execute_claude_cli(self, prompt: str, timeout: float) -> str:
    cmd = ["claude", "-p", prompt, "--output-format", "json"]

    if self.model:  # 明示的指定時のみ追加
        cmd.extend(["--model", self.model])

    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    stdout, stderr = await asyncio.wait_for(
        process.communicate(),
        timeout=timeout
    )

    if process.returncode != 0:
        raise ClaudeAnalysisError(f"Claude CLI failed: {stderr.decode()}")

    return stdout.decode()
```

### ✅ Pydantic厳格バリデーション（必須）

```python
# ✅ 必須実装パターン
try:
    v_data['rule_id'] = rule_id  # 既知情報を注入
    violation = Violation.parse_obj(v_data)  # Pydantic自動バリデーション
    violations.append(violation)

except ValidationError as e:
    # 詳細なエラー情報を保持して即座に失敗
    self._save_failed_response(response, rule_id, str(e))
    raise LLMResponseError(
        f"Validation failed for rule '{rule_id}': {e.errors()}",
        rule_id, response
    )
```

### ✅ 設定外部化（必須）

```python
# ✅ 必須実装パターン
class Config(BaseSettings):
    model: Optional[str] = Field(None, regex="^(haiku|sonnet|opus)$")
    timeout: float = Field(default=60.0, ge=1.0, le=3600.0)
    cache_directory: str = Field(default=".antipattern/cache")

    class Config:
        env_prefix = "ANTIPATTERN_"  # 環境変数自動読み込み
        env_nested_delimiter = "__"

# 使用例
config = Config()  # 環境変数を自動読み込み
timeout = config.timeout  # 設定から取得
```

### ✅ 透明なエラー処理（必須）

```python
# ✅ 必須実装パターン
try:
    result = claude.analyze_file(file_path, rules)
    completed_files.append(result)

except LLMResponseError as e:
    failed_files.append((file_path, str(e)))
    logger.warning(f"Analysis failed for {file_path}: {e}")

    # 失敗を隠蔽せず、透明に記録
    if len(completed_files) == 0:
        raise  # 1つも成功していない場合は失敗

    # 部分結果として明確に報告
    return create_partial_result(completed_files, failed_files)
```

## 実装前チェックリスト

### 🔍 コード実装前の必須確認

#### Claude SDK排除チェック
- [ ] `import anthropic` がコード内に存在しないか
- [ ] 全Claude処理が`claude`コマンド経由か
- [ ] `subprocess` / `asyncio.create_subprocess_exec` 使用か

#### フォールバック処理排除チェック
- [ ] `get()` にデフォルト値指定がないか
- [ ] `try-except` でデフォルト値返却がないか
- [ ] 条件分岐で「安全な値」設定がないか
- [ ] エラー時の空リスト・空辞書返却がないか

#### ハードコード排除チェック
- [ ] 数値・文字列リテラルがないか（定数・設定以外）
- [ ] ファイルパス・ディレクトリ名の直接記述がないか
- [ ] プロンプト文字列の直接埋め込みがないか
- [ ] タイムアウト・リミット値の固定記述がないか

#### Pydantic設計チェック
- [ ] 全データクラスが`BaseModel`継承か
- [ ] `Field`制約が適切に設定されているか
- [ ] `ValidationError`が透明に処理されているか
- [ ] カスタム`validator`が必要最小限か

#### エラー処理チェック
- [ ] 例外が適切に上位に伝播されるか
- [ ] エラー情報がログに記録されるか
- [ ] ユーザーに明確なエラーメッセージが表示されるか
- [ ] デバッグ情報が適切に保存されるか

### 🧪 テスト実装前の確認

#### 単体テスト要件
- [ ] 各例外パターンのテストが存在するか
- [ ] Pydanticバリデーション失敗のテストがあるか
- [ ] Claude CLI呼び出し失敗のテストがあるか
- [ ] 設定読み込み失敗のテストがあるか

#### 統合テスト要件
- [ ] 実際のClaude CLI連携テストがあるか
- [ ] ファイル分析の全フローテストがあるか
- [ ] エラー時の部分結果保存テストがあるか
- [ ] 設定階層の優先度テストがあるか

この実装ガイドラインにより、データの真正性・透明性・保守性を完全に保証した高品質な実装が実現できます。