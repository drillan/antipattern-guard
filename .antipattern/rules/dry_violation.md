# Code Duplication (DRY違反) アンチパターン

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
    """共通のメール検証ロジック"""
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
    """共通のフィールド取得とエラーハンドリング"""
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
