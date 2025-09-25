# インストールガイド

**Antipattern Guardの詳細インストール手順**

このガイドでは、様々な環境でのAntipattern Guardのインストール方法を詳しく説明します。

## 📋 システム要件

### 必須要件

| 項目 | バージョン | 備考 |
|------|------------|------|
| **Python** | 3.12以降 | type hints完全対応のため |
| **uv** | 0.1.0以降 | パッケージマネージャー |
| **Claude CLI** | 最新版 | AI分析エンジン |

### 推奨環境

- **OS**: macOS, Linux, Windows (WSL2推奨)
- **メモリ**: 2GB以上の空きメモリ
- **ディスク**: 100MB以上の空き容量
- **ネットワーク**: Claude API アクセス用

## 🐍 Python環境の準備

### Python 3.12+ のインストール

#### macOS (Homebrew)

```bash
# Homebrewでのインストール
brew install python@3.12

# 確認
python3.12 --version
```

#### Ubuntu/Debian

```bash
# PPA追加
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update

# Python 3.12インストール
sudo apt install python3.12 python3.12-venv python3.12-pip

# 確認
python3.12 --version
```

#### Windows

```powershell
# Chocolateyでのインストール（管理者権限）
choco install python --version=3.12

# または公式インストーラー
# https://www.python.org/downloads/windows/
```

#### pyenv使用（推奨）

```bash
# pyenvでのバージョン管理
pyenv install 3.12.0
pyenv global 3.12.0  # または pyenv local 3.12.0

# 確認
python --version
```

## ⚡ uvパッケージマネージャーのインストール

### 推奨インストール方法

```bash
# 公式インストールスクリプト（Linux/macOS）
curl -LsSf https://astral.sh/uv/install.sh | sh

# インストール後、シェルを再読込み
source ~/.bashrc  # bash使用時
# または
source ~/.zshrc   # zsh使用時
```

### 代替インストール方法

#### pip経由

```bash
pip install uv
```

#### Homebrew（macOS）

```bash
brew install uv
```

#### Windows

```powershell
# PowerShellで実行
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# または pip経由
pip install uv
```

### インストール確認

```bash
uv --version
# 出力例: uv 0.4.0 (Cargo 1.81.0)
```

## 🤖 Claude CLIのインストール

### 公式インストール

```bash
# pipでのインストール
pip install claude-cli

# または uvでのグローバルインストール
uv tool install claude-cli

# 確認
claude --version
```

### 認証設定

```bash
# Claude CLIの認証（初回のみ）
claude auth login

# プロンプトに従ってブラウザで認証を完了
# APIキーが自動的に設定されます
```

:::{admonition} ⚠️ Claude API認証について
:class: warning

Claude CLIを使用するには、AnthropicのClaudeアカウントが必要です：
1. [Claude.ai](https://claude.ai) でアカウント作成
2. `claude auth login` で認証
3. 必要に応じて使用量プランの確認
:::

## 🚀 Antipattern Guardのインストール

### 新規プロジェクトでの使用

```bash
# プロジェクトディレクトリ作成
mkdir my-project
cd my-project

# uvプロジェクト初期化
uv init

# Antipattern Guardを依存関係に追加
uv add antipattern-guard

# インストール確認
uv run antipattern --version
```

### 既存プロジェクトへの追加

```bash
# 既存プロジェクトに移動
cd existing-project

# 依存関係に追加
uv add antipattern-guard

# pyproject.toml の確認
cat pyproject.toml
```

### 開発依存関係としての追加

```bash
# 開発時のみ使用する場合
uv add --dev antipattern-guard
```

### バージョン指定インストール

```bash
# 特定バージョンの指定
uv add antipattern-guard==0.0.2

# バージョン範囲指定
uv add "antipattern-guard>=0.0.2,<1.0.0"
```

## 🔧 動作確認

### 基本動作テスト

```bash
# バージョン確認
uv run antipattern --version

# ヘルプ表示
uv run antipattern --help

# 初期化テスト
uv run antipattern init --help
```

### 完全動作テスト

```bash
# テストプロジェクト作成
mkdir antipattern-test
cd antipattern-test
uv init
uv add antipattern-guard

# 初期化
uv run antipattern init --with-samples

# テストファイル作成
echo 'def test(): return data if data else "default"' > test.py

# 分析実行
uv run antipattern check test.py --rules .antipattern/rules/*.md

# 正常に分析結果が表示されれば成功
```

## 🌐 環境別セットアップ

### Docker環境

```dockerfile
# Dockerfile
FROM python:3.12-slim

# uv インストール
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# 作業ディレクトリ
WORKDIR /app

# 依存関係ファイルをコピー
COPY pyproject.toml uv.lock ./

# 依存関係インストール
RUN uv sync --frozen

# アプリケーションファイルをコピー
COPY . .

# Claude CLI認証（環境変数で設定）
ENV ANTHROPIC_API_KEY=your_api_key

CMD ["uv", "run", "antipattern", "--help"]
```

### GitHub Actions

```yaml
# .github/workflows/antipattern.yml
name: Antipattern Check

on: [push, pull_request]

jobs:
  antipattern:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install uv
        uses: astral-sh/setup-uv@v1
        with:
          version: "0.4.0"

      - name: Set up Python
        run: uv python install 3.12

      - name: Install dependencies
        run: uv sync

      - name: Install Claude CLI
        run: uv run pip install claude-cli

      - name: Run antipattern check
        run: uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
```

### エディタ統合

お好みのエディタでコマンドを実行できるように設定してください：

```bash
# 基本コマンド
uv run antipattern check src --rules .antipattern/rules/*.md

# プロジェクトルートからの実行
uv run antipattern check ${workspaceFolder}/src --rules ${workspaceFolder}/.antipattern/rules/*.md
```

## 🔄 アップデート

### パッケージの更新

```bash
# 最新版に更新
uv sync --upgrade-package antipattern-guard

# または特定バージョンに更新
uv add antipattern-guard==0.0.3

# 依存関係の全体更新
uv sync --upgrade
```

### Claude CLIの更新

```bash
# pip経由でインストールした場合
pip install --upgrade claude-cli

# uv tool経由でインストールした場合
uv tool upgrade claude-cli
```

## 🗑️ アンインストール

### Antipattern Guardのみ

```bash
# プロジェクトから削除
uv remove antipattern-guard
```

### 完全アンインストール

```bash
# プロジェクト設定削除
rm -rf .antipattern/

# パッケージ削除
uv remove antipattern-guard

# Claude CLI削除（必要に応じて）
pip uninstall claude-cli

# uv削除（必要に応じて）
rm -rf ~/.cargo/bin/uv ~/.local/share/uv
```

## 🆘 トラブルシューティング

### よくある問題

#### Python バージョンエラー

```bash
# エラー例
Error: Python 3.11 is not supported, Python 3.12+ required

# 解決方法
pyenv install 3.12.0
pyenv local 3.12.0
uv sync
```

#### uv コマンドが見つからない

```bash
# エラー例
bash: uv: command not found

# 解決方法
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc
```

#### Claude CLI 認証エラー

```bash
# エラー例
Error: Authentication failed

# 解決方法
claude auth logout
claude auth login
# ブラウザで再認証
```

#### 権限エラー（Windows）

```powershell
# 管理者権限でPowerShell実行後
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
# その後通常のインストールコマンドを実行
```

### デバッグモード

```bash
# 詳細ログ出力
uv run antipattern check sample.py --rules rules.md --verbose

# デバッグモード
uv run antipattern check sample.py --rules rules.md --debug
```

### システム情報の確認

```bash
# システム情報表示
uv run antipattern --version
python --version
uv --version
claude --version

# 環境変数確認
echo $ANTHROPIC_API_KEY  # 設定されている場合
```

## 📞 サポート

インストールに問題がある場合：

1. **GitHub Issues**: [問題を報告](https://github.com/driller/antipattern-guard2/issues)
2. **ドキュメント**: [トラブルシューティング](troubleshooting.md)
3. **Discussions**: [コミュニティ討論](https://github.com/driller/antipattern-guard2/discussions)

---

**✅ インストール完了！** 次は [設定ガイド](configuration.md) で詳細な設定方法を確認しましょう。