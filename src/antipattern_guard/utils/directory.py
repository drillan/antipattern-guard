"""ディレクトリ管理（Fail Fast・エラー透明性）"""

import logging
from pathlib import Path
from typing import List

from ..core.exceptions import (
    DirectoryCreationError,
    FileWriteError,
    GitignoreUpdateError,
)

logger = logging.getLogger(__name__)


class DirectoryManager:
    """プロジェクトディレクトリ管理"""

    def __init__(self, project_root: Path = Path.cwd()):
        """初期化

        Args:
            project_root: プロジェクトルートディレクトリ

        Raises:
            DirectoryCreationError: ディレクトリ検証失敗
        """
        self.project_root = project_root
        self.base_dir = project_root / ".antipattern"

        # プロジェクトルートの存在確認（Fail Fast）
        if not self.project_root.exists():
            raise DirectoryCreationError(
                f"プロジェクトルートが存在しません: {self.project_root}"
            )

        if not self.project_root.is_dir():
            raise DirectoryCreationError(
                f"プロジェクトルートがディレクトリではありません: {self.project_root}"
            )

    def initialize_structure(self, force: bool = False) -> None:
        """ディレクトリ構造を初期化

        Args:
            force: 既存ディレクトリを上書き

        Raises:
            DirectoryCreationError: ディレクトリ作成失敗
        """
        # 既存チェック
        if self.base_dir.exists() and not force:
            raise DirectoryCreationError(
                ".antipattern already exists. Use --force to overwrite."
            )

        # 必要なディレクトリ一覧
        directories = [
            self.base_dir,
            self.base_dir / "rules",
            self.base_dir / "prompts",
            self.base_dir / "cache" / "rules",
            self.base_dir / "cache" / "analysis",
            self.base_dir / "results",
            self.base_dir / "logs",
        ]

        # ディレクトリ作成
        for directory in directories:
            try:
                directory.mkdir(parents=True, exist_ok=True)
                logger.info(f"ディレクトリ作成: {directory}")
            except OSError as e:
                # 即座に失敗（Fail Fast）
                raise DirectoryCreationError(
                    f"ディレクトリ作成失敗 [{directory}]: {e}"
                ) from e

    def update_gitignore(self, no_gitignore: bool = False) -> None:
        """.gitignoreを更新

        Args:
            no_gitignore: .gitignore更新をスキップ

        Raises:
            GitignoreUpdateError: .gitignore更新失敗
        """
        if no_gitignore:
            logger.info(".gitignore更新をスキップ")
            return

        gitignore_path = self.project_root / ".gitignore"
        gitignore_entries = [
            "",
            "# Antipattern Guard",
            ".antipattern/cache/",
            ".antipattern/results/",
            ".antipattern/logs/",
            "",
        ]

        try:
            # 既存の内容を読み込み
            existing_content = ""
            if gitignore_path.exists():
                existing_content = gitignore_path.read_text(encoding="utf-8")

            # 既に追加済みかチェック
            if "# Antipattern Guard" in existing_content:
                logger.info(".gitignore: 既に設定済み")
                return

            # 新しいエントリを追加
            new_content = (
                existing_content.rstrip() + "\n" + "\n".join(gitignore_entries)
            )
            gitignore_path.write_text(new_content, encoding="utf-8")
            logger.info(".gitignore更新完了")

        except OSError as e:
            # ファイル操作失敗は即座にエラー
            raise GitignoreUpdateError(f".gitignore更新失敗: {e}") from e

    def create_sample_rules(self) -> None:
        """サンプルルールファイルを作成

        Raises:
            FileWriteError: ファイル作成失敗
        """
        sample_rule = """# Fallback to Defaults アンチパターン

## 概要
エラー時やデータ不在時にデフォルト値を返すパターンは、問題を隠蔽し、デバッグを困難にします。

## 検出対象
- `dict.get(key, default_value)` の使用
- `try-except` でデフォルト値を返す
- 条件分岐でのフォールバック値設定

## 例

### 違反コード
```python
def get_config(key):
    return config.get(key, "default")  # ❌ デフォルト値でエラー隠蔽

def process_data(data):
    try:
        return data['value']
    except KeyError:
        return 0  # ❌ エラーを隠蔽
```

### 改善コード
```python
def get_config(key):
    if key not in config:
        raise KeyError(f"設定キー '{key}' が存在しません")
    return config[key]  # ✅ 明示的なエラー

def process_data(data):
    if 'value' not in data:
        raise ValueError("必須フィールド 'value' が存在しません")
    return data['value']  # ✅ 透明なエラー処理
```

## 重要度
**HIGH** - データの真正性を損なう重大な問題
"""

        sample_file = self.base_dir / "rules" / "fallback_defaults.md"

        try:
            sample_file.write_text(sample_rule, encoding="utf-8")
            logger.info(f"サンプルルール作成: {sample_file}")
        except OSError as e:
            raise FileWriteError(f"サンプルルール作成失敗: {e}") from e

    def create_prompt_templates(self) -> None:
        """プロンプトテンプレートを作成

        Raises:
            FileWriteError: ファイル作成失敗
        """
        prompts = {
            "system.md": """あなたは経験豊富なソフトウェアエンジニアで、コードレビューの専門家です。
特に以下の観点に注目してください：
- データの真正性（推測値・デフォルト値の排除）
- エラーの透明性（問題を隠蔽しない）
- コードの保守性

アンチパターンを検出し、具体的な改善提案を提供してください。""",
            "detection.md": """以下のコードを分析し、アンチパターンを検出してください。

ファイル: {file_name}
言語: {language}

適用ルール:
{rules}

コード:
```{language}
{content}
```

以下のJSON形式で結果を返してください：
```json
{
  "violations": [
    {
      "severity": "critical|high|medium|low",
      "line": 行番号,
      "column": 列番号,
      "matched_text": "問題となるコード",
      "message": "違反内容の説明",
      "suggestion": "改善提案",
      "confidence": 0.0-1.0
    }
  ]
}
```""",
            "compression.md": """以下のアンチパターンルールを圧縮し、重要な情報を保持しながらトークン数を削減してください。

圧縮基準:
- 重複する説明を統合
- 冗長な表現を簡潔に
- 例示は代表的なもののみ保持
- 検出パターンの本質は維持

元のルール:
{rules}""",
        }

        prompts_dir = self.base_dir / "prompts"

        for filename, content in prompts.items():
            file_path = prompts_dir / filename
            try:
                file_path.write_text(content, encoding="utf-8")
                logger.info(f"プロンプトテンプレート作成: {file_path}")
            except OSError as e:
                raise FileWriteError(
                    f"プロンプトテンプレート作成失敗 [{filename}]: {e}"
                ) from e

    def check_exists(self) -> bool:
        """ディレクトリ存在チェック

        Returns:
            .antipatternディレクトリが存在する場合True
        """
        return self.base_dir.exists()

    def get_directory_paths(self) -> List[Path]:
        """管理対象ディレクトリパス一覧を取得

        Returns:
            ディレクトリパスのリスト
        """
        return [
            self.base_dir,
            self.base_dir / "rules",
            self.base_dir / "prompts",
            self.base_dir / "cache" / "rules",
            self.base_dir / "cache" / "analysis",
            self.base_dir / "results",
            self.base_dir / "logs",
        ]
