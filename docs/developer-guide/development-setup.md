# 開発環境構築ガイド

**Antipattern Guard 開発のための完全セットアップ**

このガイドでは、Antipattern Guardの開発に必要な環境を構築する手順を詳しく説明します。

## 📋 前提条件

### 必須ソフトウェア

| ソフトウェア | バージョン | 用途 |
|-------------|-----------|------|
| **Python** | 3.12+ | メイン言語 |
| **uv** | 0.1.0+ | パッケージマネージャー |
| **Git** | 2.30+ | バージョン管理 |
| **Claude CLI** | 最新 | AI分析エンジン |

### 推奨ソフトウェア

| ソフトウェア | バージョン | 用途 |
|-------------|-----------|------|
| **pyenv** | 2.3+ | Python バージョン管理 |
| **エディタ** | - | お好みのエディタ ｜
| **Docker** | 20.10+ | コンテナテスト |
| **Make** | 4.0+ | タスクランナー |

## 🛠️ セットアップ手順

### 1. Python 環境の準備

#### pyenv でのPython管理（推奨）

```bash
# pyenv インストール (macOS)
brew install pyenv

# pyenv インストール (Ubuntu/Debian)
curl https://pyenv.run | bash

# 設定をシェルに追加
echo 'export PATH="$HOME/.pyenv/bin:$PATH"' >> ~/.bashrc
echo 'eval "$(pyenv init -)"' >> ~/.bashrc
source ~/.bashrc

# Python 3.12 インストール
pyenv install 3.12.0
pyenv global 3.12.0

# 確認
python --version  # Python 3.12.0
```

#### 直接インストール

```bash
# macOS (Homebrew)
brew install python@3.12

# Ubuntu/Debian
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt install python3.12 python3.12-dev python3.12-venv

# Windows (Chocolatey)
choco install python --version=3.12.0
```

### 2. uv パッケージマネージャー

```bash
# インストール
curl -LsSf https://astral.sh/uv/install.sh | sh

# パス設定
source ~/.bashrc

# 確認
uv --version
```

### 3. Claude CLI セットアップ

```bash
# インストール
pip install claude-cli

# 認証
claude auth login

# 確認
claude --version
```

### 4. リポジトリのセットアップ

#### フォーク・クローン

```bash
# GitHub でリポジトリをフォーク
# https://github.com/driller/antipattern-guard2

# ローカルにクローン
git clone https://github.com/YOUR_USERNAME/antipattern-guard2.git
cd antipattern-guard2

# オリジナルリポジトリをupstreamに設定
git remote add upstream https://github.com/driller/antipattern-guard2.git

# 確認
git remote -v
```

#### 開発依存関係のインストール

```bash
# 開発依存関係を含めてインストール
uv sync --dev

# 開発モードでインストール
uv pip install -e .

# 確認
uv run antipattern --version
```

### 5. 開発ツールのセットアップ

#### Pre-commit フック

```bash
# pre-commit インストール
uv add --dev pre-commit

# フック設定
uv run pre-commit install

# 初回実行
uv run pre-commit run --all-files
```

#### 品質チェックツール

```bash
# 必要なツールが含まれているか確認
uv run mypy --version
uv run ruff --version
uv run pytest --version

# 追加が必要な場合
uv add --dev mypy ruff pytest pytest-cov pytest-benchmark
```

## 🔧 開発ツール設定

### PyCharm/IntelliJ 設定

#### プロジェクト設定

1. **Python インタープリター**:
   - File > Settings > Project > Python Interpreter
   - `.venv/bin/python` を選択

2. **コードスタイル**:
   - Settings > Editor > Code Style > Python
   - "Set from..." > Predefined Style > Black

3. **インスペクション**:
   - Settings > Editor > Inspections > Python
   - 型ヒント関連のチェックを有効化

### Git 設定

#### .gitconfig 推奨設定

```bash
# ユーザー情報
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# エディタ設定
git config --global core.editor "code --wait"

# マージツール
git config --global merge.tool vimdiff

# プッシュ設定
git config --global push.default simple

# ブランチ設定
git config --global branch.autosetupmerge always
git config --global branch.autosetuprebase always
```

## 📝 開発タスク

### 品質チェック

```bash
# 全チェック実行
make quality-check

# 個別チェック
uv run mypy src/                    # 型チェック
uv run ruff check .                 # リンティング
uv run ruff format .                # フォーマット
uv run pytest                      # テスト実行
uv run pytest --cov=antipattern_guard  # カバレッジ
```

### テスト実行

```bash
# 基本テスト
uv run pytest

# 詳細出力
uv run pytest -v

# カバレッジ付き
uv run pytest --cov=antipattern_guard --cov-report=html

# 特定テスト
uv run pytest tests/test_cli.py

# マーク付きテスト
uv run pytest -m "slow"

# 並列実行
uv run pytest -n auto
```

### ドキュメント生成

```bash
# HTML生成
cd docs
uv run make html

# クリーン＆ビルド
uv run make clean html

# 確認
open _build/html/index.html
```

## 🐳 Docker 開発環境

### 開発用 Dockerfile

```dockerfile
# Dockerfile.dev
FROM python:3.12-slim

# システム依存関係
RUN apt-get update && apt-get install -y \
    git \
    make \
    curl \
    && rm -rf /var/lib/apt/lists/*

# uv インストール
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# 作業ディレクトリ
WORKDIR /app

# 依存関係ファイル
COPY pyproject.toml uv.lock ./

# 依存関係インストール
RUN uv sync --dev

# ソースコード
COPY . .

# 開発モードでインストール
RUN uv pip install -e .

# ポート公開（ドキュメントサーバー用）
EXPOSE 8000

CMD ["bash"]
```

### Docker Compose 設定

```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  antipattern-dev:
    build:
      context: .
      dockerfile: Dockerfile.dev
    volumes:
      - .:/app
      - /app/.venv  # venv をホストと分離
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    ports:
      - "8000:8000"
    stdin_open: true
    tty: true
    command: bash

  docs:
    build:
      context: .
      dockerfile: Dockerfile.dev
    volumes:
      - .:/app
    ports:
      - "8080:8080"
    working_dir: /app/docs
    command: uv run python -m http.server 8080 -d _build/html
```

### Docker での開発

```bash
# 環境構築
docker-compose -f docker-compose.dev.yml build

# 開発コンテナ起動
docker-compose -f docker-compose.dev.yml run --rm antipattern-dev

# コンテナ内で
uv run pytest
uv run mypy src/
```

## 🔍 デバッグ環境

### PyCharm デバッグ設定

1. **実行設定作成**:
   - Run > Edit Configurations
   - Python を選択
   - Script path: `src/antipattern_guard/cli.py`
   - Parameters: `check test_file.py --rules test_rule.md`

2. **テスト設定**:
   - Run > Edit Configurations
   - pytest を選択
   - Target: Custom
   - 追加設定を適宜調整

## 📊 パフォーマンス測定

### ベンチマーク環境

```bash
# ベンチマーク依存関係
uv add --dev pytest-benchmark memory-profiler

# ベンチマーク実行
uv run pytest --benchmark-only

# メモリプロファイル
uv run python -m memory_profiler src/antipattern_guard/cli.py
```

### プロファイリング

```python
# パフォーマンステスト例
def test_analyze_performance(benchmark):
    def analyze_large_file():
        return analyze_file("large_test_file.py", ["rule.md"])

    result = benchmark(analyze_large_file)
    assert result is not None
```

## 🚨 トラブルシューティング

### よくある問題

#### Python バージョンエラー
```bash
# 現在のバージョン確認
python --version

# pyenv で切り替え
pyenv local 3.12.0
```

#### uv 関連エラー
```bash
# キャッシュクリア
uv cache clean

# 再インストール
uv sync --reinstall
```

#### pre-commit エラー
```bash
# 手動実行
uv run pre-commit run --all-files

# 更新
uv run pre-commit autoupdate
```

#### Claude CLI 認証エラー
```bash
# 再認証
claude auth logout
claude auth login
```

### デバッグヒント

```bash
# 詳細ログ
export PYTHONPATH=src/
uv run python -m antipattern_guard.cli check test.py --rules rule.md --debug

# ステップ実行
uv run python -m pdb src/antipattern_guard/cli.py

# プロファイル
uv run python -m cProfile -s tottime src/antipattern_guard/cli.py
```

## ✅ 環境確認チェックリスト

### セットアップ完了確認

```bash
# Python バージョン
python --version          # 3.12.0+

# uv バージョン
uv --version              # 0.1.0+

# Claude CLI
claude --version          # 最新版

# Git設定
git config user.name      # 設定済み
git config user.email     # 設定済み

# プロジェクト依存関係
uv run antipattern --version  # プロジェクトバージョン

# 品質チェックツール
uv run mypy --version     # 型チェッカー
uv run ruff --version     # リンター・フォーマッター
uv run pytest --version  # テストランナー

# ドキュメント
cd docs && uv run make html  # エラーなし
```

### 機能確認テスト

```bash
# 基本機能テスト
echo 'def test(): return data if data else "default"' > test.py
echo '# Test Rule' > rule.md
uv run antipattern check test.py --rules rule.md

# テスト実行
uv run pytest -v

# 品質チェック
uv run mypy src/
uv run ruff check .
```

## 6. 環境変数の設定

Antipattern Guard は、フォールバック禁止原則に従い、必要な設定を環境変数から明示的に取得します。

### 必須環境変数

```bash
# バージョン情報（開発環境で必須）
export ANTIPATTERN_VERSION=0.0.2

# 有効なモデルのリスト（カンマ区切り）
export ANTIPATTERN_VALID_MODELS=haiku,sonnet,opus

# ワーカー数設定（ディレクトリ分析時に必須）
export ANTIPATTERN_MAX_WORKERS=4
```

### 環境変数ファイルの利用

プロジェクトルートには `.env.example` が用意されています：

```bash
# .env.example を .env にコピー
cp .env.example .env

# .env ファイルを編集して適切な値を設定
nano .env

# 環境変数を読み込む
source .env
```

### 環境変数管理システム

`src/antipattern_guard/utils/env_manager.py` で環境変数の一元管理を行っています：

```python
from antipattern_guard.utils.env_manager import EnvironmentManager

# 必須環境変数の取得
version = EnvironmentManager.get_required("ANTIPATTERN_VERSION")
models = EnvironmentManager.get_required_list("ANTIPATTERN_VALID_MODELS")
workers = EnvironmentManager.get_required_int("ANTIPATTERN_MAX_WORKERS")
```

**重要**: すべての環境変数は明示的に設定する必要があります。デフォルト値へのフォールバックは一切行いません。

---

**🛠️ 開発環境構築完了！**

これで Antipattern Guard の開発を開始できます。質問がある場合は [GitHub Discussions](https://github.com/driller/antipattern-guard2/discussions) でお気軽にお尋ねください。