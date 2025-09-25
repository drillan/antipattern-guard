# Fallback to Defaults アンチパターン

データが存在しない場合にデフォルト値や推定値を返すパターンを検出してください。

## 検出すべきパターン

1. `dict.get(key, default_value)` でデフォルト値を指定
2. `if not value: value = default` のようなフォールバック処理
3. `try-except` でエラーを隠蔽してデフォルト値を返す
4. Noneチェック後のデフォルト値代入

## 重要度

- デフォルト値でエラーを隠蔽: CRITICAL
- 推定値・補完値の使用: HIGH
- 暗黙のデフォルト値: MEDIUM