# 使用方法ガイド

**実践的なワークフローと高度な使用方法**

このガイドでは、Antipattern Guardの日常的な使用方法から高度な活用法まで、実際の開発ワークフローに沿って説明します。

## 📊 基本的な使用パターン

### 開発中の継続的チェック

```bash
# 変更したファイルのみ分析
uv run antipattern check src/modified_file.py --rules .antipattern/rules/*.md

# 最後のコミット以降の変更ファイル
git diff --name-only HEAD~1 | grep '\.py$' | xargs uv run antipattern check --rules .antipattern/rules/*.md

# プルリクエスト前の全体チェック
uv run antipattern check src/ --rules .antipattern/rules/*.md --recursive
```

### チーム開発での活用

```bash
# 複数開発者が使用する共通ルール
uv run antipattern check src/ --rules .antipattern/rules/team-standards.md

# レビュー用の詳細レポート生成
uv run antipattern check src/ --rules .antipattern/rules/*.md --output review-$(date +%Y%m%d).json

# CI/CD環境での実行
uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only --no-save > ci-report.json
```

## 🎯 コマンドライン使用パターン

### ファイル・ディレクトリ指定

```bash
# 単一ファイル
uv run antipattern check app.py --rules .antipattern/rules/*.md

# 複数ファイル
uv run antipattern check app.py utils.py models.py --rules .antipattern/rules/*.md

# ディレクトリ全体
uv run antipattern check src/ --rules .antipattern/rules/*.md --recursive

# パターンマッチ（シェル展開）
uv run antipattern check src/**/*.py --rules .antipattern/rules/*.md

# 特定拡張子のみ
uv run antipattern check . --include "*.py" --include "*.js" --rules .antipattern/rules/*.md
```

### フィルタリングオプション

```bash
# 特定ファイルを除外
uv run antipattern check src/ --exclude "*_test.py" --exclude "migrations/*" --rules .antipattern/rules/*.md

# サイズ制限
uv run antipattern check src/ --max-file-size 100KB --rules .antipattern/rules/*.md

# 最小ファイルサイズ
uv run antipattern check src/ --min-file-size 10B --rules .antipattern/rules/*.md
```

### ルールファイル管理

```bash
# 複数ルールファイルの適用
uv run antipattern check src/ --rules security.md --rules quality.md --rules performance.md

# ルールディレクトリ全体
uv run antipattern check src/ --rules .antipattern/rules/

# 特定用途のルールセット
uv run antipattern check src/ --rules .antipattern/rules/web-*.md

# ルールの検証
uv run antipattern rules validate .antipattern/rules/*.md
```

## 🔧 出力形式とカスタマイズ

### 基本出力パターン

```bash
# デフォルト（JSON保存 + Rich表示）
uv run antipattern check src/ --rules .antipattern/rules/*.md

# JSON保存のみ（CI/CD用）
uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only

# Rich表示のみ（ファイル保存なし）
uv run antipattern check src/ --rules .antipattern/rules/*.md --no-save

# カスタム出力ファイル
uv run antipattern check src/ --rules .antipattern/rules/*.md --output reports/analysis-$(date +%Y%m%d).json
```

### Rich出力のカスタマイズ

```bash
# 詳細表示モード
uv run antipattern check src/ --rules .antipattern/rules/*.md --verbose

# 簡潔表示モード
uv run antipattern check src/ --rules .antipattern/rules/*.md --quiet

# 進捗表示
uv run antipattern check src/ --rules .antipattern/rules/*.md --progress
```

### JSON出力の加工

```bash
# 特定の重要度のみ抽出
uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only | jq '.violations[] | select(.severity == "high")'

# ファイル別の統計
uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only | jq '.summary.by_file'

# 重要度別の件数
uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only | jq '.summary.by_severity'
```

## ⚡ パフォーマンス最適化

### 並列処理の調整

```bash
# 並列数を明示的に指定
uv run antipattern check src/ --rules .antipattern/rules/*.md --max-workers 4

# CPU集約的な環境での制限
uv run antipattern check src/ --rules .antipattern/rules/*.md --max-workers 2

# シングルスレッド実行（デバッグ用）
uv run antipattern check src/ --rules .antipattern/rules/*.md --max-workers 1
```

### キャッシュ戦略

```bash
# キャッシュを使用した高速分析
uv run antipattern check src/ --rules .antipattern/rules/*.md --cache

# キャッシュを無効化して新規分析
uv run antipattern check src/ --rules .antipattern/rules/*.md --no-cache

# キャッシュ状態の確認
uv run antipattern cache stats

# 古いキャッシュのクリア
uv run antipattern cache clear --older-than 7d
```

### タイムアウト設定

```bash
# 短時間での分析（開発時）
uv run antipattern check src/ --rules .antipattern/rules/*.md --timeout 30

# 大きなファイル用の長時間設定
uv run antipattern check large_file.py --rules .antipattern/rules/*.md --timeout 300

# モデル別推奨タイムアウト
uv run antipattern check src/ --rules .antipattern/rules/*.md --model haiku --timeout 30
uv run antipattern check src/ --rules .antipattern/rules/*.md --model sonnet --timeout 60
uv run antipattern check src/ --rules .antipattern/rules/*.md --model opus --timeout 120
```

## 🤖 モデル選択と最適化

### 用途別モデル選択

```bash
# 開発中の高速チェック（コスト重視）
uv run antipattern check src/ --rules .antipattern/rules/*.md --model haiku

# コードレビュー前のバランス型チェック（推奨）
uv run antipattern check src/ --rules .antipattern/rules/*.md --model sonnet

# 本番リリース前の高精度チェック（品質重視）
uv run antipattern check src/ --rules .antipattern/rules/*.md --model opus

# デフォルト（Claude CLIの設定に依存：推奨）
uv run antipattern check src/ --rules .antipattern/rules/*.md
```

### モデル別の実行戦略

```bash
# 段階的分析（高速→詳細）
# Step 1: 高速スキャン
uv run antipattern check src/ --rules .antipattern/rules/*.md --model haiku --output quick-scan.json

# Step 2: 問題があるファイルのみ詳細分析
cat quick-scan.json | jq -r '.files[].file_path | select(. != null)' | xargs uv run antipattern check --rules .antipattern/rules/*.md --model opus
```

## 📝 プロンプトカスタマイズ

### システムプロンプトの指定

```bash
# コマンドライン直接指定
uv run antipattern check src/ --rules .antipattern/rules/*.md --system-prompt "あなたは金融システムの専門家です"

# ファイルから読み込み
uv run antipattern check src/ --rules .antipattern/rules/*.md --system-prompt-file .antipattern/prompts/financial.md

# テンプレート使用
uv run antipattern check src/ --rules .antipattern/rules/*.md --template security-focused
```

### 用途別プロンプト例

```bash
# セキュリティ重点分析
uv run antipattern check src/ --rules .antipattern/rules/*.md --system-prompt "セキュリティ脆弱性の検出に特化して分析してください"

# パフォーマンス重点分析
uv run antipattern check src/ --rules .antipattern/rules/*.md --system-prompt "パフォーマンスボトルネックとなる可能性のあるコードを特定してください"

# 保守性重点分析
uv run antipattern check src/ --rules .antipattern/rules/*.md --system-prompt "コードの保守性と可読性の観点から問題を特定してください"
```

## 📊 レポート生成と分析

### 定期レポートの自動生成

```bash
# 日次分析レポート
#!/bin/bash
DATE=$(date +%Y-%m-%d)
uv run antipattern check src/ \
  --rules .antipattern/rules/*.md \
  --output reports/daily-$DATE.json \
  --json-only

# 週次トレンド分析
uv run antipattern check src/ \
  --rules .antipattern/rules/*.md \
  --output reports/weekly-$(date +%Y-W%U).json \
  --model sonnet
```

### 分析結果の集約

```bash
# 複数プロジェクトの統合分析
for project in project1 project2 project3; do
  cd $project
  uv run antipattern check src/ --rules .antipattern/rules/*.md --output ../reports/$project-analysis.json --json-only
  cd ..
done

# 結果の統合
jq -s 'add' reports/*-analysis.json > reports/combined-analysis.json
```

### 統計情報の抽出

```bash
# ファイル別違反数ランキング
uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only | \
  jq -r '.summary.by_file | to_entries[] | "\(.value) \(.key)"' | \
  sort -nr | head -10

# ルール別違反数統計
uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only | \
  jq '.summary.by_rule'

# 重要度別の分布
uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only | \
  jq '.summary.by_severity'
```

## 🔍 デバッグとトラブルシューティング

### 詳細ログの出力

```bash
# 詳細実行ログ
uv run antipattern check src/ --rules .antipattern/rules/*.md --verbose

# デバッグモード
uv run antipattern check src/ --rules .antipattern/rules/*.md --debug

# プロンプトの保存（分析内容確認用）
uv run antipattern check src/ --rules .antipattern/rules/*.md --save-prompts debug/prompts/

# ドライラン（実際の分析は行わない）
uv run antipattern check src/ --rules .antipattern/rules/*.md --dry-run
```

### エラー分析

```bash
# タイムアウトエラーの対処
uv run antipattern check large_file.py --rules .antipattern/rules/*.md --timeout 300 --verbose

# メモリ不足の場合
uv run antipattern check src/ --rules .antipattern/rules/*.md --max-workers 1

# Claude API エラーの確認
uv run antipattern check src/ --rules .antipattern/rules/*.md --debug 2> error.log
```

## 🔄 ワークフロー統合

### Git フック統合

```bash
# pre-commit フック
#!/bin/bash
# .git/hooks/pre-commit

files=$(git diff --cached --name-only --diff-filter=ACM | grep '\.py$')
if [ ! -z "$files" ]; then
  echo "$files" | xargs uv run antipattern check --rules .antipattern/rules/*.md --json-only > /dev/null
  if [ $? -ne 0 ]; then
    echo "Antipattern violations found. Commit aborted."
    exit 1
  fi
fi
```

### IDE統合

```bash
# エディタ統合用タスク設定例
# 必要に応じてお使いのエディタの設定に合わせて調整してください

# コマンドライン実行例
uv run antipattern check ${file} --rules .antipattern/rules/*.md
```

### Makefile統合

```makefile
# Makefile
.PHONY: lint-antipattern
lint-antipattern:
	uv run antipattern check src/ --rules .antipattern/rules/*.md

.PHONY: lint-antipattern-ci
lint-antipattern-ci:
	uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only --output antipattern-report.json

.PHONY: lint-quick
lint-quick:
	uv run antipattern check src/ --rules .antipattern/rules/*.md --model haiku --timeout 30
```

## 📈 品質メトリクス管理

### 継続的品質監視

```bash
# ベースライン作成
uv run antipattern check src/ --rules .antipattern/rules/*.md --output baseline.json --json-only

# 改善度測定
uv run antipattern check src/ --rules .antipattern/rules/*.md --output current.json --json-only

# 違反数の比較
baseline_count=$(cat baseline.json | jq '.summary.total_violations')
current_count=$(cat current.json | jq '.summary.total_violations')
echo "Violations: $baseline_count -> $current_count"
```

### 品質ゲート設定

```bash
# 品質ゲート（違反数の制限）
#!/bin/bash
max_violations=10
current_violations=$(uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only | jq '.summary.total_violations')

if [ $current_violations -gt $max_violations ]; then
  echo "Quality gate failed: $current_violations violations (max: $max_violations)"
  exit 1
else
  echo "Quality gate passed: $current_violations violations"
fi
```

## 🛡️ セキュリティ考慮事項

### 機密情報の保護

```bash
# 機密情報を含むファイルの除外
uv run antipattern check src/ --exclude "*/secrets/*" --exclude "*.key" --rules .antipattern/rules/*.md

# 分析結果からの機密情報除去
uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only | jq 'del(.violations[].code_snippet | select(test("password|token|key")))'
```

### 分析ログの管理

```bash
# ログファイルの暗号化
uv run antipattern check src/ --rules .antipattern/rules/*.md --debug > analysis.log
gpg --encrypt --recipient your@email.com analysis.log
shred -u analysis.log
```

## 📚 参考情報

- [設定ガイド](configuration.md): 詳細な設定方法
- [CLIリファレンス](../api-reference/cli-commands.md): 全コマンドオプション
- [実例集](examples.md): 具体的な使用例
- [トラブルシューティング](troubleshooting.md): 問題解決方法

---

**🔥 活用準備完了！** これらのパターンを組み合わせることで、効率的なコード品質管理が実現できます。