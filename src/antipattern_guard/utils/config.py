"""設定ファイル生成（YAML形式・コメント付き）"""

import logging
from typing import Optional, List

import yaml

from ..core.exceptions import ConfigurationError, FileWriteError
from ..core.models import ProjectConfig, ConfigGeneratorSettings

logger = logging.getLogger(__name__)


class ConfigGenerator:
    """設定ファイル生成"""

    def __init__(self, settings: ConfigGeneratorSettings):
        """初期化

        Args:
            settings: 強い型付け設定オブジェクト

        Raises:
            ConfigurationError: ディレクトリ検証失敗
        """
        self.settings = settings
        self.base_dir = settings.base_dir
        self.config_path = settings.base_dir / settings.config_file

        # ディレクトリ存在確認
        if not self.base_dir.exists():
            raise ConfigurationError(f"基底ディレクトリが存在しません: {self.base_dir}")

    def generate_config(
        self,
        model: str = "",
        with_prompts: bool = False,
        max_workers: int = 4,
        valid_models: Optional[List[str]] = None,
    ) -> ProjectConfig:
        """完全な設定オブジェクトを生成（統合設計）

        Args:
            model: デフォルトモデル設定
            with_prompts: プロンプト設定を含める
            max_workers: 最大並列ワーカー数
            valid_models: 有効なモデルリスト

        Returns:
            ProjectConfig: 生成された設定オブジェクト
        """
        # デフォルト値設定
        if valid_models is None:
            valid_models = ["haiku", "sonnet", "opus"]

        # プロンプト設定の準備
        prompts_config = None
        if with_prompts:
            from ..core.models import PromptsConfig

            prompts_config = PromptsConfig()

        # 必須設定の構築
        from ..core.models import ExecutionConfig, ModelsConfig

        # 実行設定（必須フィールド）
        execution_config = ExecutionConfig(max_workers=max_workers, timeout=60)

        # モデル設定（必須フィールド）
        models_config = ModelsConfig(
            valid=valid_models, default=model if model else None
        )

        # ProjectConfig作成（新統合設計）
        config = ProjectConfig(
            execution=execution_config,
            models=models_config,
            model=model if model else None,  # レガシー互換性
            prompts=prompts_config,
            legacy_models=None,  # 旧設定は含めない
        )

        return config

    def save_config(self, config: ProjectConfig, force: bool = False) -> None:
        """設定ファイルを保存

        Args:
            config: 設定オブジェクト
            force: 既存ファイルを上書き

        Raises:
            FileWriteError: ファイル保存失敗
        """
        # 既存チェック
        if self.config_path.exists() and not force:
            raise FileWriteError(
                "config.yaml already exists. Use --force to overwrite."
            )

        try:
            # YAML生成（コメント付き）
            yaml_content = self._generate_yaml_with_comments(config)
            self.config_path.write_text(yaml_content, encoding="utf-8")
            logger.info(f"設定ファイル生成: {self.config_path}")

        except OSError as e:
            raise FileWriteError(f"設定ファイル保存失敗: {e}") from e

    def _generate_yaml_with_comments(self, config: ProjectConfig) -> str:
        """コメント付きYAMLを生成（新統合設計）

        Args:
            config: 設定オブジェクト

        Returns:
            YAML文字列
        """
        lines = [f'version: "{config.version}"', ""]

        # 実行設定（必須）
        lines.extend(
            [
                "# 実行設定（必須）",
                "execution:",
                f"  max_workers: {config.execution.max_workers}  # 最大並列ワーカー数",
                f"  timeout: {config.execution.timeout}          # タイムアウト（秒）",
                "",
            ]
        )

        # モデル設定（必須）
        lines.extend(
            [
                "# モデル設定（必須）",
                "models:",
                f"  valid: {config.models.valid}  # 有効なモデルリスト",
            ]
        )
        if config.models.default:
            lines.append(
                f"  default: {config.models.default}        # デフォルトモデル"
            )
        else:
            lines.append("  default: null                    # CLIデフォルトを使用")
        lines.append("")

        # プロンプト設定
        if config.prompts:
            lines.extend(
                [
                    "# プロンプト設定（--with-prompts時に追加）",
                    "prompts:",
                    f"  system: {config.prompts.system}       # システムプロンプト",
                    f"  detection: {config.prompts.detection}  # 検出指示",
                    f"  compression: {config.prompts.compression}  # 圧縮指示",
                    "",
                ]
            )

        # ルール設定
        lines.extend(
            [
                "# ルール設定",
                "rules:",
                "  sources:",
            ]
        )
        for source in config.rules.sources:
            lines.append(f'    - "{source}"')
        lines.extend(
            [f"  auto_discover: {str(config.rules.auto_discover).lower()}", ""]
        )

        # 出力設定
        lines.extend(
            [
                "# 出力設定",
                "output:",
                f'  format: "{config.output.format}"',
                f"  auto_save: {str(config.output.auto_save).lower()}",
                f"  rich_display: {str(config.output.rich_display).lower()}",
                f'  default_dir: "{config.output.default_dir}"',
                "",
            ]
        )

        # キャッシュ設定
        lines.extend(
            [
                "# キャッシュ設定",
                "cache:",
                f"  enabled: {str(config.cache.enabled).lower()}",
                f"  ttl: {config.cache.ttl}  # 秒",
                f'  directory: "{config.cache.directory}"',
                "",
            ]
        )

        # レガシーモデル別設定（後方互換性、オプション）
        if config.legacy_models:
            lines.extend(
                [
                    "# 旧モデル別設定（後方互換性）",
                    "legacy_models:",
                    "  haiku:",
                    f"    timeout: {config.legacy_models.haiku['timeout']}",
                    f"    max_tokens: {config.legacy_models.haiku['max_tokens']}",
                    "  sonnet:",
                    f"    timeout: {config.legacy_models.sonnet['timeout']}",
                    f"    max_tokens: {config.legacy_models.sonnet['max_tokens']}",
                    "  opus:",
                    f"    timeout: {config.legacy_models.opus['timeout']}",
                    f"    max_tokens: {config.legacy_models.opus['max_tokens']}",
                    "",
                ]
            )

        return "\n".join(lines)

    def load_config(self) -> ProjectConfig:
        """設定ファイルを読み込み

        Returns:
            設定オブジェクト

        Raises:
            ConfigurationError: 設定ファイル不在または解析失敗
        """
        if not self.config_path.exists():
            raise ConfigurationError(f"設定ファイルが存在しません: {self.config_path}")

        try:
            yaml_content = self.config_path.read_text(encoding="utf-8")
            data = yaml.safe_load(yaml_content)

            if not data:
                raise ConfigurationError(
                    "空の設定ファイルです。新しいスキーマでは必須フィールドが必要です。"
                )

            # 必須フィールドの検証
            if "execution" not in data:
                raise ConfigurationError(
                    "execution設定が必須です。config.yamlを確認してください。"
                )
            if "models" not in data:
                raise ConfigurationError(
                    "models設定が必須です。config.yamlを確認してください。"
                )

            # オプションフィールドのデフォルト設定
            if "model" not in data:
                data["model"] = None
            if "prompts" not in data:
                data["prompts"] = None
            if "legacy_models" not in data:
                data["legacy_models"] = None

            # 新しいスキーマでのProjectConfig作成
            return ProjectConfig(**data)

        except (yaml.YAMLError, ValueError, OSError, IOError) as e:
            raise ConfigurationError(f"設定ファイル解析失敗: {e}") from e
