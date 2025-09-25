# フォールバック・デフォルト値アンチパターン

## 概要

データが存在しない場合にデフォルト値や推定値を自動的に返すアンチパターンを検出します。これは「データが存在しない場合にデフォルト値を返す」という、本プロジェクトの主要な検出対象です。

## なぜこれがアンチパターンなのか

1. **エラーの隠蔽**: 本来発生すべきエラーが隠される
2. **デバッグの困難性**: 問題の原因が特定しにくくなる
3. **予期しない動作**: 暗黙的な仮定により意図しない結果が生成される
4. **データ整合性の問題**: 不正確なデータが生成・保存される

## 検出パターン

### ❌ 悪い例: デフォルト値へのフォールバック

```python
def get_user_config(user_id):
    config = database.get_config(user_id)
    if not config:
        return DEFAULT_CONFIG  # アンチパターン: エラーを隠蔽
    return config

def process_data(data=None):
    if data is None:
        data = {}  # アンチパターン: 空データで処理継続
    return transform(data)

def get_value(obj, key, default=None):
    return obj.get(key, default) or "fallback_value"  # アンチパターン: 複数の暗黙的フォールバック
```

### ❌ 悪い例: None/空チェック後のデフォルト値設定

```python
def calculate_score(metrics):
    if not metrics:
        metrics = {"score": 0}  # アンチパターン: 不正確なデータ生成
    return sum(metrics.values())

def get_project_root(path=None):
    if path is None:
        path = Path.cwd()  # アンチパターン: 暗黙的な現在ディレクトリ仮定
    return path
```

### ❌ 悪い例: 例外処理での暗黙的デフォルト

```python
def load_config(file_path):
    try:
        return json.load(open(file_path))
    except FileNotFoundError:
        return {}  # アンチパターン: ファイル不存在を隠蔽

def parse_number(value):
    try:
        return int(value)
    except ValueError:
        return 0  # アンチパターン: 無効な値を0として扱う
```

## ✅ 正しい実装

### 明示的エラー処理

```python
def get_user_config(user_id):
    config = database.get_config(user_id)
    if not config:
        raise ValueError(f"Configuration not found for user: {user_id}")
    return config

def process_data(data):
    if data is None:
        raise ValueError("Data parameter is required")
    if not data:
        raise ValueError("Data cannot be empty")
    return transform(data)
```

### 必須パラメータの明示

```python
def get_project_root(path: Path) -> Path:
    """明示的にpathパラメータを必須とする"""
    if not path.exists():
        raise FileNotFoundError(f"Path does not exist: {path}")
    return path

def calculate_score(metrics: dict) -> float:
    """メトリクスが必須であることを明示"""
    if not metrics:
        raise ValueError("Metrics dictionary cannot be empty")
    return sum(metrics.values())
```

### 適切な例外処理

```python
def load_config(file_path: Path) -> dict:
    """設定ファイルの存在を事前確認"""
    if not file_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {file_path}")

    try:
        return json.load(file_path.open())
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in config file {file_path}: {e}")

def parse_number(value: str) -> int:
    """数値変換失敗時の明示的エラー"""
    try:
        return int(value)
    except ValueError as e:
        raise ValueError(f"Cannot convert '{value}' to integer: {e}")
```

## 検出キーワード

以下のパターンを含むコードを重点的にチェック：

- `if not data:` → `return default`
- `data = data or default_value`
- `return obj.get(key, default) or fallback`
- `except Exception: return default`
- `if value is None: value = default`
- `Path.cwd()` without explicit user intent
- Empty dict/list as fallback: `{}, []`

## 除外ケース

以下は正当なパターンのため除外：

1. **明示的デフォルト値API**: `def func(timeout=30):`
2. **設定システム**: 明示的に設計されたデフォルト値機能
3. **ユーザー向けオプション**: UIでのデフォルト選択肢
4. **型チェック時の初期化**: `value: list = []`

## 重要度

- **CRITICAL**: データベース、ファイル操作、API呼び出し
- **HIGH**: ビジネスロジック、計算処理
- **MEDIUM**: UI表示、ログ出力
- **LOW**: デバッグ、開発支援機能