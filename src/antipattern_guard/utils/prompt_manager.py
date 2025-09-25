"""プロンプト管理システム"""

import logging
from pathlib import Path
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class PromptManager:
    """プロンプトファイル管理

    .antipattern/prompts/ディレクトリからプロンプトを読み込み、変数を展開
    """

    DEFAULT_PROMPTS = {
        "system": """あなたは経験豊富なソフトウェアエンジニアで、コードレビューの専門家です。
特に以下の観点に注目してください：
- セキュリティ上の問題
- パフォーマンスの問題
- 保守性の問題
- アンチパターンの検出""",
        "detection": """以下のコードを分析し、アンチパターンを検出してください。

ファイル: {file_name}
言語: {language}

適用ルール:
{rules}

コード:
```{language}
{content}
```

以下の点に注目して分析してください：
1. 指定されたルールに違反するパターンの検出
2. コードの問題箇所を明確に特定
3. 具体的な改善提案の提供""",
        "compression": """以下のアンチパターンルールを圧縮し、重要な情報を保持しながらトークン数を削減してください。

圧縮基準:
- 重複する説明を統合
- 冗長な表現を簡潔に
- 例示は代表的なもののみ保持
- 本質的な検出条件は必ず保持

元のルール:
{rules}""",
    }

    def __init__(self, config: Optional[dict[str, Any]] = None):
        """初期化

        Args:
            config: 設定辞書
        """
        self.config = config or {}
        self.prompts_dir = Path(self.config.get("prompts_dir", ".antipattern/prompts"))
        self._cache: Dict[str, str] = {}

    def load_prompt(
        self, prompt_type: str, variables: Optional[Dict[str, str]] = None
    ) -> str:
        """プロンプトファイルを読み込み、変数を展開

        Args:
            prompt_type: プロンプトタイプ（system, detection, compression）
            variables: 展開する変数の辞書

        Returns:
            str: 変数展開済みのプロンプト
        """
        # キャッシュチェック
        if prompt_type not in self._cache:
            prompt_file = self.prompts_dir / f"{prompt_type}.md"

            if prompt_file.exists():
                try:
                    self._cache[prompt_type] = prompt_file.read_text(encoding="utf-8")
                    logger.debug(f"Loaded prompt from file: {prompt_file}")
                except Exception as e:
                    logger.warning(f"Failed to load prompt file {prompt_file}: {e}")
                    self._cache[prompt_type] = self._get_default_prompt(prompt_type)
            else:
                # デフォルトプロンプトを使用
                logger.debug(f"Using default prompt for {prompt_type}")
                self._cache[prompt_type] = self._get_default_prompt(prompt_type)

        prompt = self._cache[prompt_type]

        # 変数展開
        if variables:
            for key, value in variables.items():
                placeholder = f"{{{key}}}"
                if placeholder in prompt:
                    prompt = prompt.replace(placeholder, value)
                    logger.debug(f"Replaced {placeholder} in prompt")

        return prompt

    def _get_default_prompt(self, prompt_type: str) -> str:
        """デフォルトプロンプトを返す

        Args:
            prompt_type: プロンプトタイプ

        Returns:
            str: デフォルトプロンプト
        """
        return self.DEFAULT_PROMPTS.get(prompt_type, "")

    def create_default_prompts(self) -> None:
        """デフォルトプロンプトファイルを生成

        .antipattern/prompts/ディレクトリに3つのデフォルトプロンプトファイルを作成
        """
        self.prompts_dir.mkdir(parents=True, exist_ok=True)

        prompts = {
            "system.md": self.DEFAULT_PROMPTS["system"],
            "detection.md": self.DEFAULT_PROMPTS["detection"],
            "compression.md": self.DEFAULT_PROMPTS["compression"],
        }

        for filename, content in prompts.items():
            file_path = self.prompts_dir / filename
            if not file_path.exists():
                try:
                    file_path.write_text(content, encoding="utf-8")
                    logger.info(f"Created default prompt file: {file_path}")
                except Exception as e:
                    logger.error(f"Failed to create prompt file {file_path}: {e}")

    def list_prompts(self) -> list[str]:
        """利用可能なプロンプトをリスト

        Returns:
            list: プロンプトファイル名のリスト
        """
        prompts = []

        # ファイルベースのプロンプト
        if self.prompts_dir.exists():
            prompts.extend([f.stem for f in self.prompts_dir.glob("*.md")])

        # デフォルトプロンプト（ファイルがない場合）
        for prompt_type in self.DEFAULT_PROMPTS:
            if prompt_type not in prompts:
                prompts.append(f"{prompt_type} (default)")

        return prompts

    def clear_cache(self) -> None:
        """キャッシュをクリア

        プロンプトファイルが更新された場合などに使用
        """
        self._cache.clear()
        logger.debug("Prompt cache cleared")
