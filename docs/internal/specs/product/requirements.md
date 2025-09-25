# 機能要件仕様書

## 要件概要

本仕様書では、antipattern-guard の機能要件を定義します。Claude CLI基盤により、AI処理パイプラインでの使用に最適化された機能を提供します。

## 機能分類と優先度

### MoSCoW優先度分類
- **Must Have (M)**: リリース必須機能
- **Should Have (S)**: 重要だが延期可能
- **Could Have (C)**: あると良い機能
- **Won't Have (W)**: 今回は実装しない

## コア機能 (Must Have)

### F001: プロジェクト初期化機能

**概要**: .antipatternディレクトリと初期設定の生成

**詳細要件**:
- **コマンド**: `antipattern init`
- **ディレクトリ生成**: `.antipattern`以下の必要な構造を作成
- **設定生成**: デフォルト`config.yaml`の作成
- **サンプル配置**: `--with-samples`でサンプルルール配置
- **.gitignore更新**: キャッシュ・結果ディレクトリを自動追加

**受け入れ条件**:
```bash
# 初期化実行
antipattern init

# 期待される結果
✅ .antipattern/config.yaml 作成
✅ .antipattern/rules/ ディレクトリ作成
✅ .antipattern/cache/, results/, logs/ 作成
✅ .gitignoreに.antipattern/の適切なエントリ追加

# 再実行時（既存がある場合）
antipattern init
⚠️ .antipattern already exists. Use --force to overwrite.

# 強制上書き
antipattern init --force
✅ Overwriting existing configuration...
```

### F002: 単一ファイル分析機能

**概要**: 指定されたファイルをアンチパターン検出する基本機能

**詳細要件**:
- **入力**: ファイルパス、ルールファイル
- **処理**: Claude CLI経由での分析実行
- **出力**: JSON形式の検出結果
- **制約**: ファイルサイズ上限100KB（Claude CLI制限）

**受け入れ条件**:
```bash
# 基本実行
antipattern check myfile.py --rules rules.md

# 実行時間：15秒以内
# 出力形式：標準JSON schema準拠
# エラーハンドリング：適切なエラーメッセージ
```

**出力例**:
```json
{
  "file_path": "myfile.py",
  "analysis_time": 14.2,
  "model_used": "sonnet",
  "violations": [
    {
      "rule_id": "fallback-defaults",
      "severity": "medium",
      "line": 42,
      "column": 10,
      "message": "デフォルト値によるエラー隠蔽",
      "code_snippet": "return data.get(key, 0)",
      "suggestion": "KeyErrorを発生させるか明示的な処理を行う"
    }
  ],
  "summary": {
    "total_violations": 1,
    "by_severity": {"critical": 0, "high": 0, "medium": 1, "low": 0}
  }
}
```

### F003: 複数ファイル分析機能

**概要**: ディレクトリ内の複数ファイルを一括分析

**詳細要件**:
- **入力**: ディレクトリパス、ファイル拡張子フィルタ
- **処理**: 並列分析による処理
- **出力**: ファイル別結果の配列
- **制約**: 最大1000ファイル、メモリ使用量1GB以内

**受け入れ条件**:
```bash
# ディレクトリ分析
antipattern check src/ --rules rules.md --recursive

# Python拡張子のみ
antipattern check src/ --rules rules.md --include "*.py"

# 処理時間：100ファイルで25分以内
# 並列度：CPU数に応じて自動調整
```

### F004: 継承機能 - アンチパターンルール処理（圧縮・キャッシュ）

**概要**: 既存プロジェクトから移植するルールファイル処理機能

**詳細要件**:
- **ルール読み込み**: Markdown/YAML形式対応
- **ルール圧縮**: トークン数91%削減の既存圧縮アルゴリズム
- **キャッシュ管理**: ハッシュベースのキャッシュ
- **有効性管理**: ファイル変更時の自動無効化

**受け入れ条件**:
```bash
# 複数ルールファイル
antipattern check myfile.py --rules rule1.md rule2.md rule3.md

# 圧縮効果：元サイズの9%以下に圧縮
# キャッシュヒット：90%以上で1秒以内応答
```

### F005: Rich出力とJSON保存の統合

**概要**: デフォルトでJSON保存とRich表示を同時実行

**詳細要件**:
- **デフォルト動作**: JSON自動保存 + Rich形式表示
- **JSON保存先**: `.antipattern/results/YYYY-MM-DD/HH-MM-SS_analysis.json`
- **Rich出力**: 色付き、アイコン付きの美しいコンソール出力
- **出力オプション**:
  - デフォルト: JSON保存 + Rich表示
  - `--json-only`: JSON保存のみ（CI/CD用）
  - `--no-save`: Rich表示のみ（ファイル保存なし）

**Rich出力例**:
```
╭─ Antipattern Analysis Report ──────────────────────╮
│ 📁 File: myfile.py                                  │
│ ⚡ Model: haiku (14.2s)                            │
│ 🔍 Found 2 violations                              │
╰─────────────────────────────────────────────────────╯

❌ CRITICAL: Fallback to Default [Line 42]
   └─ return data.get(key, 0)
   💡 Suggestion: KeyErrorを発生させる

📊 Summary: 2 violations (1 critical, 1 medium)
✅ Results saved to: .antipattern/results/2025-09-25/14-30-00_analysis.json
```

**受け入れ条件**:
```bash
# デフォルト（JSON保存 + Rich表示）
antipattern check myfile.py --rules rules.md
# → .antipattern/results/に保存 + Rich出力

# JSON保存のみ（CI/CD用）
antipattern check myfile.py --rules rules.md --json-only
# → JSON保存のみ、Rich出力なし

# Rich表示のみ
antipattern check myfile.py --rules rules.md --no-save
# → ファイル保存なし、Rich出力のみ
```

### F006: 継承機能 - 型安全CLI（typer）

**概要**: typerライブラリによる堅牢なCLIインターフェース

**詳細要件**:
- **型安全性**: 全オプションの型定義
- **自動バリデーション**: 入力値の事前検証
- **ヘルプ生成**: 自動的なヘルプ表示
- **補完機能**: シェル補完対応

**受け入れ条件**:
```bash
# ヘルプ表示
antipattern --help
antipattern check --help

# 型エラー検出
antipattern check myfile.py --timeout invalid
# → "Error: Invalid value for '--timeout': invalid is not a valid float"

# 必須パラメータ検証
antipattern check
# → "Error: Missing argument 'PATH'"
```

## 新規機能 (Must Have)

### F007: プロンプトカスタマイズ機能

**概要**: 分析プロンプトの柔軟なカスタマイズ

**詳細要件**:

#### F007-1: プロンプトファイル管理

`.antipattern/prompts/`ディレクトリでプロンプトを管理:

```
.antipattern/prompts/
├── system.md       # システムプロンプト
├── detection.md    # アンチパターン検出指示
└── compression.md  # ルール圧縮指示
```

**プロンプトファイル例** (detection.md):
```markdown
以下のコードを分析し、アンチパターンを検出してください。

ファイル: {file_name}
言語: {language}

適用ルール:
{rules}

コード:
```{language}
{content}
```

JSONフォーマットで結果を返してください。
```

**優先順位**:
1. CLIオプション (`--system-prompt`)
2. `.antipattern/prompts/`内のファイル
3. config.yamlの設定
4. デフォルト値

#### F007-2: システムプロンプト設定
```bash
# コマンドライン指定
antipattern check myfile.py --rules rules.md --system-prompt "あなたは金融システムの専門家です"

# ファイルから読み込み
antipattern check myfile.py --rules rules.md --system-prompt-file system.txt

# 設定ファイル指定
# ~/.antipattern/config.yaml
system_prompt: "あなたはセキュリティ専門家です"
```

#### F007-3: プロンプトテンプレート
```bash
# カスタムテンプレート使用
antipattern check myfile.py --rules rules.md --template security-focused

# テンプレート変数
# template: "分析対象: {file_name}\nコード: {content}\nルール: {rules}"
```

#### F007-4: プロンプトファイル自動生成
```bash
# デフォルトプロンプトファイルを生成
antipattern init --with-prompts

# 生成されるファイル:
# .antipattern/prompts/system.md
# .antipattern/prompts/detection.md
# .antipattern/prompts/compression.md
```

**受け入れ条件**:
- プロンプトファイルが正しく読み込まれる
- テンプレート変数が適切に置換される
- 優先順位が正しく動作する
- Gitでプロンプトの変更履歴を追跡できる

### F008: モデル選択機能

**概要**: 用途に応じたClaudeモデルの選択

**詳細要件**:

#### F008-1: 対応モデル
- **haiku**: 低コスト（`claude-3-5-haiku-20241022`）
- **sonnet**: バランス重視（`claude-sonnet-4-20250514`）
- **opus**: 高精度・高コスト（`claude-opus-4-1-20250805`）

**デフォルト動作**: `--model`オプション省略時は**Claude CLIのデフォルト**を使用
**注意**: Pro プランではOpusモデルは利用できません。

**推奨**: エイリアス（haiku/sonnet/opus）使用により、将来のモデル更新に自動対応

#### F008-2: モデル別最適化
```python
# モデル別設定例
model_configs = {
    "haiku": {
        "timeout": 30,
        "max_tokens": 1000,
        "temperature": 0.1
    },
    "sonnet": {
        "timeout": 60,
        "max_tokens": 2000,
        "temperature": 0.0
    },
    "opus": {
        "timeout": 120,
        "max_tokens": 4000,
        "temperature": 0.0
    }
}
```

**受け入れ条件**:
```bash
# デフォルト動作（推奨）- Claude CLIのデフォルトモデル使用
antipattern check myfile.py --rules rules.md

# 明示的なモデル指定
antipattern check myfile.py --rules rules.md --model haiku
antipattern check myfile.py --rules rules.md --model sonnet
antipattern check myfile.py --rules rules.md --model opus

# パフォーマンス要件
# デフォルト: Claude CLIに依存（現在はOpus相当）
# haiku: 10秒以内、コスト最小
# sonnet: 15秒以内、精度・速度バランス
# opus: 30秒以内、最高精度
```

## 運用機能 (Should Have)

### F009: 設定管理機能

**概要**: 設定ファイルによるデフォルト値管理

**詳細要件**:
- **設定ファイル場所**: `~/.antipattern/config.yaml`、`.antipattern/config.yaml`
- **優先度**: CLI > 環境変数 > プロジェクト設定 > ユーザー設定 > デフォルト
- **設定項目**: モデル、システムプロンプト、出力形式、キャッシュ設定、ルールパス

### F010: キャッシュ管理機能

**概要**: 分析結果の永続化と管理

**詳細要件**:
- **キャッシュ場所**: `.antipattern/cache/`
- **キャッシュキー**: ファイルハッシュ + ルールハッシュ
- **TTL管理**: 設定可能な生存時間
- **手動操作**: キャッシュクリア、統計表示

```bash
# キャッシュ管理コマンド
antipattern cache clear        # キャッシュクリア
antipattern cache stats        # キャッシュ統計
antipattern cache prune --days 7  # 7日前のキャッシュ削除
```

### F011: .antipatternディレクトリ管理機能

**概要**: プロジェクトローカルな設定・データ管理

**詳細要件**:
- **自動初期化**: 初回実行時に必要なディレクトリ構造を自動生成
- **ルール配置**: `.antipattern/rules/`にプロジェクト固有ルール配置
- **結果自動保存**: デフォルトで`.antipattern/results/`に分析結果を保存
- **ログ管理**: `.antipattern/logs/`にデバッグログを日付別管理
- **エラーログ**: エラー時に`.antipattern/logs/`へ診断情報保存

**ディレクトリ構造**:
```
.antipattern/
├── config.yaml          # プロジェクト設定
├── rules/               # カスタムルール
├── cache/               # キャッシュデータ
│   ├── rules/          # ルール圧縮レポート
│   └── analysis/       # 分析結果キャッシュ
├── results/            # 分析結果（デフォルト保存先）
│   └── YYYY-MM-DD/     # 日付別整理
└── logs/               # デバッグログ・エラー情報
    └── YYYY-MM-DD/
```

**受け入れ条件**:
```bash
# 初回実行時に.antipatternディレクトリ自動作成
antipattern check src/ --rules .antipattern/rules/*.md

# デフォルトで結果を自動保存（.antipattern/results/）
antipattern check src/ --rules rules.md
# → .antipattern/results/2025-09-25/14-30-00_analysis.json に保存

# 保存しない場合は明示的にオプション指定
antipattern check src/ --rules rules.md --no-save
```

## 非機能要件

### NFR001: パフォーマンス要件
- **単一ファイル分析**: 15秒以内
- **100ファイル分析**: 25分以内
- **キャッシュヒット**: 1秒以内応答
- **メモリ使用量**: 1GB以内

### NFR002: 可用性要件
- **エラー処理**: 適切なエラーメッセージと終了コード
- **中断対応**: Ctrl+Cでの適切な終了
- **リソース制限**: メモリ・ファイル制限の適切な処理

### NFR003: 拡張性要件
- **新ルール追加**: プラグインなしでルール追加可能
- **新モデル対応**: 設定変更のみでモデル追加可能
- **出力形式拡張**: 新しい出力形式の追加容易性

## 受け入れ基準

全体的な受け入れ基準：

1. **機能動作**: すべてのMust Have機能が仕様通り動作
2. **パフォーマンス**: 非機能要件を満たす
3. **エラー処理**: 適切なエラーハンドリング
4. **ドキュメント**: 使用方法の文書化完了
5. **テスト**: 単体・統合テストでカバレッジ90%以上