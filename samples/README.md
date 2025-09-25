# Antipattern Guard サンプル設定とルール

このディレクトリには、antipattern-guard の使用方法を学習するためのサンプルルールとテストコードが含まれています。

## ディレクトリ構造

```
samples/
├── README.md                           # このファイル
├── rules/                              # アンチパターンルールファイル
│   ├── fallback-to-defaults.md         # フォールバック・デフォルト値アンチパターン
│   ├── security-antipatterns.md        # セキュリティアンチパターン
│   └── performance-antipatterns.md     # パフォーマンスアンチパターン
├── user_manager.py                     # DRY原則違反のサンプル
├── post_validator.py                   # フォールバック処理のサンプル
├── config_loader.py                    # 設定管理のアンチパターンサンプル
├── file_handler.py                     # ファイル処理のアンチパターンサンプル
├── blog_app.py                         # ブログアプリのサンプル
└── legacy_auth.py                      # 認証システムのサンプル
```

## 基本的な使用方法

### 1. 単一ファイルの分析

```bash
# 基本的な分析（Claude CLIデフォルトモデル使用）
apg check samples/user_manager.py --rules samples/rules/fallback-to-defaults.md

# モデル指定での分析
apg check samples/user_manager.py --rules samples/rules/fallback-to-defaults.md --model haiku

# 複数ルールでの分析
apg check samples/user_manager.py --rules samples/rules/fallback-to-defaults.md samples/rules/security-antipatterns.md
```

### 2. ディレクトリ全体の分析

```bash
# samples内の全Pythonファイルを分析
apg check samples/ --rules samples/rules/fallback-to-defaults.md --recursive

# 複数ルールでディレクトリ分析
apg check samples/ --rules samples/rules/*.md --recursive
```

### 3. 出力形式の制御

```bash
# デフォルト（Rich表示 + JSON自動保存）
apg check samples/user_manager.py --rules samples/rules/fallback-to-defaults.md

# JSON保存のみ（CI/CD用）
apg check samples/user_manager.py --rules samples/rules/fallback-to-defaults.md --json-only

# Rich表示のみ（ファイル保存なし）
apg check samples/user_manager.py --rules samples/rules/fallback-to-defaults.md --no-save

# 指定ファイルに保存
apg check samples/ --rules samples/rules/fallback-to-defaults.md -o analysis-report.json
```

## プロジェクト初期化とカスタマイズ

### samplesをベースとしたプロジェクト設定

```bash
# samplesディレクトリでプロジェクト初期化
cd samples
apg init --with-samples --with-prompts

# 生成される.antipattern/ディレクトリ構造
.antipattern/
├── config.yaml          # プロジェクト設定
├── rules/               # プロジェクト固有ルール（サンプル付き）
├── prompts/            # カスタマイズ可能なプロンプト
├── cache/              # 分析結果キャッシュ
├── results/            # 分析結果自動保存先
└── logs/               # デバッグログ・エラー情報
```

### .antipattern/config.yaml のサンプル

```yaml
# Claude CLIのデフォルトモデルを使用（推奨）
# model: "sonnet"  # 明示的に指定したい場合のみ

# プロンプトカスタマイズ
prompts:
  system: prompts/system.md      # システムプロンプト
  detection: prompts/detection.md # 検出指示
  compression: prompts/compression.md # ルール圧縮指示

# ルールファイル設定
rules:
  sources:
    - ".antipattern/rules/*.md"
    - "samples/rules/*.md"  # samplesルールも使用
  auto_discover: true

# 出力設定
output:
  auto_save: true          # デフォルトで.antipattern/results/に保存
  rich_display: true       # Rich形式で標準出力
```

## ルールファイルの詳細

### fallback-to-defaults.md
- **対象**: 本プロジェクトの主要検出ターゲット
- **検出内容**: データ不存在時のデフォルト値・推定値の自動返却
- **重要度**: CRITICAL～MEDIUM
- **価値**: プロジェクトのコア概念を体現

### security-antipatterns.md
- **対象**: セキュリティ脆弱性を引き起こすパターン
- **検出内容**: ハードコードされた認証情報、SQLインジェクション、弱い暗号化
- **重要度**: CRITICAL～HIGH
- **価値**: セキュリティ監査での活用

### performance-antipatterns.md
- **対象**: パフォーマンス問題を引き起こすパターン
- **検出内容**: N+1問題、非効率なループ、メモリリーク
- **重要度**: CRITICAL～LOW
- **価値**: パフォーマンス最適化での活用

## サンプルコードの詳細

### user_manager.py
- **アンチパターン**: DRY原則違反（メール検証・DB接続・エラー処理の重複）
- **検出例**: 同一のロジックが複数メソッドに重複
- **価値**: DRY原則違反の典型例として最適

### post_validator.py
- **アンチパターン**: フォールバック処理・ハードコード値
- **検出例**: `len(title) > 200` のような固定値、HTML sanitization の重複
- **価値**: 複数種類のアンチパターンを含む複合例

### その他のファイル
- **blog_app.py**: ブログアプリケーションのアンチパターン
- **config_loader.py**: 設定管理でのフォールバック処理
- **file_handler.py**: ファイル操作での問題パターン
- **legacy_auth.py**: 認証システムでのセキュリティ問題

## 実行例とテストケース

### セキュリティ監査での使用

```bash
# セキュリティルールで全サンプルをスキャン
apg check samples/ --rules samples/rules/security-antipatterns.md --recursive

# 結果をJSON形式で保存（他ツール連携用）
apg check samples/ --rules samples/rules/security-antipatterns.md --json-only -o security-audit.json

# CRITICALレベルのみを抽出（JSONQuery例）
apg check samples/ --rules samples/rules/security-antipatterns.md --json-only | jq '.files[].violations[] | select(.severity == "critical")'
```

### パフォーマンス最適化での使用

```bash
# パフォーマンス問題の検出
apg check samples/ --rules samples/rules/performance-antipatterns.md --recursive

# 特定ファイルの詳細分析
apg check samples/post_validator.py --rules samples/rules/performance-antipatterns.md --model sonnet
```

### フォールバック検出での使用（プロジェクトのメイン機能）

```bash
# メインのアンチパターン検出
apg check samples/ --rules samples/rules/fallback-to-defaults.md --recursive

# 高精度モデルでの分析
apg check samples/ --rules samples/rules/fallback-to-defaults.md --model opus
```

## カスタマイズ方法

### 独自ルールの追加

1. 新しいルールファイルを作成
```bash
# カスタムルールファイルの作成
echo "# My Custom Rule\n\n## 概要\n独自のアンチパターンの説明" > .antipattern/rules/my-custom-rule.md
```

2. プロンプトのカスタマイズ
```bash
# カスタムプロンプトの編集
$EDITOR .antipattern/prompts/detection.md
```

3. 設定のカスタマイズ
```bash
# 設定ファイルの編集
$EDITOR .antipattern/config.yaml
```

## Rich出力の例

```
╭─ Antipattern Analysis Report ──────────────────────╮
│ 📁 File: user_manager.py                            │
│ ⚡ Model: sonnet (14.2s)                           │
│ 🔍 Found 3 violations                              │
╰─────────────────────────────────────────────────────╯

❌ CRITICAL: Duplicated Email Validation [Line 25]
   └─ if not email or "@" not in email:
   💡 Suggestion: メール検証ロジックを共通関数に抽出

⚠️  MEDIUM: Hardcoded Database Path [Line 18]
   └─ self.db_path = "/tmp/blog.db"
   💡 Suggestion: 設定ファイルから読み込む

📊 Summary: 3 violations (1 critical, 0 high, 2 medium, 0 low)
✅ Results saved to: .antipattern/results/2025-09-25/15-21-00_analysis.json
```

## トラブルシューティング

### よくある問題

1. **Claude CLIが見つからない**
   ```bash
   # Claude CLIのインストール確認
   claude --version
   ```

2. **ルールファイルが見つからない**
   ```bash
   # ファイルパスの確認
   ls -la samples/rules/fallback-to-defaults.md
   ```

3. **設定エラー**
   ```bash
   # 設定の確認
   apg config show --effective
   ```

### デバッグ情報

```bash
# 詳細ログでの実行
apg check samples/user_manager.py --rules samples/rules/fallback-to-defaults.md --debug

# 失敗時のログ確認
ls -la .antipattern/logs/failed_*.json
```

## CI/CD統合

### GitHub Actions例

```yaml
- name: Antipattern Check
  run: |
    # 基本的なアンチパターン検出
    apg check . --rules samples/rules/fallback-to-defaults.md --json-only -o antipattern-report.json

    # セキュリティチェック
    apg check . --rules samples/rules/security-antipatterns.md --json-only -o security-report.json
```

### 結果の活用

```bash
# JSON出力から統計情報を抽出
jq '.analysis.total_violations' antipattern-report.json

# CRITICALレベルの問題のみ表示
jq '.files[].violations[] | select(.severity == "critical")' antipattern-report.json
```

この samples ディレクトリを使用することで、antipattern-guard の機能を即座に体験し、プロジェクトに適用できます。