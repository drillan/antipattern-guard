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

### 実装準拠のJSONスキーマ

#### 基本出力形式（実装モデルに準拠）
```json
{
  "files": [
    {
      "file_path": "/path/to/src/user_service.py",
      "violations": [
        {
          "rule_id": "default-fallback",
          "severity": "critical",
          "line": 42,
          "column": 8,
          "message": "Function returns hardcoded default when user data is missing",
          "code_snippet": "return \"Unknown User\"  # Antipattern: Default fallback",
          "suggestion": "Raise an exception or return Optional[str] instead",
          "confidence": 0.95
        }
      ],
      "analysis_time": 3.456,
      "model_used": "claude-3-5-sonnet-20241022",
      "cache_hit": false,
      "file_size": 3456,
      "line_count": 124,
      "failure_report": null,
      "claude_metrics": {
        "duration_ms": 2341,
        "duration_api_ms": 2100,
        "num_turns": 1,
        "total_cost_usd": 0.0042,
        "session_id": "sess_123",
        "input_tokens": 1500,
        "output_tokens": 250,
        "cache_creation_tokens": 0,
        "cache_read_tokens": 500,
        "model_usage": {},
        "is_error": false,
        "permission_denials": [],
        "uuid": "uuid-123"
      }
    }
  ],
  "total_time": 45.234,
  "total_violations": 25,
  "timestamp": "2024-01-15T14:30:25.123456",
  "version": "0.0.2",
  "interruption_info": null
}
```

#### 中断時の出力（interruption_info付き）
```json
{
  "files": [...],
  "total_time": 30.5,
  "total_violations": 15,
  "timestamp": "2024-01-15T14:30:25.123456",
  "version": "0.0.2",
  "interruption_info": {
    "status": "interrupted",
    "reason": "User requested cancellation",
    "completed_files": 8,
    "total_files": 25,
    "timestamp": "2024-01-15T14:30:25.123456"
  }
}
```

#### 分析失敗レポート付きの出力
```json
{
  "files": [
    {
      "file_path": "/path/to/src/data_processor.py",
      "violations": [],
      "analysis_time": 5.2,
      "model_used": "claude-3-5-sonnet-20241022",
      "cache_hit": false,
      "file_size": 2048,
      "line_count": 89,
      "failure_report": {
        "total_rules": 5,
        "successful_rules": 3,
        "failed_rules": [
          ["rule-001", "Claude API rate limit exceeded"],
          ["rule-003", "Rule definition parsing failed"]
        ]
      },
      "claude_metrics": {...}
    }
  ],
  "total_time": 45.234,
  "total_violations": 0,
  "timestamp": "2024-01-15T14:30:25.123456",
  "version": "0.0.2",
  "interruption_info": null
}
```

### JSONフィールド仕様（実装モデル準拠）

#### AnalysisResult オブジェクト（トップレベル）
```json
{
  "files": "array",                // FileAnalysisResultの配列
  "total_time": "number",          // 総実行時間（秒）
  "total_violations": "number",    // 総違反数
  "timestamp": "ISO8601",          // 分析実行時刻
  "version": "string",             // バージョン（例: "0.0.2"）
  "interruption_info": "object|null" // 中断情報（通常null）
}
```

#### FileAnalysisResult オブジェクト
```json
{
  "file_path": "string",           // ファイルパス（Path型から変換）
  "violations": "array",           // Violationオブジェクトの配列
  "analysis_time": "number",       // 分析実行時間（秒）
  "model_used": "string",          // 使用モデル名
  "cache_hit": "boolean",          // キャッシュヒットの有無
  "file_size": "number",           // ファイルサイズ（バイト）
  "line_count": "number",          // 行数
  "failure_report": "object|null", // 分析失敗レポート
  "claude_metrics": "object|null"  // Claude実行メトリクス
}
```

#### Violation オブジェクト
```json
{
  "rule_id": "string",             // ルールID
  "severity": "critical|high|medium|low", // 重要度（Severity enum）
  "line": "number",                // 行番号（0は不明）
  "column": "number",              // 列番号（0は不明）
  "message": "string",             // 違反内容の説明
  "code_snippet": "string",        // 問題となるコード（matched_textのエイリアス）
  "suggestion": "string",          // 改善提案
  "confidence": "number"           // 信頼度（0.0-1.0）
}
```

#### ClaudeExecutionMetrics オブジェクト
```json
{
  "duration_ms": "number",         // 総実行時間（ミリ秒）
  "duration_api_ms": "number",     // API通信時間（ミリ秒）
  "num_turns": "number",           // 対話ターン数
  "total_cost_usd": "number",      // 総コスト（USD）
  "session_id": "string",          // セッションID
  "input_tokens": "number",        // 入力トークン数
  "output_tokens": "number",       // 出力トークン数
  "cache_creation_tokens": "number", // キャッシュ作成トークン数
  "cache_read_tokens": "number",   // キャッシュ読み取りトークン数
  "model_usage": "object",         // モデル別使用統計
  "is_error": "boolean",           // エラー発生の有無
  "permission_denials": "array",   // 権限拒否一覧
  "uuid": "string"                  // 実行UUID
}
```

#### AnalysisFailureReport オブジェクト
```json
{
  "total_rules": "number",          // 総ルール数
  "successful_rules": "number",     // 成功ルール数
  "failed_rules": "array"           // 失敗ルール詳細 [[rule_id, error_message], ...]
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