# 設定ガイド

**Antipattern Guardの包括的な設定方法**

Antipattern Guardは柔軟な設定システムにより、様々なプロジェクトニーズに対応します。このガイドでは、設定ファイル、環境変数、コマンドラインオプションの詳細な使用方法を説明します。

## ⚙️ 設定システム概要

### 設定の優先順位

Antipattern Guardは以下の優先順位で設定を適用します（上位が優先）：

1. **コマンドラインオプション** （最高優先度）
2. **環境変数** (`ANTIPATTERN_*`)
3. **プロジェクト設定** (`.antipattern/config.yaml`)
4. **ユーザー設定** (`~/.antipattern/config.yaml`)
5. **デフォルト値** （最低優先度）

### 設定ファイルの場所

```
~/.antipattern/config.yaml        # ユーザーグローバル設定
./project/.antipattern/config.yaml # プロジェクト固有設定
```

## 📄 config.yaml 完全リファレンス

### 基本設定

```yaml
# .antipattern/config.yaml
version: "1.0.0"

# Claude モデル設定（省略推奨：Claude CLIのデフォルトを使用）
# model: "sonnet"  # haiku, sonnet, opus

# 基本設定
output:
  format: "json"           # JSON出力を基本とする
  auto_save: true          # 自動保存有効
  rich_display: true       # Rich形式のコンソール表示
  save_location: "results" # 保存先ディレクトリ（.antipattern/ からの相対パス）

# ルール設定
rules:
  sources:
    - ".antipattern/rules/*.md"
    - ".antipattern/rules/*.yaml"
  auto_discover: true      # ルールファイル自動発見
  compression:
    enabled: true          # ルール圧縮有効
    cache_results: true    # 圧縮結果キャッシュ

# キャッシュ設定
cache:
  enabled: true
  ttl: 3600               # 1時間（秒）
  max_size: "1GB"         # 最大キャッシュサイズ
  location: "cache"       # キャッシュディレクトリ

# パフォーマンス設定
performance:
  timeout: 60             # 分析タイムアウト（秒）
  max_workers: null       # null = CPU数に自動調整
  memory_limit: "1GB"     # メモリ使用制限
```

### プロンプト設定

```yaml
# プロンプトファイルで管理（推奨）
prompts:
  system: "prompts/system.md"          # システムプロンプト
  detection: "prompts/detection.md"    # 検出プロンプト
  compression: "prompts/compression.md" # 圧縮プロンプト

# または直接記述
prompts:
  system: |
    あなたはコード品質の専門家です。
    アンチパターンを検出し、改善提案を行ってください。
  detection: |
    以下のコードを分析してください：
    {content}
```

### モデル別設定

```yaml
# モデル別の詳細設定
models:
  haiku:
    timeout: 30
    max_tokens: 1000
    temperature: 0.1
    description: "高速・低コスト分析"
  sonnet:
    timeout: 60
    max_tokens: 2000
    temperature: 0.0
    description: "バランス型分析"
  opus:
    timeout: 120
    max_tokens: 4000
    temperature: 0.0
    description: "高精度分析"
```

### 高度な設定

```yaml
# 拡張設定
advanced:
  # プロンプトテンプレート
  templates:
    default: |
      分析対象ファイル: {file_name}
      言語: {language}

      適用ルール:
      {rules}

      コード:
      ```{language}
      {content}
      ```

      JSON形式で結果を返してください。

    security-focused: |
      セキュリティ観点から以下のコードを分析：
      {content}

  # フィルタ設定
  filters:
    file_patterns:
      include: ["*.py", "*.js", "*.ts"]
      exclude: ["*_test.py", "*.min.js"]

    min_file_size: 10      # 最小ファイルサイズ（バイト）
    max_file_size: 102400  # 最大ファイルサイズ（100KB）

  # ログ設定
  logging:
    level: "INFO"          # DEBUG, INFO, WARNING, ERROR
    file: "logs/antipattern.log"
    max_size: "10MB"
    backup_count: 5
```

## 🌍 環境変数設定

### 主要な環境変数

```bash
# Claude API設定
export ANTHROPIC_API_KEY="your_api_key"

# Antipattern Guard設定
export ANTIPATTERN_MODEL="sonnet"
export ANTIPATTERN_TIMEOUT="90"
export ANTIPATTERN_CACHE="true"
export ANTIPATTERN_OUTPUT_FORMAT="json"
export ANTIPATTERN_AUTO_SAVE="true"

# デバッグ設定
export ANTIPATTERN_DEBUG="false"
export ANTIPATTERN_VERBOSE="false"
export ANTIPATTERN_LOG_LEVEL="INFO"
```

### 環境変数とCLIオプションの対応

| 環境変数 | CLIオプション | 説明 |
|----------|---------------|------|
| `ANTIPATTERN_MODEL` | `--model` | 使用するClaudeモデル |
| `ANTIPATTERN_TIMEOUT` | `--timeout` | タイムアウト時間（秒） |
| `ANTIPATTERN_CACHE` | `--cache/--no-cache` | キャッシュ使用 |
| `ANTIPATTERN_OUTPUT_FORMAT` | `--json/--no-json` | 出力形式 |
| `ANTIPATTERN_MAX_WORKERS` | `--max-workers` | 最大並列数 |
| `ANTIPATTERN_SYSTEM_PROMPT` | `--system-prompt` | システムプロンプト |
| `ANTIPATTERN_DEBUG` | `--debug` | デバッグモード |
| `ANTIPATTERN_VERBOSE` | `--verbose` | 詳細出力 |

### 環境変数ファイル（.env）

```bash
# .env ファイル例
ANTHROPIC_API_KEY=sk-ant-xxxxx
ANTIPATTERN_MODEL=sonnet
ANTIPATTERN_TIMEOUT=60
ANTIPATTERN_CACHE=true
ANTIPATTERN_AUTO_SAVE=true
ANTIPATTERN_MAX_WORKERS=4
```

```bash
# .env ファイルの読み込み
source .env
uv run antipattern check src/ --rules .antipattern/rules/*.md
```

## 🏗️ プロジェクト別設定例

### Web開発プロジェクト

```yaml
# .antipattern/config.yaml (Web開発向け)
output:
  auto_save: true
  rich_display: true

rules:
  sources:
    - ".antipattern/rules/web-security.md"
    - ".antipattern/rules/javascript-patterns.md"
    - ".antipattern/rules/common-patterns.md"

advanced:
  filters:
    file_patterns:
      include: ["*.js", "*.ts", "*.jsx", "*.tsx", "*.py"]
      exclude: ["*.min.js", "node_modules/**", "dist/**"]

  templates:
    web-security: |
      Webアプリケーションのセキュリティ観点から以下のコードを分析：

      ファイル: {file_name}
      コード:
      ```{language}
      {content}
      ```

      特に以下の観点で確認：
      - XSS脆弱性
      - SQLインジェクション
      - CSRF攻撃
      - 機密情報の漏洩

models:
  sonnet:
    timeout: 90  # Web分析は少し長めに
```

### AI/機械学習プロジェクト

```yaml
# .antipattern/config.yaml (AI/ML向け)
prompts:
  system: |
    あなたはAI/機械学習の専門家です。
    データサイエンス特有のアンチパターンを重点的に検出してください。

rules:
  sources:
    - ".antipattern/rules/ml-patterns.md"
    - ".antipattern/rules/data-handling.md"
    - ".antipattern/rules/model-training.md"

advanced:
  filters:
    file_patterns:
      include: ["*.py", "*.ipynb"]
      exclude: ["*.pyc", "__pycache__/**", ".ipynb_checkpoints/**"]

  templates:
    ml-analysis: |
      機械学習プロジェクトのコード品質分析：

      {content}

      重点確認項目：
      - データリーケージ
      - 不適切なデータ前処理
      - モデル評価の問題
      - 再現性の問題

performance:
  timeout: 180  # Jupyter notebookは処理時間が長い場合がある
  max_workers: 2  # GPUメモリを考慮して並列数を制限
```

### 金融・フィンテックプロジェクト

```yaml
# .antipattern/config.yaml (金融向け)
prompts:
  system: |
    あなたは金融システムのセキュリティとコンプライアンスの専門家です。
    金融規制と業界のベストプラクティスに基づいてコードを分析してください。

rules:
  sources:
    - ".antipattern/rules/financial-compliance.md"
    - ".antipattern/rules/security-patterns.md"
    - ".antipattern/rules/audit-patterns.md"

advanced:
  logging:
    level: "DEBUG"  # 金融システムは詳細ログが必要
    file: "logs/compliance-analysis.log"

  templates:
    compliance-check: |
      金融コンプライアンス観点でのコード分析：

      {content}

      確認項目：
      - PCI DSS準拠
      - 個人情報保護
      - 監査ログの適切な出力
      - エラーハンドリングの適切性
      - 数値計算の精度

models:
  opus:  # 金融は最高精度モデル推奨
    timeout: 180
    max_tokens: 4000
```

## 📁 プロンプト管理

### プロンプトファイル構造

```
.antipattern/prompts/
├── system.md              # システムプロンプト
├── detection.md           # アンチパターン検出指示
├── compression.md         # ルール圧縮指示
└── templates/             # カスタムテンプレート
    ├── security.md
    ├── performance.md
    └── compliance.md
```

### システムプロンプト例

```markdown
<!-- .antipattern/prompts/system.md -->
# システムプロンプト

あなたはソフトウェア品質とセキュリティの専門家です。

## 専門領域
- コードアンチパターンの検出
- セキュリティ脆弱性の特定
- パフォーマンス問題の識別
- 保守性の評価

## 分析原則
1. **正確性**: 確実に問題のあるコードのみを指摘
2. **実用性**: 実装可能な改善提案を提供
3. **説明性**: 問題の理由を明確に説明
4. **優先順位**: 重要度に応じた分類

## 出力形式
必ずJSON形式で結果を返してください。
```

### 検出プロンプト例

```markdown
<!-- .antipattern/prompts/detection.md -->
# アンチパターン検出指示

以下のコードを分析し、アンチパターンを検出してください：

**ファイル**: {file_name}
**言語**: {language}

**適用ルール**:
{rules}

**分析対象コード**:
```{language}
{content}
```

## 検出重点項目

1. **データ品質アンチパターン**
   - デフォルト値によるエラー隠蔽
   - 推定値の不適切な使用
   - フォールバック処理の問題

2. **セキュリティ問題**
   - ハードコードされた機密情報
   - 入力値検証不足
   - 不適切な例外処理

3. **保守性問題**
   - マジックナンバー
   - 重複コード
   - 不明確な命名

JSON形式で検出結果を返してください。
```

## 🔧 設定の検証とテスト

### 設定ファイルの妥当性確認

```bash
# 設定内容の表示
uv run antipattern config show

# 実効設定（全優先度適用後）の確認
uv run antipattern config show --effective

# JSON形式で出力
uv run antipattern config show --json
```

### 設定テスト実行

```bash
# 設定を実際に適用せずに確認
uv run antipattern check sample.py --rules .antipattern/rules/*.md --dry-run

# デバッグモードでの詳細確認
uv run antipattern check sample.py --rules .antipattern/rules/*.md --debug

# プロンプトの保存と確認
uv run antipattern check sample.py --rules .antipattern/rules/*.md --save-prompts debug-prompts/
```

## 🎛️ 動的設定管理

### 設定の動的変更

```bash
# 一時的にモデルを変更
uv run antipattern check src/ --rules .antipattern/rules/*.md --model haiku

# タイムアウトを延長
uv run antipattern check large-file.py --rules .antipattern/rules/*.md --timeout 300

# キャッシュを無効化
uv run antipattern check src/ --rules .antipattern/rules/*.md --no-cache
```

### プロファイル別設定

```bash
# 開発環境プロファイル
export ANTIPATTERN_PROFILE=development
export ANTIPATTERN_MODEL=haiku
export ANTIPATTERN_TIMEOUT=30

# 本番環境プロファイル
export ANTIPATTERN_PROFILE=production
export ANTIPATTERN_MODEL=sonnet
export ANTIPATTERN_TIMEOUT=90
export ANTIPATTERN_LOG_LEVEL=ERROR
```

## 🔒 セキュリティ設定

### API キーの安全な管理

```bash
# 推奨: 環境変数での管理
export ANTHROPIC_API_KEY="sk-ant-xxxxx"

# 非推奨: 設定ファイルへの直接記述
# api_key: "sk-ant-xxxxx"  # 絶対に避ける
```

### 権限設定

```bash
# 設定ファイルの権限を制限
chmod 600 .antipattern/config.yaml
chmod 600 ~/.antipattern/config.yaml

# ディレクトリ権限
chmod 700 .antipattern/
```

## 🆘 設定トラブルシューティング

### よくある設定問題

#### 設定が反映されない

```bash
# 設定優先度の確認
uv run antipattern config show --effective

# 設定ファイルの構文確認
uv run antipattern config validate .antipattern/config.yaml
```

#### プロンプトファイルが読み込めない

```bash
# ファイル存在確認
ls -la .antipattern/prompts/

# 権限確認
ls -la .antipattern/prompts/*.md
```

#### 環境変数が認識されない

```bash
# 環境変数の確認
env | grep ANTIPATTERN

# 設定の確認
uv run antipattern config show --json | jq '.sources'
```

## 📚 参考情報

- [CLIコマンドリファレンス](../api-reference/cli-commands.md)
- [出力フォーマット仕様](../api-reference/output-formats.md)
- [トラブルシューティング](troubleshooting.md)

---

**⚙️ 設定完了！** 次は [使用方法ガイド](usage.md) で実際の運用方法を確認しましょう。