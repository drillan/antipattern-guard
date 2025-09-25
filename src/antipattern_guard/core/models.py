"""Pydanticデータモデル定義（型安全・バリデーション付き）"""

from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class PromptsConfig(BaseModel):
    """プロンプト設定"""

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
        ],
        description="ルールファイルソース",
    )
    auto_discover: bool = Field(default=True, description="自動発見")


class OutputConfig(BaseModel):
    """出力設定"""

    format: str = Field(default="json", pattern="^(json|yaml)$", description="出力形式")
    auto_save: bool = Field(default=True, description="自動保存")
    rich_display: bool = Field(default=True, description="Rich形式表示")
    default_dir: str = Field(
        default=".antipattern/results", description="デフォルト出力先"
    )


class CacheConfig(BaseModel):
    """キャッシュ設定"""

    enabled: bool = Field(default=True, description="キャッシュ有効化")
    ttl: int = Field(default=3600, gt=0, description="TTL（秒）")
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

    version: str = Field(default="0.0.1", description="バージョン")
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
