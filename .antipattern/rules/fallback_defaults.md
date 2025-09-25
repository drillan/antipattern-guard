# Fallback to Defaults アンチパターン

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
