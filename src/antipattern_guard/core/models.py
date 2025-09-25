"""Pydanticデータモデル定義（型安全・バリデーション付き）"""

from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from pydantic import BaseModel, Field, field_validator, ValidationInfo

from .. import __version__


class PromptsConfig(BaseModel):
    """プロンプト設定"""

    # NOT A FALLBACK: 標準設定ファイルパス
    system: str = Field(
        default="prompts/system.md", description="システムプロンプトファイル"
    )
    detection: str = Field(
        default="prompts/detection.md", description="アンチパターン検出指示"
    )
    compression: str = Field(
        default="prompts/compression.md", description="ルール圧縮指示"
    )


class RulesConfig(BaseModel):
    """ルール設定"""

    sources: List[str] = Field(
        default_factory=lambda: [
            ".antipattern/rules/*.md",
            ".antipattern/rules/*.yaml",
            ".claude/antipatterns",
        ],
        description="ルールファイルソース",
    )
    auto_discover: bool = Field(default=True, description="自動発見")


class OutputConfig(BaseModel):
    """出力設定"""

    format: str = Field(default="json", pattern="^(json|yaml)$", description="出力形式")
    auto_save: bool = Field(default=True, description="自動保存")
    rich_display: bool = Field(default=True, description="Rich形式表示")
    # NOT A FALLBACK: 標準的なディレクトリ構成の定義
    default_dir: str = Field(
        default=".antipattern/results", description="デフォルト出力先"
    )


class CacheConfig(BaseModel):
    """キャッシュ設定"""

    enabled: bool = Field(default=True, description="キャッシュ有効化")
    ttl: int = Field(default=3600, gt=0, description="TTL（秒）")
    # NOT A FALLBACK: 標準的なディレクトリ構成の定義
    directory: str = Field(
        default=".antipattern/cache", description="キャッシュディレクトリ"
    )


class ModelsConfig(BaseModel):
    """モデル別設定"""

    haiku: Dict[str, int] = Field(
        default_factory=lambda: {"timeout": 30, "max_tokens": 1000}
    )
    sonnet: Dict[str, int] = Field(
        default_factory=lambda: {"timeout": 60, "max_tokens": 2000}
    )
    opus: Dict[str, int] = Field(
        default_factory=lambda: {"timeout": 120, "max_tokens": 4000}
    )


class ProjectConfig(BaseModel):
    """プロジェクト設定（.antipattern/config.yaml）"""

    version: str = Field(default_factory=lambda: __version__, description="バージョン")
    model: Optional[str] = Field(
        None,
        pattern="^(haiku|sonnet|opus)$",
        description="Claudeモデル（省略時はCLIデフォルト）",
    )
    prompts: Optional[PromptsConfig] = Field(None, description="プロンプト設定")
    rules: RulesConfig = Field(default_factory=RulesConfig, description="ルール設定")
    output: OutputConfig = Field(default_factory=OutputConfig, description="出力設定")
    cache: CacheConfig = Field(
        default_factory=CacheConfig, description="キャッシュ設定"
    )
    models: Optional[ModelsConfig] = Field(None, description="モデル別設定")

    def to_yaml_dict(self, with_prompts: bool = False) -> Dict[str, Any]:
        """YAML出力用辞書変換"""
        config: Dict[str, Any] = {
            "version": self.version,
        }

        # model設定は省略（Claude CLIデフォルト使用を推奨）
        if self.model:
            config["model"] = self.model

        # プロンプト設定（--with-prompts時のみ）
        if with_prompts and self.prompts:
            config["prompts"] = self.prompts.model_dump()

        # 基本設定
        config.update(
            {
                "rules": self.rules.model_dump(),
                "output": self.output.model_dump(),
                "cache": self.cache.model_dump(),
            }
        )

        # モデル別設定（オプション）
        if self.models:
            config["models"] = self.models.model_dump()

        return config


class InitOptions(BaseModel):
    """initコマンドオプション"""

    interactive: bool = Field(default=False, description="対話式設定モード")
    with_samples: bool = Field(default=False, description="サンプルルールを含める")
    with_prompts: bool = Field(
        default=False, description="デフォルトプロンプトファイルを生成"
    )
    force: bool = Field(default=False, description="既存設定を上書き")
    migrate_from: Optional[Path] = Field(
        None, description="既存設定からマイグレーション"
    )
    model: Optional[str] = Field(
        None, pattern="^(haiku|sonnet|opus)$", description="デフォルトモデル設定"
    )
    no_gitignore: bool = Field(default=False, description=".gitignore更新をスキップ")


# Analysis関連のデータモデル
class Severity(str, Enum):
    """違反の重要度"""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Violation(BaseModel):
    """アンチパターン違反情報"""

    rule_id: str = Field(description="ルールID")
    severity: Severity = Field(description="重要度")
    line: int = Field(ge=0, description="行番号（0は不明）")
    # NOT A FALLBACK: 列情報がない場合の仕様化された値（0=不明）
    column: int = Field(ge=0, default=0, description="列番号（0は不明）")
    message: str = Field(description="違反内容の説明")
    code_snippet: str = Field(
        min_length=1, alias="matched_text", description="問題となるコード"
    )
    # NOT A FALLBACK: 改善提案は本質的にオプショナル
    suggestion: str = Field(default="", description="改善提案")
    # NOT A FALLBACK: 信頼度未指定時は最高信頼度とする設計判断
    confidence: float = Field(ge=0.0, le=1.0, default=1.0, description="信頼度")

    @field_validator("code_snippet")
    @classmethod
    def validate_code_snippet(cls, v: str) -> str:
        """必須フィールドの厳格バリデーション"""
        if not v or not v.strip():
            raise ValueError("matched_text is required and must be non-empty")
        return v.strip()

    @field_validator("message")
    @classmethod
    def validate_message(cls, v: str) -> str:
        """メッセージの正規化"""
        return v.strip() if v else ""

    class Config:
        # フィールドエイリアス対応（LLMの応答揺れに対応）
        populate_by_name = True  # Pydantic v2でもサポートされている


class AnalysisFailureReport(BaseModel):
    """分析失敗レポート"""

    total_rules: int = Field(ge=0, description="総ルール数")
    successful_rules: int = Field(ge=0, description="成功ルール数")
    failed_rules: List[Tuple[str, str]] = Field(
        default_factory=list, description="失敗ルール詳細"
    )

    @field_validator("successful_rules")
    @classmethod
    def validate_successful_rules(cls, v: int, info: ValidationInfo) -> int:
        """成功ルール数が総数を超えないことを確認"""
        # NOT A FALLBACK: バリデーション時の比較用初期値
        total = info.data.get("total_rules", 0)
        if v > total:
            raise ValueError(
                f"successful_rules ({v}) cannot exceed total_rules ({total})"
            )
        return v

    @property
    def success_rate(self) -> float:
        """成功率を計算"""
        return self.successful_rules / self.total_rules if self.total_rules > 0 else 0.0

    @property
    def has_any_results(self) -> bool:
        """任意の結果があるか"""
        return self.successful_rules > 0

    def to_user_message(self) -> str:
        """ユーザー向けメッセージ"""
        if self.success_rate == 1.0:
            return f"✅ All {self.total_rules} rules analyzed successfully"
        elif self.success_rate == 0.0:
            return f"❌ All {self.total_rules} rules failed analysis"
        else:
            return f"⚠️  {self.successful_rules}/{self.total_rules} rules succeeded ({self.success_rate:.1%})"


# Claude CLI応答モデル
class ServerToolUse(BaseModel):
    """Claude CLI server tool use情報"""

    web_search_requests: int = Field(default=0)


class CacheCreation(BaseModel):
    """Claude CLIキャッシュ作成情報"""

    ephemeral_1h_input_tokens: int = Field(default=0)
    ephemeral_5m_input_tokens: int = Field(default=0)


class Usage(BaseModel):
    """Claude CLI使用量統計"""

    input_tokens: int = Field(default=0)
    cache_creation_input_tokens: int = Field(default=0)
    cache_read_input_tokens: int = Field(default=0)
    output_tokens: int = Field(default=0)
    server_tool_use: ServerToolUse = Field(default_factory=ServerToolUse)
    service_tier: str = Field(default="")
    cache_creation: CacheCreation = Field(default_factory=CacheCreation)


class ModelUsage(BaseModel):
    """モデル別使用量統計"""

    inputTokens: int = Field(default=0)
    outputTokens: int = Field(default=0)
    cacheReadInputTokens: int = Field(default=0)
    cacheCreationInputTokens: int = Field(default=0)
    webSearchRequests: int = Field(default=0)
    costUSD: float = Field(default=0.0)
    contextWindow: int = Field(default=0)


class ClaudeResponse(BaseModel):
    """Claude CLI応答のデータモデル（柔軟性のためオプショナル）"""

    type: str = Field(default="")
    subtype: str = Field(default="")
    is_error: bool = Field(default=False)
    duration_ms: int = Field(default=0)
    duration_api_ms: int = Field(default=0)
    num_turns: int = Field(default=1)
    result: str = Field(default="")
    session_id: str = Field(default="")
    total_cost_usd: float = Field(default=0.0)
    usage: Usage = Field(default_factory=Usage)
    modelUsage: Dict[str, ModelUsage] = Field(default_factory=dict)
    permission_denials: List[str] = Field(default_factory=list)
    uuid: str = Field(default="")


class ClaudeExecutionMetrics(BaseModel):
    """Claude CLI実行メトリクス"""

    # NOT A FALLBACK: 統計値の初期状態（測定前=0）
    duration_ms: int = Field(ge=0, default=0, description="総実行時間（ミリ秒）")
    duration_api_ms: int = Field(ge=0, default=0, description="API通信時間（ミリ秒）")
    num_turns: int = Field(ge=1, default=1, description="対話ターン数")
    total_cost_usd: float = Field(ge=0.0, default=0.0, description="総コスト（USD）")
    session_id: str = Field(default="", description="セッションID")

    # 使用量統計
    # NOT A FALLBACK: 統計値の初期状態（測定前=0）
    input_tokens: int = Field(ge=0, default=0, description="入力トークン数")
    output_tokens: int = Field(ge=0, default=0, description="出力トークン数")
    cache_creation_tokens: int = Field(
        ge=0, default=0, description="キャッシュ作成トークン数"
    )
    cache_read_tokens: int = Field(
        ge=0, default=0, description="キャッシュ読み取りトークン数"
    )

    # モデル別詳細使用量
    model_usage: Dict[str, ModelUsage] = Field(
        default_factory=dict, description="モデル別使用統計"
    )

    # エラー・権限情報
    is_error: bool = Field(default=False, description="エラー発生の有無")
    permission_denials: List[str] = Field(
        default_factory=list, description="権限拒否一覧"
    )
    uuid: str = Field(default="", description="実行UUID")

    @classmethod
    def from_claude_response(cls, response: ClaudeResponse) -> "ClaudeExecutionMetrics":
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
            uuid=response.uuid,
        )


class FileAnalysisResult(BaseModel):
    """単一ファイルの分析結果"""

    file_path: Path
    violations: List[Violation]
    analysis_time: float = Field(ge=0.0, description="分析実行時間（秒）")
    model_used: str = Field(description="使用したモデル名")
    cache_hit: bool = Field(default=False, description="キャッシュヒットの有無")
    file_size: int = Field(ge=0, description="ファイルサイズ（バイト）")
    line_count: int = Field(ge=0, description="行数")
    failure_report: Optional[AnalysisFailureReport] = None
    claude_metrics: Optional[ClaudeExecutionMetrics] = Field(
        None, description="Claude実行詳細"
    )

    class Config:
        # Path型のJSON対応
        json_encoders = {Path: str}


class AnalysisResult(BaseModel):
    """分析結果の統合情報"""

    files: List[FileAnalysisResult]
    total_time: float = Field(ge=0.0, description="総実行時間（秒）")
    total_violations: int = Field(ge=0, description="総違反数")
    timestamp: datetime = Field(
        default_factory=datetime.now, description="分析実行時刻"
    )
    version: str = Field(default_factory=lambda: __version__, description="バージョン")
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
        # NOT A FALLBACK: 明示的な状態値の補完
        status = self.interruption_info.get("status", "interrupted")
        return str(status)

    @property
    def total_cost_usd(self) -> float:
        """総コストを計算"""
        return sum(
            f.claude_metrics.total_cost_usd for f in self.files if f.claude_metrics
        )

    @property
    def total_input_tokens(self) -> int:
        """総入力トークン数を計算"""
        return sum(
            f.claude_metrics.input_tokens for f in self.files if f.claude_metrics
        )

    @property
    def total_output_tokens(self) -> int:
        """総出力トークン数を計算"""
        return sum(
            f.claude_metrics.output_tokens for f in self.files if f.claude_metrics
        )

    def to_json(self, **kwargs: Any) -> str:
        """JSON形式に変換"""
        return self.model_dump_json(indent=2, **kwargs)

    def _generate_summary(self) -> Dict[str, Any]:
        """サマリー統計生成"""
        by_severity = {"critical": 0, "high": 0, "medium": 0, "low": 0}

        for file_result in self.files:
            for violation in file_result.violations:
                by_severity[violation.severity.value] += 1

        return {
            "total_violations": self.total_violations,
            "files_with_violations": len([f for f in self.files if f.violations]),
            "by_severity": by_severity,
        }

    class Config:
        # 自動JSON出力対応
        json_encoders = {datetime: lambda v: v.isoformat(), Path: str}


class CacheEntry(BaseModel):
    """キャッシュエントリ"""

    key: str = Field(description="キャッシュキー")
    file_hash: str = Field(description="ファイル内容ハッシュ")
    rules_hash: str = Field(description="ルール内容ハッシュ")
    model: str = Field(description="使用モデル")
    result: Dict[str, Any] = Field(description="分析結果（JSON形式）")
    created_at: datetime = Field(default_factory=datetime.now, description="作成日時")
    accessed_at: datetime = Field(
        default_factory=datetime.now, description="最終アクセス日時"
    )
    version: str = Field(default_factory=lambda: __version__, description="バージョン")
    file_size: int = Field(ge=0, description="ファイルサイズ（バイト）")
    rules_size: int = Field(ge=0, description="ルールサイズ（バイト）")

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat(), Path: str}


class CacheStatistics(BaseModel):
    """キャッシュ統計情報"""

    total_entries: int = Field(ge=0, description="総エントリ数")
    total_size_bytes: int = Field(ge=0, description="総ディスク使用量（バイト）")
    hit_count: int = Field(ge=0, default=0, description="ヒット数")
    miss_count: int = Field(ge=0, default=0, description="ミス数")
    expired_count: int = Field(ge=0, default=0, description="期限切れ数")
    oldest_entry: Optional[datetime] = Field(None, description="最古エントリ日時")
    newest_entry: Optional[datetime] = Field(None, description="最新エントリ日時")
    last_cleanup: Optional[datetime] = Field(None, description="最終クリーンアップ日時")

    @property
    def hit_rate(self) -> float:
        """ヒット率を計算"""
        total = self.hit_count + self.miss_count
        return self.hit_count / total if total > 0 else 0.0

    @property
    def disk_usage_mb(self) -> float:
        """ディスク使用量（MB）"""
        return self.total_size_bytes / (1024 * 1024)

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat() if v else None}
