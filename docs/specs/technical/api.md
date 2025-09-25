# CLI API仕様書

## CLI インターフェース仕様

antipattern-guard のCLI API仕様を定義します。typerベースの型安全なインターフェースにより、堅牢性と使いやすさを両立します。

## コマンド構造

### メインコマンド

```bash
antipattern [GLOBAL_OPTIONS] COMMAND [COMMAND_OPTIONS] [ARGUMENTS]
```

### グローバルオプション

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--version` | - | - | バージョン情報を表示 |
| `--help` | - | - | ヘルプを表示 |
| `--config` | Path | `~/.antipattern/config.yaml` | 設定ファイルパス |
| `--verbose` / `-v` | bool | False | 詳細ログ出力 |
| `--quiet` / `-q` | bool | False | 最小出力モード |

## コマンド一覧

### 1. `check` - ファイル分析コマンド

**概要**: ファイルまたはディレクトリのアンチパターン分析

**使用法**:
```bash
antipattern check [OPTIONS] PATH
```

**引数**:

| 引数 | 型 | 必須 | 説明 |
|-----|---|------|------|
| `PATH` | Path | ✓ | 分析対象ファイル/ディレクトリ |

**オプション**:

#### 基本オプション

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--rules` / `-r` | List[Path] | 必須 | ルールファイル（複数指定可）|
| `--recursive` | bool | True | ディレクトリの再帰的検索 |
| `--include` | List[str] | `["*.py"]` | 対象ファイルパターン |
| `--exclude` | List[str] | `[]` | 除外ファイルパターン |

#### 出力オプション

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--output` / `-o` | Path | `.antipattern/results/` | 出力ファイル/ディレクトリ |
| `--no-save` | bool | False | ファイル保存せずRich出力のみ |
| `--json-only` | bool | False | JSON保存のみ（Rich出力なし）|

#### AI・モデルオプション

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--model` / `-m` | str | None | Claudeモデル選択（省略時はClaude CLIデフォルト） |
| `--system-prompt` | str | None | システムプロンプト |
| `--system-prompt-file` | Path | None | システムプロンプトファイル |
| `--template` | str | `"default"` | プロンプトテンプレート |

#### パフォーマンスオプション

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--timeout` / `-t` | float | 60.0 | 分析タイムアウト（秒） |
| `--max-workers` | int | CPU数 | 最大並列数 |
| `--cache` / `--no-cache` | bool | True | キャッシュ使用 |

#### デバッグオプション

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--debug` | bool | False | デバッグモード |
| `--dry-run` | bool | False | 実行せずに設定を表示 |
| `--save-prompts` | Path | None | プロンプトを保存 |

### 出力動作

#### デフォルト動作

デフォルトでは以下の2つを同時に実行：
1. `.antipattern/results/YYYY-MM-DD/HH-MM-SS_analysis.json`にJSON保存
2. 標準出力にRichフォーマットで人間可読出力

#### Rich出力例

```
╭─ Antipattern Analysis Report ──────────────────────╮
│ 📁 File: myfile.py                                  │
│ ⚡ Model: haiku (14.2s)                            │
│ 🔍 Found 2 violations                              │
╰─────────────────────────────────────────────────────╯

❌ CRITICAL: Fallback to Default [Line 42]
   └─ return data.get(key, 0)  # デフォルト値でエラー隠蔽
   💡 Suggestion: KeyErrorを発生させるか明示的な処理を行う

⚠️  MEDIUM: Hardcoded Value [Line 55]
   └─ timeout = 30  # マジックナンバー
   💡 Suggestion: 設定ファイルまたは環境変数から取得

📊 Summary: 2 violations (1 critical, 1 medium)
✅ Analysis complete. Results saved to:
   .antipattern/results/2025-09-25/14-30-00_analysis.json
```

#### 出力オプションの使い分け

```bash
# デフォルト（JSON保存 + Rich出力）
antipattern check src/ --rules .antipattern/rules/*.md

# 指定ファイルに保存（JSON保存 + Rich出力）
antipattern check src/ --rules .antipattern/rules/*.md -o report.json

# JSON保存のみ（CI/CD用）
antipattern check src/ --rules .antipattern/rules/*.md --json-only

# Rich出力のみ（ファイル保存なし）
antipattern check src/ --rules .antipattern/rules/*.md --no-save
```

### 2. `init` - プロジェクト初期化コマンド

**概要**: .antipatternディレクトリとプロジェクト設定の初期化

**使用法**:
```bash
antipattern init [OPTIONS]
```

**オプション**:

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--interactive` / `-i` | bool | False | 対話式設定モード |
| `--with-samples` | bool | False | サンプルルールを含める |
| `--with-prompts` | bool | False | デフォルトプロンプトファイルを生成 |
| `--force` / `-f` | bool | False | 既存設定を上書き |
| `--migrate-from` | Path | None | 既存設定からマイグレーション |
| `--model` | str | None | デフォルトモデル設定（省略時はconfig.yamlにmodel記載なし） |
| `--no-gitignore` | bool | False | .gitignore更新をスキップ |

**動作内容**:

1. **ディレクトリ作成**:
   ```
   .antipattern/
   ├── config.yaml
   ├── rules/
   │   └── (sample_rules.md if --with-samples)
   ├── prompts/           # if --with-prompts
   │   ├── system.md
   │   ├── detection.md
   │   └── compression.md
   ├── cache/
   ├── results/
   └── logs/
   ```

2. **config.yaml生成**:
   ```yaml
   version: "0.0.2"
   # model設定なし = Claude CLIのデフォルト値を使用（推奨）
   # model: "sonnet"  # 明示的に指定したい場合のみ記載（haiku/sonnet/opus）

   # プロンプト設定 (--with-prompts時に追加)
   prompts:
     system: prompts/system.md      # システムプロンプト
     detection: prompts/detection.md # 検出指示
     compression: prompts/compression.md # 圧縮指示

   rules:
     sources:
       - ".antipattern/rules/*.md"
       - ".antipattern/rules/*.yaml"
     auto_discover: true
   output:
     format: "json"
     auto_save: true
   cache:
     enabled: true
     ttl: 3600
   ```

   **注意**: `model`フィールドを省略することで、Claude CLIのデフォルトモデルが使用されます。これにより、将来的にAnthropic側でデフォルトが変更された場合も自動的に追従します。

3. **.gitignore更新** (--no-gitignore以外):
   ```gitignore
   # Antipattern Guard
   .antipattern/
   ```

   **注意**: `.antipattern/config.yaml`と`.antipattern/rules/`はプロジェクト固有の設定なので、実際にはコミット対象にしたい場合があります。その場合は以下のような設定も可能です：
   ```gitignore
   # Antipattern Guard (キャッシュと結果のみ除外)
   .antipattern/cache/
   .antipattern/results/
   .antipattern/logs/

   # または、設定とルールのみ追跡
   .antipattern/*
   !.antipattern/config.yaml
   !.antipattern/rules/
   ```

**使用例**:
```bash
# 基本的な初期化
antipattern init

# 対話式でモデルや設定を選択
antipattern init --interactive

# サンプルルール付きで初期化
antipattern init --with-samples

# プロンプトファイルも生成
antipattern init --with-prompts

# 既存設定を上書き
antipattern init --force

# 出力例
✅ Created .antipattern directory structure
✅ Generated config.yaml with default settings
✅ Added .antipattern to .gitignore
✅ Initialization complete! Run 'antipattern check --help' to get started.
```

### 3. `cache` - キャッシュ管理コマンド

**概要**: 分析結果キャッシュの管理

**使用法**:
```bash
antipattern cache [SUBCOMMAND] [OPTIONS]
```

#### サブコマンド

##### `cache stats` - キャッシュ統計表示

```bash
antipattern cache stats [OPTIONS]
```

**オプション**:

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--json` | bool | False | JSON形式で統計出力 |

**出力例**:
```json
{
  "cache_dir": "/home/user/.antipattern/cache",
  "total_entries": 1250,
  "total_size": "45.2 MB",
  "hit_rate": 0.87,
  "oldest_entry": "2025-09-20T10:30:00Z",
  "newest_entry": "2025-09-25T11:45:00Z"
}
```

##### `cache clear` - キャッシュクリア

```bash
antipattern cache clear [OPTIONS]
```

**オプション**:

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--all` | bool | False | 全キャッシュクリア |
| `--older-than` | str | None | 指定期間より古いものをクリア |
| `--confirm` / `--no-confirm` | bool | True | 確認プロンプト表示 |

**使用例**:
```bash
# 7日前より古いキャッシュをクリア
antipattern cache clear --older-than 7d

# 全キャッシュをクリア（確認なし）
antipattern cache clear --all --no-confirm
```

##### `cache prune` - キャッシュ最適化

```bash
antipattern cache prune [OPTIONS]
```

**オプション**:

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--max-size` | str | `"1GB"` | 最大キャッシュサイズ |
| `--max-age` | str | `"30d"` | 最大保持期間 |

### 3. `config` - 設定管理コマンド

**概要**: 設定ファイルの管理

**使用法**:
```bash
antipattern config [SUBCOMMAND] [OPTIONS]
```

#### サブコマンド

##### `config show` - 現在の設定表示

```bash
antipattern config show [OPTIONS]
```

**オプション**:

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--json` | bool | False | JSON形式で出力 |
| `--effective` | bool | False | 実効設定（全優先度適用後）を表示 |

##### `config edit` - 設定編集

```bash
antipattern config edit [OPTIONS]
```

**オプション**:

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--editor` | str | `$EDITOR` | エディタ指定 |
| `--global` | bool | False | グローバル設定を編集 |

### 4. `rules` - ルール管理コマンド

**概要**: アンチパターンルールの管理

**使用法**:
```bash
antipattern rules [SUBCOMMAND] [OPTIONS]
```

#### サブコマンド

##### `rules validate` - ルール検証

```bash
antipattern rules validate [OPTIONS] RULE_FILES...
```

**引数**:

| 引数 | 型 | 必須 | 説明 |
|-----|---|------|------|
| `RULE_FILES` | List[Path] | ✓ | 検証対象ルールファイル |

**オプション**:

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--strict` | bool | False | 厳密モードで検証 |

##### `rules compress` - ルール圧縮テスト

```bash
antipattern rules compress [OPTIONS] RULE_FILES...
```

**オプション**:

| オプション | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `--output` / `-o` | Path | None | 圧縮結果出力ファイル |
| `--stats` | bool | False | 圧縮統計表示 |

## 型定義とバリデーション

### Path型バリデーション

```python
from typing import Annotated
import typer

# ファイル存在チェック付きPath
ExistingFile = Annotated[Path, typer.Argument(exists=True, file_okay=True, dir_okay=False)]

# ディレクトリ存在チェック付きPath
ExistingDir = Annotated[Path, typer.Argument(exists=True, file_okay=False, dir_okay=True)]

# ファイル/ディレクトリ両方OK
ExistingPath = Annotated[Path, typer.Argument(exists=True, file_okay=True, dir_okay=True)]
```

### モデル選択バリデーション

```python
from enum import Enum

class ClaudeModel(str, Enum):
    HAIKU = "haiku"
    SONNET = "sonnet"
    OPUS = "opus"

# 使用例
@app.command()
def check(
    model: Annotated[Optional[ClaudeModel], typer.Option()] = None
):
    pass
```

### 時間指定バリデーション

```python
def parse_duration(value: str) -> int:
    """期間文字列を秒数に変換 (例: "7d" -> 604800)"""
    if value.endswith('d'):
        return int(value[:-1]) * 24 * 3600
    elif value.endswith('h'):
        return int(value[:-1]) * 3600
    elif value.endswith('m'):
        return int(value[:-1]) * 60
    else:
        return int(value)  # 秒数として解釈
```

## 出力形式仕様

### JSON出力形式（デフォルト）

#### 単一ファイル分析結果

```json
{
  "version": "1.0.0",
  "timestamp": "2025-09-25T11:45:00Z",
  "analysis": {
    "file_path": "src/main.py",
    "file_size": 2048,
    "line_count": 85,
    "language": "python",
    "analysis_time": 14.2,
    "model_used": "haiku",
    "cache_hit": false
  },
  "rules": [
    {
      "rule_id": "fallback-defaults",
      "rule_file": "rules/fallback-to-defaults.md",
      "compressed": true,
      "compression_ratio": 0.09
    }
  ],
  "violations": [
    {
      "rule_id": "fallback-defaults",
      "severity": "medium",
      "line": 42,
      "column": 10,
      "message": "デフォルト値によるエラー隠蔽",
      "code_snippet": "return data.get(key, 0)",
      "suggestion": "KeyErrorを発生させるか明示的な処理を行う",
      "confidence": 0.85
    }
  ],
  "summary": {
    "total_violations": 1,
    "by_severity": {
      "critical": 0,
      "high": 0,
      "medium": 1,
      "low": 0
    },
    "by_rule": {
      "fallback-defaults": 1
    }
  }
}
```

#### 複数ファイル分析結果

```json
{
  "version": "1.0.0",
  "timestamp": "2025-09-25T11:45:00Z",
  "analysis": {
    "total_files": 25,
    "total_lines": 3420,
    "total_time": 187.5,
    "model_used": "haiku",
    "parallel_workers": 4,
    "cache_hits": 12,
    "cache_hit_rate": 0.48
  },
  "rules": [
    {
      "rule_id": "fallback-defaults",
      "rule_file": "rules/fallback-to-defaults.md"
    }
  ],
  "files": [
    {
      "file_path": "src/main.py",
      "violations": [...],
      "analysis_time": 14.2,
      "cache_hit": false
    },
    // ... 他のファイル
  ],
  "summary": {
    "total_violations": 15,
    "files_with_violations": 8,
    "by_severity": {
      "critical": 2,
      "high": 3,
      "medium": 7,
      "low": 3
    },
    "by_file": {
      "src/main.py": 3,
      "src/utils.py": 5,
      // ...
    }
  }
}
```

## エラー処理仕様

### エラー分類と終了コード

| 終了コード | 分類 | 説明 |
|-----------|------|------|
| 0 | 成功 | 正常終了 |
| 1 | 一般エラー | 予期しないエラー |
| 2 | CLI引数エラー | 不正なオプション・引数 |
| 3 | ファイルエラー | ファイル読み込み・書き込み失敗 |
| 4 | Claude CLIエラー | Claude CLI実行失敗 |
| 5 | 設定エラー | 設定ファイル・環境変数エラー |
| 6 | ルールエラー | ルールファイル形式・内容エラー |
| 7 | キャッシュエラー | キャッシュ操作失敗 |

### エラーメッセージ形式

#### JSON出力時のエラー

```json
{
  "error": {
    "code": 4,
    "type": "ClaudeCLIError",
    "message": "Claude CLI execution failed",
    "details": "Command 'claude' not found. Please install: pip install claude-cli",
    "suggestion": "Run: pip install claude-cli",
    "timestamp": "2025-09-25T11:45:00Z"
  }
}
```

#### 人間可読形式のエラー

```
❌ Error: Claude CLI execution failed

Details: Command 'claude' not found. Please install: pip install claude-cli

💡 Suggestion: Run: pip install claude-cli

For help: antipattern --help
```

## 設定ファイル連携

### 設定オプション優先順位

1. **CLI引数** （最高優先度）
2. **環境変数** (`ANTIPATTERN_*`)
3. **プロジェクト設定** (`./.antipattern/config.yaml`)
4. **ユーザー設定** (`~/.antipattern/config.yaml`)
5. **デフォルト値** （最低優先度）

### 環境変数マッピング

| CLI オプション | 環境変数 | 例 |
|---------------|----------|---|
| `--model` | `ANTIPATTERN_MODEL` | `ANTIPATTERN_MODEL=sonnet` |
| `--system-prompt` | `ANTIPATTERN_SYSTEM_PROMPT` | `ANTIPATTERN_SYSTEM_PROMPT="You are..."` |
| `--timeout` | `ANTIPATTERN_TIMEOUT` | `ANTIPATTERN_TIMEOUT=120` |
| `--cache/--no-cache` | `ANTIPATTERN_CACHE` | `ANTIPATTERN_CACHE=false` |

## CLI開発仕様

### typer実装パターン

```python
import typer
from typing import Annotated, List, Optional
from pathlib import Path
from enum import Enum

app = typer.Typer(
    name="antipattern",
    help="AI時代のアンチパターン検出システム",
    no_args_is_help=True,
    add_completion=False  # 初期版では無効
)

@app.command()
def check(
    path: Annotated[Path, typer.Argument(
        help="分析対象ファイル/ディレクトリ",
        exists=True,
        file_okay=True,
        dir_okay=True
    )],

    rules: Annotated[List[Path], typer.Option(
        "--rules", "-r",
        help="アンチパターンルールファイル",
        exists=True,
        file_okay=True,
        dir_okay=False
    )],

    model: Annotated[ClaudeModel, typer.Option(
        "--model", "-m",
        help="使用するClaudeモデル"
    )] = ClaudeModel.HAIKU,

    system_prompt: Annotated[Optional[str], typer.Option(
        "--system-prompt",
        help="カスタムシステムプロンプト"
    )] = None,

    json_output: Annotated[bool, typer.Option(
        "--json/--no-json",
        help="JSON形式で出力（デフォルト：有効）"
    )] = True,

    # ... 他のオプション
) -> None:
    """ファイル/ディレクトリのアンチパターン分析を実行"""

    # バリデーション
    if not rules:
        raise typer.BadParameter("At least one rule file is required")

    # 分析実行
    try:
        orchestrator = create_orchestrator(model, system_prompt)

        if path.is_file():
            result = orchestrator.analyze_file(path, rules)
        else:
            result = orchestrator.analyze_directory(path, rules)

        # 出力
        if json_output:
            typer.echo(result.json(indent=2, ensure_ascii=False))  # Pydantic自動JSON出力
        else:
            result.display_rich()  # Rich表示

    except Exception as e:
        handle_error(e)
        raise typer.Exit(1)
```

### バリデーション実装

```python
def validate_rules(rules: List[Path]) -> List[Path]:
    """ルールファイルの検証"""
    validated = []
    for rule_file in rules:
        if not rule_file.exists():
            raise typer.BadParameter(f"Rule file not found: {rule_file}")
        if not rule_file.suffix in ['.md', '.yaml', '.yml']:
            raise typer.BadParameter(f"Unsupported rule file format: {rule_file}")
        validated.append(rule_file)
    return validated

def validate_timeout(timeout: float) -> float:
    """タイムアウト値の検証"""
    if timeout <= 0 or timeout > 3600:
        raise typer.BadParameter("Timeout must be between 0 and 3600 seconds")
    return timeout
```

## 実装チェックリスト

- [ ] typer基本設定とコマンド構造
- [ ] 引数・オプションの型定義とバリデーション
- [ ] エラーハンドリングと終了コード
- [ ] JSON/人間可読形式出力
- [ ] 設定ファイル連携
- [ ] 環境変数サポート
- [ ] ヘルプメッセージの最適化
- [ ] キャッシュ管理コマンド
- [ ] 設定管理コマンド
- [ ] ルール管理コマンド

このAPI仕様により、使いやすく型安全なCLIインターフェースを提供し、AI処理パイプラインでの使用を最適化します。