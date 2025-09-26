# クイックスタートガイド

**15分でAntipattern Guardを使いはじめよう**

このガイドでは、Antipattern Guardをインストールしてから初回分析まで、段階的に説明します。15分程度で基本的な使い方を習得できます。

## 📋 前提条件

開始する前に、以下がインストールされていることを確認してください：

- **Python 3.12以降**
- **uv パッケージマネージャー** ([インストール方法](https://docs.astral.sh/uv/getting-started/installation/))
- **Claude CLI** ([インストール方法](https://claude.ai/cli))

```bash
# バージョン確認
python --version  # Python 3.12以降
uv --version      # uvが利用可能
claude --version  # Claude CLIが利用可能
```

## ⚡ Step 1: インストール (2分)

uvパッケージマネージャーを使用してAntipattern Guardをインストールします：

```bash
# 新しいプロジェクトの場合
cd your-project-directory
uv init  # uvプロジェクト初期化（既存プロジェクトでは不要）

# Antipattern Guardをインストール
uv add antipattern-guard

# インストール確認
uv run antipattern --version
```

:::{admonition} 💡 既存プロジェクトへの追加
:class: tip

既存のPythonプロジェクトに追加する場合：
```bash
cd existing-project
uv add antipattern-guard
```
:::

## 🏗️ Step 2: プロジェクト初期化 (3分)

プロジェクトにAntipattern Guard設定を初期化します：

```bash
# 統合設計での推奨初期化（v0.0.2+）
uv run antipattern init --with-samples --max-workers 4 --model sonnet

# 基本初期化
uv run antipattern init

# サンプルルール付きで初期化
uv run antipattern init --with-samples

# プロンプトファイル付きで初期化
uv run antipattern init --with-samples --with-prompts

# 出力例
📁 Creating .antipattern directory structure...
✅ Created .antipattern directory structure
✅ Generated config.yaml with default settings
📝 Creating sample rules...
✅ Created sample rules in .antipattern/rules/
📝 Updating .gitignore...
✅ Added .antipattern to .gitignore

✅ Initialization complete! Run 'antipattern check --help' to get started.
```

生成される構造：

```
.antipattern/
├── config.yaml              # 統合設定ファイル（execution, models, rules, output, cache）
├── rules/                   # アンチパターンルール
│   └── dry_violation.md    # サンプルルール（DRY原則違反検出）
├── prompts/                 # プロンプトファイル（--with-prompts時）
│   ├── system.md           # システムプロンプト
│   ├── detection.md        # 検出プロンプト
│   └── compression.md      # 圧縮プロンプト
├── cache/                  # キャッシュ（自動生成）
│   ├── analysis/           # 分析結果キャッシュ
│   └── rules/              # ルールキャッシュ
├── results/                # 結果保存先（自動生成）
└── logs/                   # ログ（自動生成）
```

## 📝 Step 3: サンプルコードの準備 (2分)

分析対象となるサンプルコードを作成します：

```python
# sample.py
def get_user_data(user_id):
    """ユーザーデータを取得する関数"""

    # アンチパターン1: デフォルト値でエラーを隠蔽
    user_data = fetch_from_db(user_id)
    return user_data if user_data else {"name": "Unknown", "age": 0}

def calculate_price(items):
    """価格計算"""

    # アンチパターン2: ハードコードされた値
    tax_rate = 0.1  # 税率は設定から取得すべき

    total = sum(item.get("price", 0) for item in items)  # デフォルト値使用
    return total * (1 + tax_rate)

def fetch_from_db(user_id):
    """データベースからの取得（模擬）"""
    # 実際のDB処理をシミュレート
    if user_id == "test":
        return {"name": "Test User", "age": 25}
    return None  # データが見つからない場合
```

## 🔍 Step 4: 初回分析の実行 (5分)

準備ができたら、初回分析を実行します：

```bash
# 設定確認（統合設計）- 実際の分析前に推奨
uv run antipattern check sample.py --rules .antipattern/rules/dry_violation.md --dry-run

# 単一ファイル分析
uv run antipattern check sample.py --rules .antipattern/rules/dry_violation.md

# ディレクトリ全体を分析（config.yamlの設定を使用）
uv run antipattern check src/ --rules .antipattern/rules/dry_violation.md --recursive

# モデルを指定（config.yamlのデフォルトを上書き）
uv run antipattern check sample.py --rules .antipattern/rules/dry_violation.md --model haiku
```

### 分析結果の例

```
╭─ Antipattern Analysis Report ──────────────────────╮
│ 📁 File: sample.py                                  │
│ ⚡ Model: sonnet (14.2s)                           │
│ 🔍 Found 3 violations                              │
╰─────────────────────────────────────────────────────╯

❌ HIGH: Fallback to Default Value [Line 6]
   └─ return user_data if user_data else {"name": "Unknown", "age": 0}
   💡 Suggestion: 明示的な例外を発生させるか、Noneを返して呼び出し元で処理

⚠️  MEDIUM: Hardcoded Configuration [Line 12]
   └─ tax_rate = 0.1
   💡 Suggestion: 設定ファイルまたは環境変数から取得

⚠️  MEDIUM: Silent Default in Dictionary Access [Line 15]
   └─ item.get("price", 0)
   💡 Suggestion: KeyErrorで問題を明確化するか、バリデーションを追加

📊 Summary: 3 violations (1 high, 2 medium, 0 low)
✅ Results saved to: .antipattern/results/2025-09-25/14-30-00_analysis.json
```

## 📄 Step 5: 結果の確認 (3分)

### Rich出力（コンソール表示）

デフォルトでは美しいRich形式でコンソールに結果が表示されます。色分けされた出力で問題を即座に把握できます。

### JSON出力（自動保存）

分析結果は自動的にJSONファイルとして保存されます：

```bash
# 保存されたJSONファイルを確認
ls .antipattern/results/
cat .antipattern/results/$(date +%Y-%m-%d)/$(ls .antipattern/results/$(date +%Y-%m-%d) | head -1)

# 統合設計: 設定ファイルで出力先を制御
# config.yaml の output.default_dir 設定を確認
grep -A 5 "output:" .antipattern/config.yaml
```

JSON形式：

```json
{
  "version": "0.0.2",
  "timestamp": "2025-09-25T14:30:00Z",
  "analysis": {
    "file_path": "sample.py",
    "analysis_time": 14.2,
    "model_used": "sonnet",
    "cache_hit": false
  },
  "violations": [
    {
      "rule_id": "fallback-defaults",
      "severity": "high",
      "line": 6,
      "message": "デフォルト値によるエラー隠蔽",
      "code_snippet": "return user_data if user_data else {\"name\": \"Unknown\", \"age\": 0}",
      "suggestion": "明示的な例外を発生させるか、Noneを返して呼び出し元で処理"
    }
  ],
  "summary": {
    "total_violations": 3,
    "by_severity": {"high": 1, "medium": 2, "low": 0}
  }
}
```

## 🎛️ 基本的なカスタマイズ（統合設計 v0.0.2+）

**統合設計の特徴**:
- 全設定は `.antipattern/config.yaml` で一元管理
- CLI引数は設定ファイルの値を上書き可能
- 環境変数への依存は完全廃止

生成された `config.yaml` の例：
```yaml
version: "0.0.2"

# 実行設定（必須）
execution:
  max_workers: 4  # 最大並列ワーカー数
  timeout: 60     # タイムアウト（秒）

# モデル設定（必須）
models:
  valid: ['haiku', 'sonnet', 'opus']
  default: sonnet  # デフォルトモデル

# ルール・出力・キャッシュ設定...
```

### モデルの選択

用途に応じてClaudeモデルを選択できます：

```bash
# 統合設計: モデルは config.yaml で設定し、CLIで上書き可能

# config.yamlのデフォルトモデルを使用
uv run antipattern check sample.py --rules .antipattern/rules/dry_violation.md

# 高速・低コスト（CLIで上書き）
uv run antipattern check sample.py --rules .antipattern/rules/dry_violation.md --model haiku

# 高精度・高コスト（CLIで上書き）
uv run antipattern check sample.py --rules .antipattern/rules/dry_violation.md --model opus

# config.yamlのモデル設定を確認
grep -A 5 "models:" .antipattern/config.yaml
```

### 出力形式の制御

```bash
# 統合設計: 出力制御は config.yaml と CLI オプションで管理

# JSON保存のみ（CI/CD用）
uv run antipattern check sample.py --rules .antipattern/rules/dry_violation.md --json-only

# Rich表示のみ（ファイル保存なし）
uv run antipattern check sample.py --rules .antipattern/rules/dry_violation.md --no-save

# カスタム出力ファイル
uv run antipattern check sample.py --rules .antipattern/rules/dry_violation.md --output my-report.json

# config.yamlの出力設定を確認
grep -A 5 "output:" .antipattern/config.yaml
```

## ✅ 次のステップ

クイックスタートが完了しました！次は以下を参照してください：

1. **[インストールガイド](installation)**: 詳細なインストール方法
2. **[設定ガイド](configuration)**: config.yamlの詳細設定
3. **[使用方法](usage)**: 高度な使用方法とベストプラクティス
4. **[実例集](examples)**: 実際のプロジェクトでの活用例

## 🆘 トラブルシューティング

よくある問題と解決方法：

### Claude CLIが見つからない

```bash
# Claude CLIのインストール確認
claude --version

# インストールされていない場合
pip install claude-cli
claude auth login
```

### uvコマンドが見つからない

```bash
# uvのインストール
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc  # またはターミナル再起動
```

### アンチパターンが検出されない

1. ルールファイルが正しく配置されているか確認：
   ```bash
   ls -la .antipattern/rules/
   ```

2. サンプルルールを使用：
   ```bash
   uv run antipattern init --with-samples --force
   ```

その他の問題は [トラブルシューティングガイド](troubleshooting) をご確認ください。

---

**🎉 おめでとうございます！** Antipattern Guardの基本的な使用方法を習得しました。これで日常の開発でコード品質向上に活用できます。