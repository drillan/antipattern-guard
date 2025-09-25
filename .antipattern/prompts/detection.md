以下のコードを分析し、アンチパターンを検出してください。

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
{{
  "violations": [
    {{
      "severity": "critical|high|medium|low",
      "line": 行番号,
      "column": 列番号,
      "matched_text": "問題となるコード",
      "message": "違反内容の説明",
      "suggestion": "改善提案",
      "confidence": 0.0-1.0
    }}
  ]
}}
```