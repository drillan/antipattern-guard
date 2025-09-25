# 出力フォーマット仕様

**Antipattern Guard分析結果の出力形式完全仕様**

この文書では、Antipattern Guardが提供する全ての出力形式の詳細仕様と使用方法を説明します。

## 📊 サポート出力形式

### 利用可能な形式
1. **Rich** - コンソール用美しい表示
2. **JSON** - 構造化データ・プログラム処理用
3. **Text** - プレーンテキスト・ログ用

### 形式選択方法
```bash
# Rich形式（デフォルト）
antipattern check src/

# JSON形式
antipattern check src/ --output-format json

# テキスト形式
antipattern check src/ --output-format text

# ファイル出力
antipattern check src/ --output-format json --output-file results.json
```

## 🎨 Rich形式出力

### 概要
- **用途**: 対話的コンソール表示用
- **特徴**: カラフル、プログレスバー、表形式
- **推奨環境**: ターミナル、IDE統合コンソール

### 出力構造
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                                Antipattern Guard                                ┃
┃                            Analysis Report v0.0.2                             ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

📂 Project: MyProject (./src)
🕒 Analysis Time: 2024-01-15 14:30:25
⚡ Duration: 45.2s
🎯 Files Processed: 25 files
📏 Lines of Code: 5,432 lines

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                                   Summary                                      ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┌─────────────────────────────────────────────────────────────────────────────┐
│                                Violation Summary                            │
├─────────────┬────────┬─────────┬──────────┬────────────────────────────────┤
│ Severity    │ Count  │ Files   │ Percent  │ Description                    │
├─────────────┼────────┼─────────┼──────────┼────────────────────────────────┤
│ 🔴 Critical │    3   │    2    │   12.0%  │ Severe antipattern violations  │
│ 🟡 Warning  │    8   │    5    │   32.0%  │ Potential antipatterns         │
│ 🔵 Info     │   14   │    8    │   56.0%  │ Style and best practices       │
├─────────────┼────────┼─────────┼──────────┼────────────────────────────────┤
│ Total       │   25   │   15    │  100.0%  │ All violations found           │
└─────────────┴────────┴─────────┴──────────┴────────────────────────────────┘

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                               Detailed Results                               ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

🔴 CRITICAL: Default Value Fallback Detected
    📄 File: src/user_service.py:42-45
    🎯 Rule: default-fallback.md
    ⚠️  Issue: Function returns hardcoded default when user data is missing

    Code:
    ┌─────────────────────────────────────────────────────────────────────────┐
    │  40 │ def get_user_name(user_id):                                       │
    │  41 │     user = database.get_user(user_id)                            │
    │  42 │ ❌  if not user:                                                   │
    │  43 │ ❌      return "Unknown User"  # Antipattern: Default fallback    │
    │  44 │     return user.name                                              │
    │  45 │                                                                   │
    └─────────────────────────────────────────────────────────────────────────┘

    💡 Recommendation: Raise an exception or return Optional[str] instead
    🔧 Suggested Fix:
        if not user:
            raise UserNotFoundError(f"User {user_id} not found")

🟡 WARNING: Potential Null Check Issue
    📄 File: src/data_processor.py:28-31
    🎯 Rule: null-check.md
    ⚠️  Issue: Missing null validation before data processing

    Code:
    ┌─────────────────────────────────────────────────────────────────────────┐
    │  26 │ def process_data(raw_data):                                       │
    │  27 │     processed = clean_data(raw_data)                             │
    │  28 │ ⚠️  return processed.transform()  # May fail if processed is None │
    │  29 │                                                                   │
    └─────────────────────────────────────────────────────────────────────────┘

    💡 Recommendation: Add explicit null check
    🔧 Suggested Fix:
        if processed is None:
            raise DataProcessingError("Data cleaning failed")

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                              Analysis Complete                               ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

🎯 Quality Score: 78/100
📊 Coverage: 60% of files analyzed
⚡ Performance: 45.2s (Target: <60s)
💾 Cache Hit Rate: 82%

Next Steps:
  1. Fix 3 critical violations
  2. Review 8 warning-level issues
  3. Consider 14 improvement suggestions

For detailed JSON output: --output-format json
For integration: --output-file results.json
```

### Rich設定オプション
```yaml
output:
  rich:
    show_progress: true          # プログレスバー表示
    show_summary: true           # サマリー表示
    max_violations_display: 20   # 最大表示違反数
    color_scheme: "auto"         # カラースキーム: auto/dark/light
    show_code_context: true      # コードコンテキスト表示
    show_recommendations: true   # 推奨事項表示
    compact_mode: false          # コンパクト表示モード
```

## 📄 JSON形式出力

### 概要
- **用途**: プログラム処理、自動化ツール、データ分析
- **特徴**: 完全な構造化データ、machine-readable
- **推奨環境**: API統合、分析ツール、レポート生成

### 完全JSONスキーマ
```json
{
  "$schema": "https://antipattern-guard.com/schemas/analysis-result.json",
  "version": "1.0",
  "metadata": {
    "tool_name": "antipattern-guard",
    "tool_version": "0.0.2",
    "analysis_id": "uuid-v4-string",
    "timestamp": "2024-01-15T14:30:25.123Z",
    "duration_ms": 45234,
    "configuration": {
      "model": "claude-3-5-sonnet-20241022",
      "rules": [
        "default-fallback.md",
        "null-check.md"
      ],
      "output_format": "json",
      "concurrency": {
        "max_workers": 4,
        "batch_size": 10
      }
    }
  },
  "project": {
    "name": "MyProject",
    "version": "1.0.0",
    "root_path": "/path/to/project",
    "description": "Project description"
  },
  "analysis": {
    "start_time": "2024-01-15T14:29:40.000Z",
    "end_time": "2024-01-15T14:30:25.234Z",
    "duration_ms": 45234,
    "files_processed": 25,
    "files_skipped": 3,
    "files_failed": 1,
    "total_lines": 5432,
    "cache_stats": {
      "hits": 18,
      "misses": 7,
      "hit_rate": 0.72
    },
    "performance": {
      "avg_file_time_ms": 1809,
      "max_file_time_ms": 8742,
      "memory_peak_mb": 456,
      "cpu_utilization": 0.78
    }
  },
  "summary": {
    "total_violations": 25,
    "files_with_violations": 15,
    "quality_score": 78,
    "coverage_percentage": 60,
    "severity_distribution": {
      "critical": 3,
      "warning": 8,
      "info": 14
    },
    "rule_effectiveness": {
      "default-fallback.md": {
        "violations": 12,
        "files_affected": 8,
        "avg_severity": "warning"
      },
      "null-check.md": {
        "violations": 13,
        "files_affected": 7,
        "avg_severity": "info"
      }
    }
  },
  "violations": [
    {
      "id": "violation-uuid-1",
      "file_path": "src/user_service.py",
      "relative_path": "src/user_service.py",
      "rule_id": "default-fallback",
      "rule_file": "default-fallback.md",
      "severity": "critical",
      "title": "Default Value Fallback Detected",
      "description": "Function returns hardcoded default when user data is missing",
      "location": {
        "start_line": 42,
        "end_line": 43,
        "start_column": 8,
        "end_column": 28,
        "function_name": "get_user_name",
        "class_name": null
      },
      "code_context": {
        "before": [
          "def get_user_name(user_id):",
          "    user = database.get_user(user_id)"
        ],
        "violating": [
          "    if not user:",
          "        return \"Unknown User\"  # Antipattern: Default fallback"
        ],
        "after": [
          "    return user.name"
        ]
      },
      "analysis": {
        "confidence": 0.95,
        "reasoning": "The function returns a hardcoded string 'Unknown User' when the database query fails to find a user. This masks the actual error condition and prevents proper error handling by the caller.",
        "impact": "High - Calling code cannot distinguish between a successful response and a failure, potentially leading to incorrect application behavior."
      },
      "recommendations": [
        {
          "type": "fix",
          "priority": "high",
          "description": "Raise an exception to indicate the error condition",
          "code_example": "if not user:\n    raise UserNotFoundError(f'User {user_id} not found')",
          "rationale": "Explicit error handling allows callers to make informed decisions about how to handle missing users."
        },
        {
          "type": "alternative",
          "priority": "medium",
          "description": "Return Optional type to indicate possible absence",
          "code_example": "def get_user_name(user_id) -> Optional[str]:\n    # ...\n    if not user:\n        return None",
          "rationale": "Type system enforces null-checking by callers."
        }
      ],
      "metadata": {
        "first_detected": "2024-01-15T14:30:15.123Z",
        "detection_method": "llm_semantic",
        "model_version": "claude-3-5-sonnet-20241022",
        "processing_time_ms": 2341
      }
    }
  ],
  "files": [
    {
      "path": "src/user_service.py",
      "relative_path": "src/user_service.py",
      "size_bytes": 3456,
      "lines": 124,
      "language": "python",
      "violations": [
        {
          "violation_id": "violation-uuid-1",
          "severity": "critical",
          "line": 42
        }
      ],
      "analysis": {
        "processed": true,
        "skipped_reason": null,
        "processing_time_ms": 3456,
        "cache_hit": false
      },
      "quality_metrics": {
        "violation_density": 0.008,
        "complexity_score": 23,
        "maintainability_index": 67
      }
    }
  ],
  "rules": [
    {
      "id": "default-fallback",
      "file": "default-fallback.md",
      "title": "Default Value Fallback Detection",
      "description": "Detects functions that return default values when primary data is unavailable",
      "severity": "critical",
      "category": "reliability",
      "violations_found": 12,
      "files_affected": 8,
      "effectiveness": 0.89,
      "metadata": {
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-15T10:00:00Z",
        "author": "antipattern-guard",
        "version": "1.2"
      }
    }
  ],
  "errors": [
    {
      "type": "file_processing_error",
      "file_path": "src/corrupted_file.py",
      "error_message": "File encoding could not be determined",
      "timestamp": "2024-01-15T14:30:20.456Z",
      "recoverable": false
    }
  ],
  "warnings": [
    {
      "type": "performance_warning",
      "message": "File processing took longer than expected",
      "file_path": "src/large_file.py",
      "processing_time_ms": 8742,
      "threshold_ms": 5000,
      "timestamp": "2024-01-15T14:30:18.123Z"
    }
  ]
}
```

### JSONフィールド仕様

#### Metadata Section
```json
"metadata": {
  "tool_name": "string",           // ツール名
  "tool_version": "string",        // ツールバージョン
  "analysis_id": "uuid",           // 分析セッション ID
  "timestamp": "ISO8601",          // 分析完了時刻
  "duration_ms": "number",         // 総実行時間（ミリ秒）
  "configuration": "object"        // 使用された設定
}
```

#### Violation Object
```json
{
  "id": "uuid",                    // 違反固有ID
  "file_path": "string",           // ファイルパス（絶対）
  "relative_path": "string",       // 相対パス
  "rule_id": "string",             // ルール識別子
  "severity": "critical|warning|info", // 重要度
  "location": {
    "start_line": "number",        // 開始行
    "end_line": "number",          // 終了行
    "start_column": "number",      // 開始列
    "end_column": "number",        // 終了列
    "function_name": "string",     // 関数名（該当する場合）
    "class_name": "string"         // クラス名（該当する場合）
  },
  "analysis": {
    "confidence": "number",        // 信頼度（0-1）
    "reasoning": "string",         // 検出理由
    "impact": "string"            // 影響度説明
  },
  "recommendations": "array"       // 修正推奨事項
}
```

## 📝 Text形式出力

### 概要
- **用途**: ログファイル、プレーンテキスト処理
- **特徴**: シンプル、機械処理しやすい、カラーなし
- **推奨環境**: ログ解析、バッチ処理、メール送信

### 出力例
```
ANTIPATTERN GUARD ANALYSIS REPORT
=================================

Project: MyProject
Version: 1.0.0
Analysis Date: 2024-01-15 14:30:25
Duration: 45.2s
Files Processed: 25
Lines Analyzed: 5,432

SUMMARY
-------
Total Violations: 25
Files with Violations: 15 (60%)
Quality Score: 78/100

Severity Distribution:
  Critical: 3 (12%)
  Warning: 8 (32%)
  Info: 14 (56%)

VIOLATIONS
----------

CRITICAL: src/user_service.py:42-43
Rule: default-fallback.md
Title: Default Value Fallback Detected
Description: Function returns hardcoded default when user data is missing

Code Context:
  40: def get_user_name(user_id):
  41:     user = database.get_user(user_id)
> 42:     if not user:
> 43:         return "Unknown User"  # Antipattern: Default fallback
  44:     return user.name

Recommendation: Raise an exception to indicate the error condition
Suggested Fix:
    if not user:
        raise UserNotFoundError(f'User {user_id} not found')

WARNING: src/data_processor.py:28
Rule: null-check.md
Title: Potential Null Check Issue
Description: Missing null validation before data processing

Code Context:
  26: def process_data(raw_data):
  27:     processed = clean_data(raw_data)
> 28:     return processed.transform()  # May fail if processed is None

Recommendation: Add explicit null check

ANALYSIS COMPLETE
================
Next Steps:
1. Fix 3 critical violations
2. Review 8 warning-level issues
3. Consider 14 improvement suggestions

Performance Stats:
- Average file processing: 1.8s
- Cache hit rate: 72%
- Memory usage: 456MB peak
```

### Text設定オプション
```yaml
output:
  text:
    show_line_numbers: true      # 行番号表示
    show_code_context: true      # コードコンテキスト
    context_lines: 3             # コンテキスト行数
    show_recommendations: true   # 推奨事項表示
    compact_violations: false    # コンパクト表示
    separator_line: "="          # セクション区切り文字
```

## 🔧 出力カスタマイズ

### ファイル出力設定
```yaml
output:
  files:
    save_results: true
    results_dir: "analysis_results"
    filename_template: "analysis_{timestamp}_{format}.{ext}"
    timestamp_format: "%Y%m%d_%H%M%S"
    compression: false

  formats:
    json:
      pretty_print: true
      include_metadata: true
      include_code_context: true
      max_violations_per_file: 100

    text:
      encoding: "utf-8"
      line_endings: "unix"
      show_summary: true

    rich:
      export_html: false
      html_theme: "dark"
```

### 条件付き出力
```bash
# 重要度フィルタリング
antipattern check src/ --min-severity warning --output-format json

# 特定ルールのみ
antipattern check src/ --rules default-fallback.md --output-format rich

# ファイルパターンフィルタ
antipattern check src/ --include "**/*.py" --exclude "**/test_*.py" --output-format text
```

## 📊 統計情報詳細

### パフォーマンス統計
```json
"performance": {
  "total_duration_ms": 45234,
  "file_processing": {
    "avg_time_ms": 1809,
    "median_time_ms": 1456,
    "max_time_ms": 8742,
    "min_time_ms": 234,
    "percentile_95_ms": 5678
  },
  "memory": {
    "peak_mb": 456,
    "avg_mb": 234,
    "gc_count": 12,
    "gc_time_ms": 567
  },
  "api_calls": {
    "total": 89,
    "cached": 64,
    "api_time_ms": 23456,
    "avg_api_time_ms": 263
  }
}
```

### 品質メトリクス
```json
"quality_metrics": {
  "overall_score": 78,
  "coverage_percentage": 60,
  "violation_density": 0.0046,
  "complexity_score": 23,
  "maintainability_index": 67,
  "technical_debt_minutes": 180,
  "rule_effectiveness": {
    "default-fallback.md": 0.89,
    "null-check.md": 0.76
  }
}
```

## 🔄 出力フォーマット統合

### API統合例

#### Python統合
```python
import json
import subprocess

# Antipattern Guard実行
result = subprocess.run([
    'antipattern', 'check', 'src/',
    '--output-format', 'json',
    '--output-file', 'analysis.json'
], capture_output=True, text=True)

# 結果読み込み
with open('analysis.json', 'r') as f:
    analysis = json.load(f)

# 重要な違反のみ抽出
critical_violations = [
    v for v in analysis['violations']
    if v['severity'] == 'critical'
]

# レポート生成
print(f"Critical violations found: {len(critical_violations)}")
for violation in critical_violations:
    print(f"- {violation['file_path']}:{violation['location']['start_line']}")
    print(f"  {violation['title']}")
```

#### Node.js統合
```javascript
const { execSync } = require('child_process');
const fs = require('fs');

// 解析実行
execSync('antipattern check src/ --output-format json --output-file results.json');

// 結果読み込み
const results = JSON.parse(fs.readFileSync('results.json', 'utf8'));

// 品質スコア確認
if (results.summary.quality_score < 80) {
  console.error(`Quality score too low: ${results.summary.quality_score}`);
  process.exit(1);
}

console.log('Quality check passed!');
```

## 📚 出力形式選択ガイド

### 用途別推奨形式

| 用途 | 推奨形式 | 理由 |
|------|----------|------|
| 開発中の確認 | Rich | 視認性が高く、即座に問題を把握可能 |
| 自動化ツール | JSON | プログラム処理が容易、詳細な統計情報 |
| ログ保存 | Text | シンプル、ファイルサイズが小さい |
| レポート生成 | JSON | 柔軟なデータ処理、カスタムレポート作成 |
| メール通知 | Text | メールクライアントで読みやすい |
| ダッシュボード | JSON | API統合、リアルタイムメトリクス |

### パフォーマンス考慮事項

- **Rich形式**: 出力生成時間が最も長い（カラー処理、レイアウト計算）
- **JSON形式**: データ量が最も多い（完全な情報保持）
- **Text形式**: 最も軽量、高速出力

---

**📊 出力フォーマット仕様完成！**

これらの詳細仕様により、Antipattern Guardの分析結果を様々な環境や用途に最適化して活用いただけます。詳細な質問は [GitHub Discussions](https://github.com/driller/antipattern-guard2/discussions) でお尋ねください。