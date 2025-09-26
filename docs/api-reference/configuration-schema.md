# 設定スキーマリファレンス

**Antipattern Guard 実装準拠の設定ファイル完全仕様**

この文書では、Antipattern Guard v0.0.2の統合設計による設定ファイル（`.antipattern/config.yaml`）の**完全スキーマ仕様**を説明します。

## 📋 設定ファイル概要

### 実際のファイル構造
```
.antipattern/
├── config.yaml          # メイン設定ファイル（ProjectConfig）
├── rules/               # ルールファイル格納
│   ├── *.md            # Markdown形式のルールファイル
│   └── *.yaml          # YAML形式のルールファイル
├── cache/              # キャッシュディレクトリ
├── results/            # 分析結果保存先
└── prompts/           # カスタムプロンプト格納（オプション）
    ├── system.md
    ├── detection.md
    └── compression.md
```

### 設定の優先順位（統合設計）
1. **コマンドライン引数** (最高優先)
2. **config.yaml設定**
3. **デフォルト値** (最低優先)

**統合設計**: v0.0.2以降、環境変数への依存は完全に廃止され、config.yaml中心の一元管理となりました。

## 🔧 完全スキーマ定義

### ルートレベル設定（ProjectConfig）

```yaml
# ===== 統合設計による完全設定スキーマ（v0.0.2+） =====

# バージョン情報（必須）
version: "0.0.2"

# 実行設定（必須）
execution:
  max_workers: 4  # 最大並列ワーカー数（1-16）
  timeout: 60     # タイムアウト（秒、>0）

# モデル設定（必須）
models:
  valid: ['haiku', 'sonnet', 'opus']  # 有効なモデルリスト（最低1つ）
  default: sonnet                      # デフォルトモデル（validに含まれる必要）

# ルール設定（デフォルト値あり）
rules:
  sources:
    - ".antipattern/rules/*.md"
    - ".antipattern/rules/*.yaml"
    - ".claude/antipatterns"
  auto_discover: true

# 出力設定（デフォルト値あり）
output:
  format: "json"              # "json" | "yaml"
  auto_save: true
  rich_display: true
  default_dir: ".antipattern/results"

# キャッシュ設定（デフォルト値あり）
cache:
  enabled: true
  ttl: 3600                   # TTL（秒）
  directory: ".antipattern/cache"

# プロンプト設定（オプション、--with-prompts時のみ）
prompts:
  system: "prompts/system.md"
  detection: "prompts/detection.md"
  compression: "prompts/compression.md"

# レガシーモデル設定（オプション、後方互換性）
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

# レガシー互換（オプション）
model: null  # models.defaultで置き換え推奨
```

## 📝 設定項目詳細（統合設計）

### 1. version（必須）
- **型**: `string`
- **デフォルト値**: `"0.0.2"`（自動設定）
- **説明**: Antipattern Guardのバージョン情報
- **制約**: 通常は変更不要

### 2. execution（必須）
- **型**: `ExecutionConfig`
- **説明**: 実行時のパフォーマンス設定

#### execution.max_workers
- **型**: `int | null`
- **範囲**: 1-16
- **デフォルト値**: `null`（ディレクトリ分析時はCLI指定必須）
- **説明**: 最大並列ワーカー数

#### execution.timeout
- **型**: `int`
- **範囲**: >0
- **デフォルト値**: `60`
- **説明**: 分析タイムアウト（秒）

### 3. models（必須）
- **型**: `ModelsConfig`
- **説明**: Claudeモデルの管理設定

#### models.valid
- **型**: `List[str]`
- **制約**: 最低1つのモデルが必要
- **デフォルト値**: `["haiku", "sonnet", "opus"]`
- **説明**: 使用可能なモデルリスト

#### models.default
- **型**: `str | null`
- **制約**: validリストに含まれる必要
- **デフォルト値**: `null`（CLIデフォルトを使用）
- **説明**: デフォルトモデル

### 4. prompts（オプション）
カスタムプロンプトファイルの設定。

#### prompts.system
- **型**: `string`
- **デフォルト値**: `"prompts/system.md"`
- **説明**: システムプロンプトファイルパス

#### prompts.detection
- **型**: `string`
- **デフォルト値**: `"prompts/detection.md"`
- **説明**: アンチパターン検出指示ファイル

#### prompts.compression
- **型**: `string`
- **デフォルト値**: `"prompts/compression.md"`
- **説明**: ルール圧縮指示ファイル

### 4. rules（必須）
アンチパターンルールの設定。

#### rules.sources
- **型**: `string[]`
- **デフォルト値**:
  ```yaml
  - ".antipattern/rules/*.md"
  - ".antipattern/rules/*.yaml"
  - ".claude/antipatterns"
  ```
- **説明**: ルールファイル検索パス

#### rules.auto_discover
- **型**: `boolean`
- **デフォルト値**: `true`
- **説明**: ルールファイル自動発見機能

### 5. output（必須）
分析結果出力の設定。

#### output.format
- **型**: `string`
- **デフォルト値**: `"json"`
- **許可値**: `"json"`, `"yaml"`
- **説明**: 出力ファイル形式

#### output.auto_save
- **型**: `boolean`
- **デフォルト値**: `true`
- **説明**: 分析結果の自動保存

#### output.rich_display
- **型**: `boolean`
- **デフォルト値**: `true`
- **説明**: Rich形式のコンソール表示

#### output.default_dir
- **型**: `string`
- **デフォルト値**: `".antipattern/results"`
- **説明**: デフォルト出力先ディレクトリ

### 6. cache（必須）
キャッシュシステムの設定。

#### cache.enabled
- **型**: `boolean`
- **デフォルト値**: `true`
- **説明**: キャッシュ機能の有効/無効

#### cache.ttl
- **型**: `integer`
- **デフォルト値**: `3600`
- **制約**: `> 0`
- **説明**: キャッシュの生存時間（秒）

#### cache.directory
- **型**: `string`
- **デフォルト値**: `".antipattern/cache"`
- **説明**: キャッシュファイル保存ディレクトリ

### 7. models（オプション）
モデル別の詳細設定。

#### models.haiku
- **型**: `object`
- **デフォルト値**: `{"timeout": 30, "max_tokens": 1000}`

#### models.sonnet
- **型**: `object`
- **デフォルト値**: `{"timeout": 60, "max_tokens": 2000}`

#### models.opus
- **型**: `object`
- **デフォルト値**: `{"timeout": 120, "max_tokens": 4000}`

## 🛠️ 設定ファイル生成

### 標準設定ファイルの作成
```bash
# 基本設定のみ
uv run antipattern init

# プロンプトファイルも含める
uv run antipattern init --with-prompts
```

### 生成される標準config.yaml
```yaml
version: "0.0.2"
rules:
  sources:
    - ".antipattern/rules/*.md"
    - ".antipattern/rules/*.yaml"
    - ".claude/antipatterns"
  auto_discover: true
output:
  format: json
  auto_save: true
  rich_display: true
  default_dir: .antipattern/results
cache:
  enabled: true
  ttl: 3600
  directory: .antipattern/cache
```

## ⚠️ 重要な注意事項

### 現バージョンの制限
1. **環境変数未対応**: `ANTIPATTERN_*` 環境変数は未実装
2. **CLI統合**: 多くの設定はCLIオプションで上書き可能
3. **バリデーション**: 不正な値は起動時にエラーとなります

### デフォルト値の活用
多くの設定項目はデフォルト値が最適化されているため、最小限の設定で運用可能です：

```yaml
# 最小設定例
version: "0.0.2"
```

### バージョン互換性
- **現在**: v0.0.2 （開発段階）
- **設定形式**: 今後のバージョンアップで変更の可能性あり
- **推奨**: デフォルト値を活用し、必要最小限の設定変更

## 🔍 設定検証

設定ファイルの有効性は以下で確認できます：

```bash
# 設定確認（dry-run）
uv run antipattern check <path> --rules <rules> --dry-run

# デバッグモード
uv run antipattern check <path> --rules <rules> --debug
```

---

この設定スキーマは v0.0.2 の実装に完全準拠しています。将来のバージョンでは追加機能に伴い拡張される可能性があります。