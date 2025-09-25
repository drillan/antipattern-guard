# セキュリティアンチパターン

## 概要

セキュリティ上問題となる一般的なアンチパターンを検出します。これらのパターンは、情報漏洩、認証バイパス、インジェクション攻撃などの脆弱性を引き起こす可能性があります。

## なぜこれがアンチパターンなのか

1. **機密情報の漏洩**: パスワード、トークン、個人情報の意図しない露出
2. **認証・認可の不備**: セキュリティ制御の迂回
3. **インジェクション攻撃**: SQLインジェクション、コマンドインジェクション
4. **暗号化の不備**: 弱い暗号化や平文保存

## 検出パターン

### ❌ 悪い例: 機密情報のハードコーディング

```python
# アンチパターン: パスワードのハードコード
PASSWORD = "secret123"
API_KEY = "ak_1234567890abcdef"
DATABASE_URL = "postgresql://user:password@localhost/db"

def connect_to_api():
    return requests.get(
        "https://api.example.com/data",
        headers={"Authorization": "Bearer sk_live_abc123"}  # ハードコードされたトークン
    )
```

### ❌ 悪い例: SQLインジェクション脆弱性

```python
def get_user(user_id):
    # アンチパターン: SQLインジェクション脆弱性
    query = f"SELECT * FROM users WHERE id = {user_id}"
    return db.execute(query)

def search_products(name):
    # アンチパターン: 動的クエリ組み立て
    sql = "SELECT * FROM products WHERE name LIKE '%" + name + "%'"
    return cursor.execute(sql)
```

### ❌ 悪い例: 不適切な認証・認可

```python
def admin_only_function():
    # アンチパターン: 認証チェックなし
    return sensitive_data

def login(username, password):
    if username == "admin":
        return True  # アンチパターン: パスワード検証なし
    return False

@app.route('/api/data')
def get_data():
    # アンチパターン: 認可チェックなし
    return jsonify(all_sensitive_data)
```

### ❌ 悪い例: 弱い暗号化・ハッシュ化

```python
import hashlib

def hash_password(password):
    # アンチパターン: ソルトなしMD5
    return hashlib.md5(password.encode()).hexdigest()

def encrypt_data(data):
    # アンチパターン: 弱い暗号化
    return base64.b64encode(data.encode())

# アンチパターン: 平文保存
user_passwords = {
    "admin": "password123",
    "user": "qwerty"
}
```

### ❌ 悪い例: 機密情報のログ出力

```python
def authenticate_user(username, password):
    logger.info(f"Login attempt: {username}:{password}")  # アンチパターン: パスワードをログ出力

def process_payment(card_number, cvv):
    print(f"Processing card: {card_number}, CVV: {cvv}")  # アンチパターン: 機密情報を標準出力
```

## ✅ 正しい実装

### 環境変数による機密情報管理

```python
import os
from pathlib import Path

# 正しい: 環境変数から取得
PASSWORD = os.environ["DATABASE_PASSWORD"]
API_KEY = os.environ.get("API_KEY")

if not API_KEY:
    raise ValueError("API_KEY environment variable is required")

def connect_to_api():
    return requests.get(
        "https://api.example.com/data",
        headers={"Authorization": f"Bearer {API_KEY}"}
    )
```

### パラメータ化クエリ

```python
def get_user(user_id):
    # 正しい: パラメータ化クエリ
    query = "SELECT * FROM users WHERE id = %s"
    return db.execute(query, (user_id,))

def search_products(name):
    # 正しい: プレースホルダー使用
    sql = "SELECT * FROM products WHERE name LIKE %s"
    return cursor.execute(sql, (f"%{name}%",))
```

### 適切な認証・認可

```python
from functools import wraps

def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('authenticated'):
            raise UnauthorizedException("Authentication required")
        return f(*args, **kwargs)
    return decorated_function

@require_auth
def admin_only_function():
    if not session.get('is_admin'):
        raise ForbiddenException("Admin access required")
    return sensitive_data

def login(username, password):
    user = User.get_by_username(username)
    if user and user.verify_password(password):
        return True
    return False
```

### 強力な暗号化・ハッシュ化

```python
import bcrypt
from cryptography.fernet import Fernet

def hash_password(password):
    # 正しい: bcryptによるソルト付きハッシュ
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode(), salt)

def encrypt_data(data, key):
    # 正しい: 強力な暗号化
    f = Fernet(key)
    return f.encrypt(data.encode())

class User:
    def __init__(self, username, password):
        self.username = username
        self.password_hash = hash_password(password)  # ハッシュ化して保存
```

### 安全なログ出力

```python
def authenticate_user(username, password):
    # 正しい: パスワードを記録しない
    logger.info(f"Login attempt for user: {username}")

def process_payment(card_number, cvv):
    # 正しい: 機密部分をマスク
    masked_card = f"****-****-****-{card_number[-4:]}"
    logger.info(f"Processing card: {masked_card}")
```

## 検出キーワード

以下のパターンを含むコードを重点的にチェック：

- ハードコードされた機密情報: `password`, `secret`, `token`, `key`
- SQLインジェクション: `f"SELECT * FROM {table}"`, `+ user_input +`
- 弱い暗号化: `md5`, `sha1`, `base64.encode`
- 認証なし: `@app.route` without auth
- ログでの機密情報: `logger.*password`, `print.*token`

## 除外ケース

以下は正当なパターンのため除外：

1. **テストコード**: テスト用のダミーデータ
2. **設定例**: ドキュメント内のサンプルコード
3. **公開情報**: 非機密な設定値
4. **暗号化済みデータ**: 既に暗号化された値

## 重要度

- **CRITICAL**: 機密情報の漏洩、SQLインジェクション
- **HIGH**: 認証・認可の不備、弱い暗号化
- **MEDIUM**: 情報の過度な露出
- **LOW**: セキュリティベストプラクティス違反