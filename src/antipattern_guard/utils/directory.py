"""ディレクトリ管理（Fail Fast・エラー透明性）"""

import logging
from pathlib import Path
from typing import List

from ..core.exceptions import (
    DirectoryCreationError,
    FileWriteError,
    GitignoreUpdateError,
)
from ..core.models import DirectoryManagerSettings

logger = logging.getLogger(__name__)


class DirectoryManager:
    """プロジェクトディレクトリ管理"""

    def __init__(self, settings: DirectoryManagerSettings):
        """初期化

        Args:
            settings: 強い型付け設定オブジェクト

        Raises:
            DirectoryCreationError: ディレクトリ検証失敗
        """
        self.settings = settings
        self.project_root = settings.project_root
        self.base_dir = settings.project_root / settings.base_dir_name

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
        sample_rule = """# Code Duplication (DRY違反) アンチパターン

## 概要
Don't Repeat Yourself (DRY) 原則に違反し、同一または類似のコードが複数箇所に存在するパターン。
コードの保守性を著しく低下させ、バグの温床となる最も一般的なアンチパターンの一つ。

## なぜ問題なのか

1. **保守コスト増大**: バグ修正や機能改善を複数箇所に適用する必要がある
2. **不整合リスク**: 一部だけ修正して他を忘れることで動作が不一致になる
3. **可読性低下**: 同じロジックを何度も読んで理解する必要がある
4. **技術的負債**: 時間とともに重複コードが微妙に異なり始める

## 検出対象パターン

### 1. 同一処理ロジックの重複

#### 違反例
```python
# user_service.py
def validate_email_for_user(email):
    if not email:
        return False
    if '@' not in email:
        return False
    parts = email.split('@')
    if len(parts) != 2:
        return False
    if '.' not in parts[1]:
        return False
    return True

# admin_service.py
def validate_email_for_admin(email):
    if not email:
        return False
    if '@' not in email:
        return False
    parts = email.split('@')
    if len(parts) != 2:
        return False
    if '.' not in parts[1]:
        return False
    return True  # ❌ 完全に同じロジックの重複
```

#### 改善例
```python
# validators.py
def validate_email(email):
    \"\"\"共通のメール検証ロジック\"\"\"
    if not email:
        return False
    if '@' not in email:
        return False
    parts = email.split('@')
    if len(parts) != 2:
        return False
    if '.' not in parts[1]:
        return False
    return True

# user_service.py
from validators import validate_email
# ✅ 共通ロジックを再利用

# admin_service.py
from validators import validate_email
# ✅ 共通ロジックを再利用
```

### 2. 定数値・マジックナンバーの重複

#### 違反例
```python
# payment.py
def calculate_tax(amount):
    return amount * 0.08  # ❌ マジックナンバー

# invoice.py
def get_tax_amount(price):
    return price * 0.08  # ❌ 同じ税率がハードコード

# report.py
def generate_tax_report(total):
    tax = total * 0.08  # ❌ また同じ値
    return f"税額: {tax}"
```

#### 改善例
```python
# constants.py
TAX_RATE = 0.08  # ✅ 定数として定義

# payment.py
from constants import TAX_RATE

def calculate_tax(amount):
    return amount * TAX_RATE

# invoice.py
from constants import TAX_RATE

def get_tax_amount(price):
    return price * TAX_RATE
```

### 3. エラーハンドリングの重複

#### 違反例
```python
def process_user_data(data):
    try:
        result = data['user']
    except KeyError:
        logger.error(f"必須フィールド 'user' が存在しません")
        raise ValueError("必須フィールド 'user' が存在しません")
    except TypeError:
        logger.error(f"データ形式が不正です")
        raise ValueError("データ形式が不正です")
    return result

def process_order_data(data):
    try:
        result = data['order']
    except KeyError:
        logger.error(f"必須フィールド 'order' が存在しません")
        raise ValueError("必須フィールド 'order' が存在しません")
    except TypeError:
        logger.error(f"データ形式が不正です")  # ❌ 同じエラー処理の重複
        raise ValueError("データ形式が不正です")
    return result
```

#### 改善例
```python
def safe_get_field(data, field_name):
    \"\"\"共通のフィールド取得とエラーハンドリング\"\"\"
    try:
        return data[field_name]
    except KeyError:
        logger.error(f"必須フィールド '{field_name}' が存在しません")
        raise ValueError(f"必須フィールド '{field_name}' が存在しません")
    except TypeError:
        logger.error(f"データ形式が不正です")
        raise ValueError("データ形式が不正です")

def process_user_data(data):
    return safe_get_field(data, 'user')  # ✅ 共通化

def process_order_data(data):
    return safe_get_field(data, 'order')  # ✅ 共通化
```

## リファクタリング手法

### 1. Extract Method（メソッドの抽出）
重複したコードブロックを独立した関数として切り出す

### 2. Extract Variable（変数の抽出）
重複した式や値を変数として抽出する

### 3. Template Method Pattern
共通の処理フローを基底クラスに定義し、詳細を派生クラスで実装

## 重要度

**CRITICAL** - 以下の理由により最重要アンチパターン：

1. **頻度**: 最も頻繁に発生するアンチパターン
2. **影響範囲**: コードベース全体の品質に影響
3. **保守コスト**: 修正コストが指数関数的に増大
4. **バグリスク**: 不整合によるバグの最大要因

## 参考指標

- **重複コード率**: 10%未満を目標（理想は5%未満）
- **メソッド長**: 20行以内を推奨
- **共通化の粒度**: 3回以上の重複で共通化を検討
"""

        sample_file = self.base_dir / "rules" / "dry_violation.md"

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
