# CLI コマンドリファレンス

**Antipattern Guard の完全コマンドリファレンス**

このリファレンスでは、Antipattern Guardの全CLIコマンド、オプション、引数について詳細に説明します。

## 📋 コマンド構造

```bash
antipattern [GLOBAL_OPTIONS] COMMAND [COMMAND_OPTIONS] [ARGUMENTS]

# 別名
apg [GLOBAL_OPTIONS] COMMAND [COMMAND_OPTIONS] [ARGUMENTS]
```

## 🌐 グローバルオプション

すべてのコマンドで使用可能なオプション：

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--version` | - | - | - | バージョン情報を表示して終了 |
| `--help` | `-h` | - | - | ヘルプメッセージを表示 |
| `--config` | - | Path | `~/.antipattern/config.yaml` | 設定ファイルのパス |
| `--verbose` | `-v` | bool | False | 詳細ログ出力 |
| `--quiet` | `-q` | bool | False | 最小出力モード |
| `--debug` | - | bool | False | デバッグモード |

### 使用例

```bash
# バージョン確認
antipattern --version

# 詳細ログ付きでコマンド実行
antipattern --verbose check src/ --rules .antipattern/rules/*.md

# カスタム設定ファイル使用
antipattern --config custom-config.yaml check src/ --rules .antipattern/rules/*.md
```

## 🔍 check - ファイル分析コマンド

**最も重要なコマンド：ファイルやディレクトリのアンチパターンを検出**

### 基本構文

```bash
antipattern check [OPTIONS] PATH
```

### 引数

| 引数 | 型 | 必須 | 説明 |
|-----|----|----- |----|
| `PATH` | Path | ✓ | 分析対象のファイルまたはディレクトリ |

### 基本オプション

#### ルール指定（必須）

| オプション | 短縮形 | 型 | 必須 | 説明 |
|-----------|--------|----|----- |----|
| `--rules` | `-r` | List[Path] | ✓ | ルールファイル（複数指定可能）|

```bash
# 単一ルールファイル
antipattern check src/ --rules security.md

# 複数ルールファイル
antipattern check src/ --rules security.md --rules performance.md --rules quality.md

# ワイルドカード使用
antipattern check src/ --rules .antipattern/rules/*.md
```

#### ファイルフィルタリング

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--recursive` | - | bool | True | ディレクトリの再帰検索 |
| `--include` | - | List[str] | `["*.py"]` | 対象ファイルパターン |
| `--exclude` | - | List[str] | `[]` | 除外ファイルパターン |
| `--max-file-size` | - | str | `"100KB"` | 最大ファイルサイズ |
| `--min-file-size` | - | str | `"1B"` | 最小ファイルサイズ |

```bash
# 複数の拡張子を対象
antipattern check src/ --include "*.py" --include "*.js" --rules .antipattern/rules/*.md

# テストファイルを除外
antipattern check src/ --exclude "*_test.py" --exclude "test_*.py" --rules .antipattern/rules/*.md

# 大きなファイルを除外
antipattern check src/ --max-file-size 50KB --rules .antipattern/rules/*.md
```

### 出力制御オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--output` | `-o` | Path | `.antipattern/results/` | 出力ファイル/ディレクトリ |
| `--no-save` | - | bool | False | ファイル保存せず Rich 出力のみ |
| `--json-only` | - | bool | False | JSON保存のみ（Rich出力なし）|
| `--format` | - | str | `"auto"` | 出力形式（auto/json/rich/both） |

#### 出力パターン

```bash
# デフォルト：JSON保存 + Rich表示
antipattern check src/ --rules .antipattern/rules/*.md

# CI/CD用：JSON出力のみ
antipattern check src/ --rules .antipattern/rules/*.md --json-only

# 対話用：Rich表示のみ
antipattern check src/ --rules .antipattern/rules/*.md --no-save

# カスタムファイル名
antipattern check src/ --rules .antipattern/rules/*.md --output report-$(date +%Y%m%d).json
```

### AI・モデル制御オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--model` | `-m` | str | None | Claudeモデル（haiku/sonnet/opus） |
| `--system-prompt` | - | str | None | システムプロンプト |
| `--system-prompt-file` | - | Path | None | システムプロンプトファイル |
| `--template` | - | str | `"default"` | プロンプトテンプレート |

```bash
# モデル指定
antipattern check src/ --rules .antipattern/rules/*.md --model haiku      # 高速
antipattern check src/ --rules .antipattern/rules/*.md --model sonnet     # バランス
antipattern check src/ --rules .antipattern/rules/*.md --model opus       # 高精度

# カスタムプロンプト
antipattern check src/ --rules .antipattern/rules/*.md --system-prompt "あなたは金融システムの専門家です"

# プロンプトファイル使用
antipattern check src/ --rules .antipattern/rules/*.md --system-prompt-file prompts/security.md

# テンプレート使用
antipattern check src/ --rules .antipattern/rules/*.md --template security-focused
```

### パフォーマンスオプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--timeout` | `-t` | float | 60.0 | 分析タイムアウト（秒） |
| `--max-workers` | - | int | CPU数 | 最大並列数 |
| `--cache` / `--no-cache` | - | bool | True | キャッシュ使用制御 |
| `--memory-limit` | - | str | `"1GB"` | メモリ使用制限 |

```bash
# 高速分析（短いタイムアウト + 制限された並列数）
antipattern check src/ --rules .antipattern/rules/*.md --timeout 30 --max-workers 2

# 重いファイル用の長時間設定
antipattern check large_file.py --rules .antipattern/rules/*.md --timeout 300

# キャッシュ無効化
antipattern check src/ --rules .antipattern/rules/*.md --no-cache
```

### デバッグ・開発オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--dry-run` | - | bool | False | 実行せずに設定を表示 |
| `--save-prompts` | - | Path | None | プロンプトを保存するディレクトリ |
| `--show-progress` | - | bool | False | 進捗表示 |

```bash
# 設定確認（実際の分析は行わない）
antipattern check src/ --rules .antipattern/rules/*.md --dry-run

# プロンプトをデバッグ用に保存
antipattern check src/ --rules .antipattern/rules/*.md --save-prompts debug/prompts/

# 進捗表示付き
antipattern check src/ --rules .antipattern/rules/*.md --show-progress
```

## 🏗️ init - プロジェクト初期化コマンド

**.antipatternディレクトリとプロジェクト設定の初期化**

### 基本構文

```bash
antipattern init [OPTIONS]
```

### オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--interactive` | `-i` | bool | False | 対話式設定モード |
| `--with-samples` | - | bool | False | サンプルルールを含める |
| `--with-prompts` | - | bool | False | デフォルトプロンプトファイル生成 |
| `--force` | `-f` | bool | False | 既存設定を上書き |
| `--migrate-from` | - | Path | None | 既存設定からマイグレーション |
| `--model` | - | str | None | デフォルトモデル設定 |
| `--no-gitignore` | - | bool | False | .gitignore更新をスキップ |

### 使用例

```bash
# 基本初期化
antipattern init

# サンプル付き初期化（推奨）
antipattern init --with-samples

# プロンプトファイル付き初期化
antipattern init --with-prompts

# 対話式初期化
antipattern init --interactive

# 既存設定の上書き
antipattern init --force

# 別プロジェクトからの設定移行
antipattern init --migrate-from ../old-project/.antipattern/
```

### 生成される構造

```
.antipattern/
├── config.yaml          # 基本設定
├── rules/               # ルールファイル
│   └── sample-rules.md  # --with-samples時
├── prompts/             # --with-prompts時
│   ├── system.md
│   ├── detection.md
│   └── compression.md
├── cache/               # キャッシュ（自動生成）
├── results/             # 結果保存先（自動生成）
└── logs/                # ログ（自動生成）
```

## 💾 cache - キャッシュ管理コマンド

**分析結果キャッシュの管理と最適化**

### サブコマンド構造

```bash
antipattern cache SUBCOMMAND [OPTIONS]
```

### cache stats - キャッシュ統計表示

```bash
antipattern cache stats [OPTIONS]
```

#### オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--json` | - | bool | False | JSON形式で統計出力 |
| `--detailed` | - | bool | False | 詳細統計表示 |

#### 使用例

```bash
# 基本統計
antipattern cache stats

# JSON形式で出力
antipattern cache stats --json

# 詳細統計
antipattern cache stats --detailed
```

#### 出力例

```
📊 Cache Statistics
├── Total entries: 1,250
├── Total size: 45.2 MB
├── Hit rate: 87%
├── Oldest entry: 2025-09-20 10:30:00
└── Newest entry: 2025-09-25 11:45:00

📁 By type:
├── Rule compression: 850 entries (32.1 MB)
└── Analysis results: 400 entries (13.1 MB)
```

### cache clear - キャッシュクリア

```bash
antipattern cache clear [OPTIONS]
```

#### オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--all` | - | bool | False | 全キャッシュクリア |
| `--older-than` | - | str | None | 指定期間より古いキャッシュをクリア |
| `--type` | - | str | None | 特定タイプのキャッシュクリア |
| `--confirm` / `--no-confirm` | - | bool | True | 確認プロンプト表示制御 |

#### 使用例

```bash
# 7日前より古いキャッシュをクリア
antipattern cache clear --older-than 7d

# 1時間前より古いキャッシュをクリア
antipattern cache clear --older-than 1h

# 全キャッシュクリア（確認あり）
antipattern cache clear --all

# 全キャッシュクリア（確認なし）
antipattern cache clear --all --no-confirm

# 分析結果キャッシュのみクリア
antipattern cache clear --type analysis
```

### cache prune - キャッシュ最適化

```bash
antipattern cache prune [OPTIONS]
```

#### オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--max-size` | - | str | `"1GB"` | 最大キャッシュサイズ |
| `--max-age` | - | str | `"30d"` | 最大保持期間 |
| `--min-hit-count` | - | int | 1 | 最小ヒット回数 |

#### 使用例

```bash
# サイズベースの最適化
antipattern cache prune --max-size 500MB

# 時間ベースの最適化
antipattern cache prune --max-age 7d

# ヒット回数ベースの最適化
antipattern cache prune --min-hit-count 3
```

## ⚙️ config - 設定管理コマンド

**設定ファイルの表示、編集、検証**

### サブコマンド構造

```bash
antipattern config SUBCOMMAND [OPTIONS]
```

### config show - 現在の設定表示

```bash
antipattern config show [OPTIONS]
```

#### オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--json` | - | bool | False | JSON形式で出力 |
| `--effective` | - | bool | False | 実効設定（全優先度適用後）を表示 |
| `--sources` | - | bool | False | 設定ソースを表示 |

#### 使用例

```bash
# 現在の設定表示
antipattern config show

# 実効設定（優先度適用後）
antipattern config show --effective

# JSON形式で出力
antipattern config show --json

# 設定ソース情報付き
antipattern config show --sources
```

### config edit - 設定編集

```bash
antipattern config edit [OPTIONS]
```

#### オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--editor` | - | str | `$EDITOR` | 使用するエディタ |
| `--global` | - | bool | False | グローバル設定を編集 |

#### 使用例

```bash
# プロジェクト設定を編集
antipattern config edit

# グローバル設定を編集
antipattern config edit --global

# 特定エディタで編集
antipattern config edit --editor vim
```

### config validate - 設定検証

```bash
antipattern config validate [CONFIG_FILE]
```

#### 使用例

```bash
# 現在の設定を検証
antipattern config validate

# 特定の設定ファイルを検証
antipattern config validate custom-config.yaml
```

## 📏 rules - ルール管理コマンド

**アンチパターンルールの検証、圧縮テスト**

### サブコマンド構造

```bash
antipattern rules SUBCOMMAND [OPTIONS] [RULE_FILES...]
```

### rules validate - ルール検証

```bash
antipattern rules validate [OPTIONS] RULE_FILES...
```

#### 引数

| 引数 | 型 | 必須 | 説明 |
|-----|----|------|-----|
| `RULE_FILES` | List[Path] | ✓ | 検証対象ルールファイル |

#### オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--strict` | - | bool | False | 厳密モードで検証 |
| `--format` | - | str | `"auto"` | ルール形式（auto/markdown/yaml） |

#### 使用例

```bash
# 単一ルールファイル検証
antipattern rules validate .antipattern/rules/security.md

# 複数ルールファイル検証
antipattern rules validate .antipattern/rules/*.md

# 厳密モードで検証
antipattern rules validate --strict .antipattern/rules/*.md
```

### rules compress - ルール圧縮テスト

```bash
antipattern rules compress [OPTIONS] RULE_FILES...
```

#### オプション

| オプション | 短縮形 | 型 | デフォルト | 説明 |
|-----------|--------|----|-----------|----|
| `--output` | `-o` | Path | None | 圧縮結果出力ファイル |
| `--stats` | - | bool | False | 圧縮統計表示 |
| `--preview` | - | bool | False | 圧縮結果プレビュー |

#### 使用例

```bash
# ルール圧縮テスト
antipattern rules compress .antipattern/rules/*.md

# 統計付きで実行
antipattern rules compress --stats .antipattern/rules/*.md

# 圧縮結果を保存
antipattern rules compress --output compressed-rules.md .antipattern/rules/*.md

# 圧縮結果をプレビュー
antipattern rules compress --preview .antipattern/rules/*.md
```

## 🔄 終了コードとエラーハンドリング

### 終了コード一覧

| 終了コード | 意味 | 説明 |
|-----------|------|------|
| 0 | 成功 | 正常終了 |
| 1 | 一般エラー | 予期しないエラー |
| 2 | CLI引数エラー | 不正なオプション・引数 |
| 3 | ファイルエラー | ファイル読み込み・書き込み失敗 |
| 4 | Claude CLIエラー | Claude CLI実行失敗 |
| 5 | 設定エラー | 設定ファイル・環境変数エラー |
| 6 | ルールエラー | ルールファイル形式・内容エラー |
| 7 | キャッシュエラー | キャッシュ操作失敗 |

### エラーメッセージの構造

```bash
# 一般的なエラー形式
❌ Error: [エラータイプ] - [エラーメッセージ]

Details: [詳細情報]

💡 Suggestion: [解決提案]

For help: antipattern --help
```

### よくあるエラーと解決方法

#### Claude CLI 関連エラー

```bash
# エラー例
❌ Error: Claude CLI execution failed
Details: Command 'claude' not found

# 解決方法
pip install claude-cli
claude auth login
```

#### 設定ファイルエラー

```bash
# エラー例
❌ Error: Configuration file error
Details: Invalid YAML syntax in .antipattern/config.yaml

# 解決方法
antipattern config validate .antipattern/config.yaml
```

## 📊 パフォーマンス特性

### コマンド別の実行時間目安

| コマンド | 小規模プロジェクト | 中規模プロジェクト | 大規模プロジェクト |
|---------|------------------|------------------|------------------|
| `init` | < 1秒 | < 1秒 | < 1秒 |
| `check`（単一ファイル） | 5-15秒 | 5-15秒 | 5-15秒 |
| `check`（ディレクトリ） | 1-5分 | 5-15分 | 15-45分 |
| `cache stats` | < 1秒 | < 1秒 | 1-2秒 |
| `cache clear` | 1-2秒 | 2-5秒 | 5-10秒 |

### メモリ使用量目安

| コマンド | 最小メモリ | 推奨メモリ | 大規模時 |
|---------|-----------|-----------|----------|
| `check` | 256MB | 1GB | 2GB |
| `cache` | 64MB | 128MB | 256MB |
| `init` | 32MB | 64MB | 64MB |

## 🔗 参考情報

- [設定ガイド](../user-guide/configuration.md): 詳細な設定方法
- [使用方法ガイド](../user-guide/usage.md): 実践的な使用パターン
- [出力フォーマット](output-formats.md): JSON出力の詳細仕様
- [トラブルシューティング](../user-guide/troubleshooting.md): 問題解決方法

---

**📚 コマンドリファレンス完了！** 実際の使用方法は [使用方法ガイド](../user-guide/usage.md) をご確認ください。