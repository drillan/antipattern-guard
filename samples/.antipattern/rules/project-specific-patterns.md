# プロジェクト固有アンチパターン

## 概要

このプロジェクトで特に注意すべきアンチパターンを定義します。

## 検出パターン

### ❌ 悪い例: ログレベルのハードコード

```python
logging.error("Database connection failed")  # ハードコード
logger.log(logging.WARNING, "Performance issue detected")  # 冗長
```

### ❌ 悪い例: マジックナンバーの多用

```python
if len(data) > 100:  # 100は何？
    process_in_chunks(data, 50)  # 50は何？

time.sleep(5)  # 5秒の根拠は？
```

### ❌ 悪い例: 設定の直接参照

```python
DB_URL = "sqlite:///app.db"  # ハードコード
API_KEY = "abc123"  # 機密情報の埋め込み
```

## ✅ 正しい実装

### 適切なログ管理

```python
logger.error("Database connection failed: %s", error_details)
logger.warning("Performance issue detected for query: %s", query_id)
```

### 設定の外部化

```python
# 環境変数から取得
DB_URL = os.environ["DATABASE_URL"]
API_KEY = os.environ.get("API_KEY")

# または設定ファイルから
config = Config()  # Pydantic BaseSettings
db_url = config.database_url
```

### 定数の明示的定義

```python
# 定数として明示的に定義
MAX_BATCH_SIZE = 100
CHUNK_SIZE = 50
RETRY_DELAY_SECONDS = 5

if len(data) > MAX_BATCH_SIZE:
    process_in_chunks(data, CHUNK_SIZE)

time.sleep(RETRY_DELAY_SECONDS)
```

## 重要度

- **CRITICAL**: 機密情報のハードコード
- **HIGH**: 設定値のハードコード
- **MEDIUM**: マジックナンバー
- **LOW**: ログメッセージの改善