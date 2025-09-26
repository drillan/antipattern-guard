"""Pydanticデータモデル定義（型安全・バリデーション付き）"""

from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    ConfigDict,
    field_serializer,
    ValidationInfo,
)

from .. import __version__


# ========== 新設計: 強い型付け設定クラス ==========
@dataclass(frozen=True)  # 不変性保証
class ConfigGeneratorSettings:
    """ConfigGenerator用の強い型付け設定"""

    base_dir: Path
    rules_dir: Path = Path(".antipattern/rules")
    cache_dir: Path = Path(".antipattern/cache")
    config_file: str = "config.yaml"
    # Optionalなし、全てデフォルト値付き必須


@dataclass(frozen=True)
class DirectoryManagerSettings:
    """DirectoryManager用の強い型付け設定"""

    project_root: Path
    base_dir_name: str = ".antipattern"
    create_gitignore: bool = True
    create_samples: bool = False
    # 全て明示的、曖昧さゼロ


@dataclass(frozen=True)
class OutputManagerSettings:
    """OutputManager用の強い型付け設定"""

    output_dir: Path
    output_format: str = "json"  # "json" | "yaml" | "rich"
    verbose: bool = False
    color_enabled: bool = True
    auto_save: bool = True


@dataclass(frozen=True)
class PromptManagerSettings:
    """PromptManager用の強い型付け設定"""

    prompts_dir: Path
    system_prompt: str = "system.md"
    detection_prompt: str = "detection.md"
    compression_prompt: str = "compression.md"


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


class ExecutionConfig(BaseModel):
    """実行設定（必須フィールド、フォールバック禁止）"""

    max_workers: Optional[int] = Field(
        default=None,
        ge=1,
        le=16,
        description="最大並列ワーカー数（nullの場合は未設定を明示）",
    )
    timeout: int = Field(default=60, gt=0, description="タイムアウト（秒）")

    @field_validator("max_workers")
    @classmethod
    def validate_max_workers(cls, v: Optional[int]) -> Optional[int]:
        """必須フィールドの検証（config.yamlでの実際使用時）"""
        # 初期化時は None を許可、使用時にチェック
        return v

    def validate_for_execution(self) -> None:
        """実行時の必須検証"""
        if self.max_workers is None:
            raise ValueError(
                "max_workersは必須設定です。config.yamlで値を設定してください。"
                "例: execution:\n      max_workers: 4"
            )


class ModelsConfig(BaseModel):
    """モデル設定（必須フィールド、フォールバック禁止）"""

    valid: List[str] = Field(
        ...,  # 必須フィールド
        min_length=1,
        description="有効なモデルリスト",
    )
    default: Optional[str] = Field(
        None, description="デフォルトモデル（nullの場合はCLIデフォルトを使用）"
    )

    @field_validator("valid")
    @classmethod
    def validate_valid_models(cls, v: List[str]) -> List[str]:
        """有効なモデルリストの検証"""
        if not v:
            raise ValueError(
                "validは必須設定です。config.yamlで有効なモデルリストを設定してください。"
                '例: models:\n      valid: ["haiku", "sonnet", "opus"]'
            )
        return v

    @field_validator("default")
    @classmethod
    def validate_default_model(
        cls, v: Optional[str], info: ValidationInfo
    ) -> Optional[str]:
        """デフォルトモデルが有効リストに含まれるかチェック"""
        if v is not None:
            valid_models = info.data.get("valid", [])
            if v not in valid_models:
                raise ValueError(
                    f"デフォルトモデル '{v}' が有効リストに含まれていません: {valid_models}"
                )
        return v


class LegacyModelsConfig(BaseModel):
    """旧モデル別設定（後方互換性のため保持）"""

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

    # 新統合設計：必須設定フィールド
    execution: ExecutionConfig = Field(
        default_factory=lambda: ExecutionConfig(), description="実行設定（必須）"
    )
    models: ModelsConfig = Field(
        ...,  # 必須フィールド
        description="モデル設定（必須）",
    )

    # 従来フィールド（後方互換性と任意設定）
    model: Optional[str] = Field(
        None,
        description="レガシー：個別モデル指定（非推奨、models.defaultを使用推奨）",
    )
    prompts: Optional[PromptsConfig] = Field(None, description="プロンプト設定")
    rules: RulesConfig = Field(default_factory=RulesConfig, description="ルール設定")
    output: OutputConfig = Field(default_factory=OutputConfig, description="出力設定")
    cache: CacheConfig = Field(
        default_factory=CacheConfig, description="キャッシュ設定"
    )
    legacy_models: Optional[LegacyModelsConfig] = Field(
        None, description="旧モデル別設定（後方互換性）"
    )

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

    model_config = ConfigDict(populate_by_name=True)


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

    model_config = ConfigDict()

    @field_serializer("file_path")
    def serialize_path(self, value: Path) -> str:
        return str(value)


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

    model_config = ConfigDict()

    @field_serializer("timestamp")
    def serialize_datetime(self, value: datetime) -> str:
        return value.isoformat()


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

    model_config = ConfigDict()

    @field_serializer("created_at", "accessed_at", mode="wrap")
    def serialize_datetime(
        self, value: datetime, handler: Any, info: Any
    ) -> Optional[str]:
        return value.isoformat() if value else None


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

    model_config = ConfigDict()

    @field_serializer("oldest_entry", "newest_entry", "last_cleanup", mode="wrap")
    def serialize_datetime(self, value: datetime, handler: object, info: object) -> str:
        return value.isoformat() if value else ""
