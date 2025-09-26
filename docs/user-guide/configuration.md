# 設定ガイド

**Antipattern Guardの包括的な設定方法**

Antipattern Guardは config.yaml 中心の統合設定システムにより、様々なプロジェクトニーズに対応します。このガイドでは、統合設計における設定ファイルとコマンドラインオプションの詳細な使用方法を説明します。

## ⚙️ 設定システム概要

### 設定の優先順位

Antipattern Guardは以下の優先順位で設定を適用します（上位が優先）：

1. **コマンドラインオプション** （最高優先度）
2. **プロジェクト設定** (`.antipattern/config.yaml`)
3. **デフォルト値** （最低優先度）

**注意**: v0.0.2以降、環境変数での設定は廃止され、config.yaml中心の統合設計に変更されました。

### 設定ファイルの場所

```
./project/.antipattern/config.yaml # プロジェクト固有設定（推奨）
```

**統合設計**: プロジェクトごとのconfig.yamlで全設定を管理します。

## 📄 config.yaml 完全リファレンス

### 基本設定

```yaml
# .antipattern/config.yaml - 統合設計による完全設定
version: "0.0.2"

# 実行設定（必須）
execution:
  max_workers: 4  # 最大並列ワーカー数
  timeout: 60     # タイムアウト（秒）

# モデル設定（必須）
models:
  valid: ['haiku', 'sonnet', 'opus']  # 有効なモデルリスト
  default: sonnet  # デフォルトモデル

# ルール設定
rules:
  sources:
    - ".antipattern/rules/*.md"
    - ".antipattern/rules/*.yaml"
    - ".claude/antipatterns"
  auto_discover: true

# 出力設定
output:
  format: "json"
  auto_save: true
  rich_display: true
  default_dir: ".antipattern/results"

# キャッシュ設定
cache:
  enabled: true
  ttl: 3600  # 秒
  directory: ".antipattern/cache"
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

### プロンプト設定（オプション）

```yaml
# プロンプト設定（--with-prompts オプション使用時）
prompts:
  system: "prompts/system.md"          # システムプロンプト
  detection: "prompts/detection.md"    # 検出指示
  compression: "prompts/compression.md" # 圧縮指示
```

### レガシー互換設定（後方互換性）

```yaml
# 旧モデル別設定（後方互換性のみ）
legacy_models:
  haiku:
    timeout: 30
    max_tokens: 1000
  sonnet:
    timeout: 60
    max_tokens: 2000
  opus:
    timeout: 120
    max_tokens: 4000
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

## 🔧 CLIオプション設定

### 主要なCLIオプション

```bash
# 基本的な使用方法
uv run antipattern check src/ --rules .antipattern/rules/*.md

# モデルを指定（config.yamlのdefaultを上書き）
uv run antipattern check src/ --rules .antipattern/rules/*.md --model haiku

# タイムアウトを指定（config.yamlの設定を上書き）
uv run antipattern check src/ --rules .antipattern/rules/*.md --timeout 120

# 最大並列数を指定
uv run antipattern check src/ --rules .antipattern/rules/*.md --max-workers 8

# カスタム設定ファイルを使用
uv run antipattern check src/ --rules .antipattern/rules/*.md --config custom-config.yaml
```

### CLIオプションと設定ファイルの対応

| CLIオプション | config.yaml設定 | 説明 |
|---------------|----------------|------|
| `--model` | `models.default` | 使用するClaudeモデル |
| `--timeout` | `execution.timeout` | タイムアウト時間（秒） |
| `--max-workers` | `execution.max_workers` | 最大並列数 |
| `--config` | - | 設定ファイルパス |
| `--debug` | - | デバッグモード |
| `--dry-run` | - | 設定確認モード |

### API キー設定

```bash
# Claude CLIの認証（推奨）
export ANTHROPIC_API_KEY="your_api_key"

# または Claude CLIで認証設定
claude auth login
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
# 現在の設定ファイルの確認
cat .antipattern/config.yaml

# 設定が有効か確認（dry-run）
uv run antipattern check sample.py --rules .antipattern/rules/dry_violation.md --dry-run

# 統合設計での設定確認例
🔍 設定確認 (Dry Run):
  設定ファイル: /project/.antipattern/config.yaml
  分析対象: sample.py
  ルール: .antipattern/rules/dry_violation.md
  モデル: sonnet
  タイムアウト: 60秒
  最大並列数: 4
  再帰的検索: True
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

# デバッグモードで実行
uv run antipattern check src/ --rules .antipattern/rules/*.md --debug
```

### プロファイル別設定

**統合設計**: v0.0.2以降は環境変数に依存せず、config.yaml中心の設定管理になりました。

```bash
# 開発環境での設定例（CLIオプション使用）
uv run antipattern check src/ --rules .antipattern/rules/*.md --model haiku --timeout 30

# 本番環境での設定例
uv run antipattern check src/ --rules .antipattern/rules/*.md --model sonnet --timeout 90

# プロジェクト初期化（統合設計）
uv run antipattern init --with-samples --max-workers 4 --model sonnet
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
# 設定ファイル内容の確認
cat .antipattern/config.yaml

# 設定の妥当性をdry-runで確認
uv run antipattern check sample.py --rules .antipattern/rules/*.md --dry-run
```

#### プロンプトファイルが読み込めない

```bash
# ファイル存在確認
ls -la .antipattern/prompts/

# 権限確認
ls -la .antipattern/prompts/*.md
```

#### 設定項目が認識されない

```bash
# 設定ファイルが存在するか確認
ls -la .antipattern/config.yaml

# YAMLファイルの構文確認
python -c "import yaml; yaml.safe_load(open('.antipattern/config.yaml'))"
```

## 📚 参考情報

- [CLIコマンドリファレンス](../api-reference/cli-commands.md)
- [出力フォーマット仕様](../api-reference/output-formats.md)
- [トラブルシューティング](troubleshooting.md)

---

**⚙️ 設定完了！** 次は [使用方法ガイド](usage.md) で実際の運用方法を確認しましょう。