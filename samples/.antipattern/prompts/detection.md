以下のコードを分析し、アンチパターンを検出してください。

ファイル: {file_name}
言語: {language}

適用ルール:
{rules}

コード:
```{language}
{content}
```

## 分析結果の要求

以下のJSON形式で結果を返してください：

```json
{
  "violations": [
    {
      "severity": "critical|high|medium|low",
      "line": 行番号（数値）,
      "column": 列番号（数値、0でも可）,
      "matched_text": "問題となるコード文字列",
      "message": "違反内容の簡潔な説明",
      "suggestion": "具体的な改善提案",
      "confidence": 信頼度（0.0-1.0の数値）
    }
  ]
}
```

違反がない場合は `{"violations": []}` を返してください。

## 重要な注意事項

- **matched_text**: 問題のあるコード片を正確に抽出してください
- **severity**: ルールで指定された重要度に従ってください
- **message**: 問題の本質を簡潔に説明してください
- **suggestion**: 実行可能で具体的な改善策を提案してください