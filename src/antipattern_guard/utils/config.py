"""設定ファイル生成（YAML形式・コメント付き）"""

import logging
from pathlib import Path
from typing import Any, Optional

import yaml

from ..core.exceptions import ConfigurationError, FileWriteError
from ..core.models import ProjectConfig

logger = logging.getLogger(__name__)


class ConfigGenerator:
    """設定ファイル生成"""

    def __init__(self, config: Optional[dict[str, Any]] = None):
        """初期化

        Args:
            config: 設定辞書

        Raises:
            ConfigurationError: ディレクトリ検証失敗
        """
        self.config = config or {}
        self.base_dir = Path(self.config.get("base_dir", ".antipattern"))
        self.config_path = self.base_dir / "config.yaml"

        # ディレクトリ存在確認
        if not self.base_dir.exists():
            raise ConfigurationError(f"基底ディレクトリが存在しません: {self.base_dir}")

    def generate_config(
        self, model: Optional[str] = None, with_prompts: bool = False
    ) -> ProjectConfig:
        """設定オブジェクトを生成

        Args:
            model: デフォルトモデル設定（None推奨）
            with_prompts: プロンプト設定を含める

        Returns:
            ProjectConfig: 生成された設定オブジェクト
        """
        # プロンプト設定の準備
        prompts_config = None
        if with_prompts:
            from ..core.models import PromptsConfig

            prompts_config = PromptsConfig()

        config = ProjectConfig(model=model, prompts=prompts_config, models=None)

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
        """コメント付きYAMLを生成

        Args:
            config: 設定オブジェクト

        Returns:
            YAML文字列
        """
        lines = [f'version: "{config.version}"', ""]

        # model設定（省略推奨）
        if config.model:
            lines.extend(
                [
                    "# 明示的にモデルを指定（通常は省略推奨）",
                    f"model: {config.model}",
                    "",
                ]
            )
        else:
            lines.extend(
                [
                    "# model設定なし = Claude CLIのデフォルト値を使用（推奨）",
                    "# model: sonnet  # 明示的に指定したい場合のみ記載（haiku/sonnet/opus）",
                    "",
                ]
            )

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

        # モデル別設定（オプション）
        if config.models:
            lines.extend(
                [
                    "# モデル別設定（オプション）",
                    "models:",
                    "  haiku:",
                    f"    timeout: {config.models.haiku['timeout']}",
                    f"    max_tokens: {config.models.haiku['max_tokens']}",
                    "  sonnet:",
                    f"    timeout: {config.models.sonnet['timeout']}",
                    f"    max_tokens: {config.models.sonnet['max_tokens']}",
                    "  opus:",
                    f"    timeout: {config.models.opus['timeout']}",
                    f"    max_tokens: {config.models.opus['max_tokens']}",
                ]
            )

        return "\n".join(lines)

    def load_config(self) -> Optional[ProjectConfig]:
        """設定ファイルを読み込み

        Returns:
            設定オブジェクト（ファイルが存在しない場合None）

        Raises:
            ConfigurationError: 設定ファイル解析失敗
        """
        if not self.config_path.exists():
            return None

        try:
            yaml_content = self.config_path.read_text(encoding="utf-8")
            data = yaml.safe_load(yaml_content)

            if not data:
                return ProjectConfig(model=None, prompts=None, models=None)

            # None値を持つ非必須フィールドの処理
            if "model" not in data:
                data["model"] = None
            if "prompts" not in data:
                data["prompts"] = None
            if "models" not in data:
                data["models"] = None

            return ProjectConfig(**data)

        except (yaml.YAMLError, ValueError) as e:
            raise ConfigurationError(f"設定ファイル解析失敗: {e}") from e
