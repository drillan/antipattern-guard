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
# 基本初期化
uv run antipattern init

# サンプルルール付きで初期化（推奨）
uv run antipattern init --with-samples

# 出力例
✅ Created .antipattern directory structure
✅ Generated config.yaml with default settings
✅ Created sample rules in .antipattern/rules/
✅ Added .antipattern to .gitignore
✅ Initialization complete!
```

生成される構造：

```
.antipattern/
├── config.yaml              # 基本設定
├── rules/                   # アンチパターンルール
│   └── sample-rules.md     # サンプルルール
├── cache/                  # キャッシュ（自動生成）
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
# 単一ファイル分析
uv run antipattern check sample.py --rules .antipattern/rules/*.md

# ディレクトリ全体を分析
uv run antipattern check src/ --rules .antipattern/rules/*.md --recursive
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
cat .antipattern/results/$(date +%Y-%m-%d)/$(ls .antipattern/results/$(date +%Y-%m-%d) | head -1)
```

JSON形式：

```json
{
  "version": "1.0.0",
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

## 🎛️ 基本的なカスタマイズ

### モデルの選択

用途に応じてClaudeモデルを選択できます：

```bash
# 高速・低コスト（推奨：初回試用時）
uv run antipattern check sample.py --rules .antipattern/rules/*.md --model haiku

# バランス型（推奨：通常使用）
uv run antipattern check sample.py --rules .antipattern/rules/*.md --model sonnet

# 高精度・高コスト
uv run antipattern check sample.py --rules .antipattern/rules/*.md --model opus
```

### 出力形式の制御

```bash
# JSON保存のみ（CI/CD用）
uv run antipattern check sample.py --rules .antipattern/rules/*.md --json-only

# Rich表示のみ（ファイル保存なし）
uv run antipattern check sample.py --rules .antipattern/rules/*.md --no-save

# カスタム出力ファイル
uv run antipattern check sample.py --rules .antipattern/rules/*.md --output my-report.json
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