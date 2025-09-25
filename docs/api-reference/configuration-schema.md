# 設定スキーマリファレンス

**Antipattern Guard設定ファイルの完全仕様**

この文書では、Antipattern Guardの設定ファイル（`.antipattern/config.yaml`）の完全なスキーマと使用方法を詳しく説明します。

## 📋 設定ファイル概要

### デフォルト設定ファイル構造
```
.antipattern/
├── config.yaml          # メイン設定ファイル
├── rules/               # ルールファイル格納
│   └── *.md            # Markdown形式のルールファイル
└── prompts/            # カスタムプロンプト格納
    └── *.md            # システムプロンプトファイル
```

### 設定の優先順位
1. **コマンドライン引数** (最高優先)
2. **環境変数**
3. **config.yaml設定**
4. **デフォルト値** (最低優先)

## 🔧 完全スキーマ定義

### ルートレベル設定

```yaml
# バージョン情報（必須）
version: "1.0"

# プロジェクト情報（オプション）
project:
  name: "MyProject"                    # プロジェクト名
  description: "Project description"   # プロジェクトの説明
  version: "0.1.0"                    # プロジェクトバージョン

# 解析設定
analysis:
  # Claude設定
  claude:
    model: "claude-3-5-sonnet-20241022"  # 使用するClaudeモデル
    timeout: 60                          # API呼び出しタイムアウト（秒）
    max_retries: 3                       # 最大再試行回数
    retry_delay: 2                       # 再試行間隔（秒）
    api_key_env: "ANTHROPIC_API_KEY"     # API キー環境変数名

  # プロンプト設定
  prompts:
    system_prompt_file: "prompts/system.md"     # システムプロンプトファイル
    user_prompt_template: "prompts/user.md"     # ユーザープロンプトテンプレート
    max_prompt_length: 10000                    # 最大プロンプト長

  # 並列処理設定
  concurrency:
    max_workers: 4                       # 最大ワーカー数
    batch_size: 10                       # バッチサイズ
    enable_parallel: true                # 並列処理有効化

  # キャッシュ設定
  cache:
    enabled: true                        # キャッシュ有効化
    ttl: 3600                           # TTL（秒）
    max_size: 1000                      # 最大キャッシュサイズ
    cache_dir: ".antipattern/cache"     # キャッシュディレクトリ

# ルール設定
rules:
  # デフォルトルール
  default_rules:
    - "rules/default-fallback.md"       # デフォルトフォールバック検出
    - "rules/null-check.md"             # Null チェックパターン
    - "rules/empty-validation.md"       # 空値バリデーション

  # カスタムルール
  custom_rules: []                      # プロジェクト固有のルール

  # ルールフィルタリング
  filters:
    enabled_rules: []                   # 有効にするルール（空の場合は全て）
    disabled_rules: []                  # 無効にするルール
    severity_filter: "info"             # 最低重要度レベル

# ファイル処理設定
files:
  # 対象ファイル設定
  include:
    patterns:                           # 対象ファイルパターン
      - "**/*.py"
      - "**/*.js"
      - "**/*.ts"
      - "**/*.java"
      - "**/*.go"
      - "**/*.rs"
    max_file_size: 1048576              # 最大ファイルサイズ（バイト）

  # 除外設定
  exclude:
    patterns:                           # 除外パターン
      - "**/node_modules/**"
      - "**/__pycache__/**"
      - "**/target/**"
      - "**/.git/**"
      - "**/venv/**"
      - "**/.venv/**"
    directories:                        # 除外ディレクトリ
      - "build"
      - "dist"
      - "coverage"

# 出力設定
output:
  # フォーマット設定
  format:
    default: "rich"                     # デフォルト出力形式
    available: ["rich", "json", "text"] # 利用可能な形式

  # Rich形式設定
  rich:
    show_progress: true                 # プログレスバー表示
    show_summary: true                  # サマリー表示
    max_violations_display: 20          # 最大表示違反数
    color_scheme: "auto"                # カラースキーム

  # JSON出力設定
  json:
    output_file: "analysis_results.json" # 出力ファイル名
    pretty_print: true                   # 整形出力
    include_metadata: true               # メタデータ含める

  # ファイル出力設定
  files:
    save_results: false                 # 結果をファイルに保存
    results_dir: "results"              # 結果保存ディレクトリ
    timestamp_format: "%Y%m%d_%H%M%S"   # タイムスタンプ形式

# ログ設定
logging:
  level: "INFO"                         # ログレベル
  format: "[{time}] {level} - {message}" # ログフォーマット
  file: "logs/antipattern.log"          # ログファイル
  max_size: "10MB"                      # 最大ログサイズ
  backup_count: 5                       # バックアップファイル数
  console_output: true                  # コンソール出力

# パフォーマンス設定
performance:
  # メモリ管理
  memory:
    max_memory_usage: "1GB"             # 最大メモリ使用量
    gc_threshold: 0.8                   # GC実行閾値

  # タイムアウト設定
  timeouts:
    file_analysis: 300                  # ファイル解析タイムアウト
    total_analysis: 3600                # 全体解析タイムアウト

  # 最適化設定
  optimization:
    enable_preprocessing: true          # 前処理最適化
    skip_unchanged: true                # 未変更ファイルスキップ
    incremental_analysis: true          # インクリメンタル解析

# 統合設定
integrations:
  # Git統合
  git:
    enabled: true                       # Git統合有効化
    commit_check: false                 # コミット時チェック
    pre_commit_hook: false              # pre-commitフック

  # IDE統合
  ide:
    language_server: false              # Language Server Protocol

# 開発者設定
development:
  # デバッグ設定
  debug:
    enabled: false                      # デバッグモード
    verbose_output: false               # 詳細出力
    save_intermediate: false            # 中間結果保存
    profile_performance: false          # パフォーマンスプロファイル

  # 実験的機能
  experimental:
    new_features: []                    # 有効にする実験的機能
    beta_models: false                  # ベータモデル使用
```

## 🎯 実用設定例

### 基本プロジェクト設定

```yaml
version: "1.0"

project:
  name: "WebAPI Project"
  description: "REST API backend service"
  version: "1.2.0"

analysis:
  claude:
    model: "claude-3-5-sonnet-20241022"
    timeout: 60

  concurrency:
    max_workers: 2
    enable_parallel: true

rules:
  default_rules:
    - "rules/default-fallback.md"
    - "rules/null-check.md"
  filters:
    severity_filter: "warning"

files:
  include:
    patterns:
      - "src/**/*.py"
      - "api/**/*.py"
  exclude:
    patterns:
      - "**/tests/**"
      - "**/__pycache__/**"

output:
  format:
    default: "rich"
  rich:
    show_progress: true
    max_violations_display: 50

logging:
  level: "INFO"
  console_output: true
```

### 高パフォーマンス設定

```yaml
version: "1.0"

analysis:
  claude:
    model: "claude-3-5-sonnet-20241022"
    max_retries: 5
    timeout: 120

  concurrency:
    max_workers: 8
    batch_size: 20
    enable_parallel: true

  cache:
    enabled: true
    ttl: 7200
    max_size: 5000

performance:
  memory:
    max_memory_usage: "2GB"
    gc_threshold: 0.7

  timeouts:
    file_analysis: 600
    total_analysis: 7200

  optimization:
    enable_preprocessing: true
    skip_unchanged: true
    incremental_analysis: true

files:
  include:
    max_file_size: 2097152  # 2MB
  exclude:
    patterns:
      - "**/node_modules/**"
      - "**/target/**"
      - "**/.git/**"
      - "**/build/**"
      - "**/dist/**"

output:
  format:
    default: "json"
  json:
    output_file: "results/analysis_{timestamp}.json"
    pretty_print: true
    include_metadata: true
  files:
    save_results: true
    results_dir: "analysis_results"

logging:
  level: "WARNING"
  file: "logs/performance.log"
  max_size: "50MB"
  backup_count: 10
```

### 開発環境設定

```yaml
version: "1.0"

project:
  name: "Development Environment"

analysis:
  claude:
    model: "claude-3-5-sonnet-20241022"
    timeout: 30

  concurrency:
    max_workers: 1
    enable_parallel: false

rules:
  default_rules:
    - "rules/default-fallback.md"
  custom_rules:
    - "custom/dev-patterns.md"
    - "custom/test-patterns.md"

files:
  include:
    patterns:
      - "src/**/*.py"
      - "tests/**/*.py"
  exclude:
    patterns:
      - "**/.pytest_cache/**"
      - "**/__pycache__/**"

output:
  format:
    default: "rich"
  rich:
    show_progress: true
    show_summary: true
    color_scheme: "dark"

development:
  debug:
    enabled: true
    verbose_output: true
    save_intermediate: true
  experimental:
    new_features: ["enhanced_analysis"]

logging:
  level: "DEBUG"
  console_output: true
  file: "debug.log"
```

### エンタープライズ設定

```yaml
version: "1.0"

project:
  name: "Enterprise Application"
  description: "Large-scale enterprise system"
  version: "2.1.0"

analysis:
  claude:
    model: "claude-3-5-sonnet-20241022"
    timeout: 180
    max_retries: 5

  concurrency:
    max_workers: 16
    batch_size: 50
    enable_parallel: true

  cache:
    enabled: true
    ttl: 86400  # 24時間
    max_size: 10000

rules:
  default_rules:
    - "rules/default-fallback.md"
    - "rules/null-check.md"
    - "rules/empty-validation.md"
  custom_rules:
    - "enterprise/security-patterns.md"
    - "enterprise/performance-patterns.md"
    - "enterprise/compliance-patterns.md"
  filters:
    severity_filter: "error"

files:
  include:
    patterns:
      - "src/**/*.java"
      - "service/**/*.java"
      - "api/**/*.java"
    max_file_size: 5242880  # 5MB
  exclude:
    patterns:
      - "**/target/**"
      - "**/.m2/**"
      - "**/node_modules/**"

output:
  format:
    default: "json"
  json:
    output_file: "reports/compliance_report_{timestamp}.json"
    pretty_print: true
    include_metadata: true
  files:
    save_results: true
    results_dir: "compliance_reports"

performance:
  memory:
    max_memory_usage: "4GB"
    gc_threshold: 0.6
  timeouts:
    file_analysis: 900
    total_analysis: 10800
  optimization:
    enable_preprocessing: true
    skip_unchanged: true
    incremental_analysis: true

integrations:
  git:
    enabled: true
    commit_check: true

logging:
  level: "INFO"
  file: "logs/compliance.log"
  max_size: "100MB"
  backup_count: 20
  format: "[{time:YYYY-MM-DD HH:mm:ss}] {level} | {message}"
```

## 🌍 環境変数マッピング

### 必須環境変数
```bash
# Claude API認証（必須）
export ANTHROPIC_API_KEY="sk-ant-..."

# プロジェクトルート（オプション）
export ANTIPATTERN_PROJECT_ROOT="/path/to/project"
```

### オプション環境変数
```bash
# Claude設定
export ANTHROPIC_MODEL="claude-3-5-sonnet-20241022"
export ANTHROPIC_TIMEOUT="60"
export ANTHROPIC_MAX_RETRIES="3"

# 並列処理設定
export ANTIPATTERN_MAX_WORKERS="4"
export ANTIPATTERN_BATCH_SIZE="10"

# キャッシュ設定
export ANTIPATTERN_CACHE_ENABLED="true"
export ANTIPATTERN_CACHE_TTL="3600"
export ANTIPATTERN_CACHE_DIR=".antipattern/cache"

# 出力設定
export ANTIPATTERN_OUTPUT_FORMAT="rich"
export ANTIPATTERN_JSON_OUTPUT="analysis_results.json"

# ログ設定
export ANTIPATTERN_LOG_LEVEL="INFO"
export ANTIPATTERN_LOG_FILE="antipattern.log"

# パフォーマンス設定
export ANTIPATTERN_MAX_MEMORY="1GB"
export ANTIPATTERN_FILE_TIMEOUT="300"
export ANTIPATTERN_TOTAL_TIMEOUT="3600"
```

## 🔍 設定検証

### 設定ファイル妥当性チェック
```bash
# 設定ファイル検証
antipattern config validate

# 設定内容表示
antipattern config show

# 設定ファイル生成
antipattern config init --template enterprise
```

### よくある設定エラー

#### 1. Claude API設定エラー
```yaml
# ❌ 間違った設定
analysis:
  claude:
    api_key: "sk-ant-..."  # APIキーを直接記述（危険）

# ✅ 正しい設定
analysis:
  claude:
    api_key_env: "ANTHROPIC_API_KEY"  # 環境変数から取得
```

#### 2. ファイルパス設定エラー
```yaml
# ❌ 間違った設定
rules:
  default_rules:
    - "/absolute/path/rule.md"  # 絶対パス（可搬性低）

# ✅ 正しい設定
rules:
  default_rules:
    - "rules/rule.md"  # 相対パス（.antipatternからの相対）
```

#### 3. 並列処理設定エラー
```yaml
# ❌ 間違った設定
analysis:
  concurrency:
    max_workers: 100  # 過度に大きな値

# ✅ 正しい設定
analysis:
  concurrency:
    max_workers: 4    # CPUコア数の1-2倍程度
```

## 📚 設定ベストプラクティス

### 1. 段階的設定管理
- **開発環境**: デバッグ有効、詳細ログ
- **テスト環境**: 並列処理最適化、中間結果保存
- **本番環境**: エラーログのみ、最大パフォーマンス

### 2. セキュリティ設定
- APIキーは必ず環境変数経由
- ログファイルにセンシティブ情報を含めない
- 結果ファイルのアクセス権限制限

### 3. パフォーマンス最適化
- プロジェクトサイズに応じた並列度調整
- キャッシュ設定による再解析時間短縮
- 不要ファイル除外パターンの最適化

### 4. 保守性向上
- 設定ファイルのコメント記述
- バージョン管理による設定変更追跡
- チーム共有設定のドキュメント化

---

**📋 設定管理完了！**

この設定スキーマリファレンスにより、Antipattern Guardを様々な環境や要求に最適化してご利用いただけます。詳細な質問は [GitHub Discussions](https://github.com/driller/antipattern-guard2/discussions) でお尋ねください。