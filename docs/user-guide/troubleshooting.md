# トラブルシューティングガイド

**問題解決フローチャートと詳細な対処法**

このガイドでは、Antipattern Guardの使用中に遭遇する可能性のある問題と、その解決方法を段階的に説明します。

## 🚨 緊急時の対処

### 即座に確認すべき項目

1. **基本環境の確認**
```bash
# バージョン確認
antipattern --version
python --version
uv --version
claude --version

# 接続確認
claude --help
```

2. **設定の確認**
```bash
# 現在の設定表示
antipattern config show --effective

# 設定ファイルの妥当性
antipattern config validate
```

3. **権限とアクセスの確認**
```bash
# ファイル権限
ls -la .antipattern/
ls -la .antipattern/config.yaml

# API キー設定
echo $ANTHROPIC_API_KEY | head -c 20
```

## 🔍 問題分類別の対処法

## インストール・初期設定関連

### Python バージョンエラー

**エラー例:**
```
Error: Python 3.11 is not supported, Python 3.12+ required
```

**対処法:**
```bash
# 1. Python バージョン確認
python --version

# 2. pyenvでの管理（推奨）
pyenv install 3.12.0
pyenv local 3.12.0

# 3. uvでの仮想環境再作成
uv sync
```

**詳細手順:**
```bash
# macOS: Homebrew使用
brew install python@3.12

# Ubuntu: PPA使用
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt install python3.12 python3.12-venv

# 確認
python3.12 --version
```

### uv コマンドが見つからない

**エラー例:**
```
bash: uv: command not found
```

**対処法:**
```bash
# 1. インストール確認
which uv

# 2. 再インストール
curl -LsSf https://astral.sh/uv/install.sh | sh

# 3. パス設定
source ~/.bashrc  # または ~/.zshrc

# 4. 手動パス追加（必要な場合）
echo 'export PATH="$HOME/.cargo/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

### Claude CLI 認証エラー

**エラー例:**
```
Error: Authentication failed
Error: Invalid API key
```

**対処法:**
```bash
# 1. 認証状態確認
claude auth status

# 2. 再認証
claude auth logout
claude auth login

# 3. API キー直接設定（代替方法）
export ANTHROPIC_API_KEY="your_api_key_here"

# 4. 接続テスト
claude --help
```

**認証に関する詳細:**
- Claude.ai アカウントが必要
- Pro プランの場合、Opusモデルは利用不可
- 使用量制限に注意

## 分析実行関連

### タイムアウトエラー

**エラー例:**
```
Error: Analysis timed out after 60 seconds
Error: Process killed due to timeout
```

**対処法:**
```bash
# 1. タイムアウト延長
antipattern check large_file.py --rules .antipattern/rules/*.md --timeout 300

# 2. 軽量モデル使用
antipattern check src/ --rules .antipattern/rules/*.md --model haiku --timeout 120

# 3. ファイルサイズ制限
antipattern check src/ --rules .antipattern/rules/*.md --max-file-size 50KB

# 4. 並列数制限
antipattern check src/ --rules .antipattern/rules/*.md --max-workers 1
```

### メモリ不足エラー

**エラー例:**
```
Error: Out of memory
MemoryError: Unable to allocate memory
```

**対処法:**
```bash
# 1. 並列数削減
antipattern check src/ --rules .antipattern/rules/*.md --max-workers 1

# 2. メモリ制限設定
antipattern check src/ --rules .antipattern/rules/*.md --memory-limit 512MB

# 3. キャッシュクリア
antipattern cache clear --all

# 4. 大きなファイル除外
antipattern check src/ --rules .antipattern/rules/*.md --max-file-size 10KB
```

### Claude API レート制限

**エラー例:**
```
Error: Rate limit exceeded
Error: 429 Too Many Requests
```

**対処法:**
```bash
# 1. 並列数削減
antipattern check src/ --rules .antipattern/rules/*.md --max-workers 1

# 2. 待機時間を設けた再実行
sleep 60
antipattern check src/ --rules .antipattern/rules/*.md

# 3. 軽量モデル使用（制限緩和）
antipattern check src/ --rules .antipattern/rules/*.md --model haiku

# 4. バッチ処理の間隔調整
for file in src/*.py; do
  antipattern check "$file" --rules .antipattern/rules/*.md
  sleep 10
done
```

## 設定・ルール関連

### 設定ファイルエラー

**エラー例:**
```
Error: Invalid YAML syntax in config.yaml
Error: Configuration validation failed
```

**対処法:**
```bash
# 1. 構文確認
antipattern config validate .antipattern/config.yaml

# 2. YAML構文チェック
python -c "import yaml; yaml.safe_load(open('.antipattern/config.yaml'))"

# 3. 設定ファイル再生成
mv .antipattern/config.yaml .antipattern/config.yaml.backup
antipattern init --force

# 4. 手動修正
antipattern config edit
```

**よくあるYAMLエラー:**
```yaml
# ❌ 間違い: インデントが不正
output:
format: "json"

# ✅ 正しい: 適切なインデント
output:
  format: "json"

# ❌ 間違い: 値にコロンを含む場合の引用符なし
prompt: "質問: これは何ですか？"

# ✅ 正しい: 引用符で囲む
prompt: "質問: これは何ですか？"
```

### ルールファイルエラー

**エラー例:**
```
Error: Rule file not found: .antipattern/rules/security.md
Error: Invalid rule format
```

**対処法:**
```bash
# 1. ルールファイル存在確認
ls -la .antipattern/rules/

# 2. ルール構文検証
antipattern rules validate .antipattern/rules/*.md

# 3. サンプルルール再生成
antipattern init --with-samples --force

# 4. ルールファイル権限確認
chmod 644 .antipattern/rules/*.md
```

### プロンプトファイルエラー

**エラー例:**
```
Error: Prompt file not found: prompts/system.md
Error: Unable to read prompt file
```

**対処法:**
```bash
# 1. プロンプトファイル確認
ls -la .antipattern/prompts/

# 2. プロンプトファイル再生成
antipattern init --with-prompts --force

# 3. 権限修正
chmod 644 .antipattern/prompts/*.md

# 4. 直接プロンプト指定（回避策）
antipattern check src/ --rules .antipattern/rules/*.md --system-prompt "あなたはコード分析の専門家です"
```

## キャッシュ関連

### キャッシュアクセスエラー

**エラー例:**
```
Error: Cache directory not writable
Error: Failed to read cache file
```

**対処法:**
```bash
# 1. キャッシュディレクトリ権限確認
ls -la .antipattern/cache/

# 2. 権限修正
chmod -R 755 .antipattern/cache/

# 3. キャッシュクリア
antipattern cache clear --all

# 4. キャッシュ無効化（一時回避）
antipattern check src/ --rules .antipattern/rules/*.md --no-cache
```

### キャッシュ破損

**エラー例:**
```
Error: Corrupted cache entry
Error: Invalid cache format
```

**対処法:**
```bash
# 1. 破損したキャッシュクリア
antipattern cache clear --all

# 2. キャッシュディレクトリ再作成
rm -rf .antipattern/cache/
mkdir -p .antipattern/cache/{rules,analysis}

# 3. 統計確認
antipattern cache stats

# 4. 段階的キャッシュクリア
antipattern cache clear --older-than 1d
```

## ファイル・権限関連

### ファイル読み込みエラー

**エラー例:**
```
Error: Permission denied: src/private.py
Error: File not found: src/missing.py
```

**対処法:**
```bash
# 1. ファイル存在・権限確認
ls -la src/private.py

# 2. 権限修正
chmod 644 src/private.py

# 3. 所有者確認・修正
sudo chown $USER:$USER src/private.py

# 4. 問題ファイル除外
antipattern check src/ --exclude "private.py" --rules .antipattern/rules/*.md
```

### ディスク容量不足

**エラー例:**
```
Error: No space left on device
Error: Unable to write output file
```

**対処法:**
```bash
# 1. 容量確認
df -h

# 2. キャッシュクリア
antipattern cache clear --all

# 3. 古い結果ファイル削除
find .antipattern/results/ -name "*.json" -mtime +30 -delete

# 4. 一時的にファイル保存無効
antipattern check src/ --rules .antipattern/rules/*.md --no-save
```

## 出力・表示関連

### Rich 表示エラー

**エラー例:**
```
Error: Rich display failed
Error: Terminal encoding issue
```

**対処法:**
```bash
# 1. JSON出力のみに切り替え
antipattern check src/ --rules .antipattern/rules/*.md --json-only

# 2. 環境変数設定
export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8

# 3. シンプルな出力モード
antipattern check src/ --rules .antipattern/rules/*.md --quiet

# 4. ターミナル確認
echo $TERM
```

### JSON パースエラー

**エラー例:**
```
Error: Invalid JSON output
Error: Failed to parse analysis result
```

**対処法:**
```bash
# 1. 生出力確認
antipattern check src/ --rules .antipattern/rules/*.md --debug > debug.log 2>&1

# 2. Claude CLI 直接テスト
echo "print('hello')" | claude --

# 3. プロンプト確認
antipattern check src/ --rules .antipattern/rules/*.md --save-prompts debug-prompts/

# 4. 一時的にRich出力のみ
antipattern check src/ --rules .antipattern/rules/*.md --no-save
```

## 🔧 デバッグ手順

### 段階的デバッグアプローチ

#### Level 1: 基本確認
```bash
# 環境確認
antipattern --version
antipattern config show

# 最小構成でのテスト
echo "def test(): pass" > test.py
antipattern check test.py --rules .antipattern/rules/*.md --model haiku --timeout 30
```

#### Level 2: 詳細ログ
```bash
# 詳細ログ有効化
antipattern check src/ --rules .antipattern/rules/*.md --verbose --debug

# ログファイル出力
antipattern check src/ --rules .antipattern/rules/*.md --debug > debug.log 2>&1
```

#### Level 3: 成分分離
```bash
# ドライラン
antipattern check src/ --rules .antipattern/rules/*.md --dry-run

# プロンプト保存
antipattern check src/ --rules .antipattern/rules/*.md --save-prompts debug-prompts/

# キャッシュ無効化
antipattern check src/ --rules .antipattern/rules/*.md --no-cache
```

### 情報収集コマンド

```bash
# システム情報
uname -a
python --version
uv --version
claude --version

# 設定情報
antipattern config show --json
antipattern config show --sources

# キャッシュ情報
antipattern cache stats --json

# 環境変数
env | grep -E "(ANTIPATTERN|ANTHROPIC|CLAUDE)"
```

## 📊 パフォーマンス問題の対処

### 分析が遅い

**対処法の優先順:**
1. **軽量モデル使用**: `--model haiku`
2. **並列数調整**: `--max-workers 2`
3. **ファイルサイズ制限**: `--max-file-size 50KB`
4. **キャッシュ活用**: デフォルトで有効
5. **ファイル除外**: `--exclude "*.min.js"`

```bash
# 高速化設定例
antipattern check src/ \
  --rules .antipattern/rules/*.md \
  --model haiku \
  --timeout 30 \
  --max-workers 2 \
  --max-file-size 10KB
```

### メモリ使用量が多い

**対処法:**
```bash
# リソース制限
antipattern check src/ \
  --rules .antipattern/rules/*.md \
  --max-workers 1 \
  --memory-limit 512MB

# 分割実行
find src/ -name "*.py" | head -10 | xargs antipattern check --rules .antipattern/rules/*.md
```

## 🆘 それでも解決しない場合

### 1. 情報収集
```bash
# デバッグ情報をファイルに出力
{
  echo "=== System Information ==="
  uname -a
  echo "=== Python Version ==="
  python --version
  echo "=== UV Version ==="
  uv --version
  echo "=== Claude Version ==="
  claude --version || echo "Claude CLI not found"
  echo "=== Antipattern Version ==="
  antipattern --version || echo "Antipattern not found"
  echo "=== Configuration ==="
  antipattern config show --json 2>/dev/null || echo "Config error"
  echo "=== Cache Stats ==="
  antipattern cache stats --json 2>/dev/null || echo "Cache error"
  echo "=== Environment Variables ==="
  env | grep -E "(ANTIPATTERN|ANTHROPIC|CLAUDE)"
} > debug-info.txt 2>&1
```

### 2. 最小再現例の作成
```bash
# 最小限の再現環境
mkdir minimal-test
cd minimal-test
uv init
uv add antipattern-guard

# 最小テストファイル
echo 'def test(): return data if data else "default"' > test.py

# 最小ルール
mkdir -p .antipattern/rules
echo '# Test Rule\nDetect default value usage' > .antipattern/rules/test.md

# 実行
antipattern check test.py --rules .antipattern/rules/test.md --debug
```

### 3. ヘルプの取得

- **GitHub Issues**: [問題を報告](https://github.com/driller/antipattern-guard2/issues)
  - デバッグ情報（`debug-info.txt`）を添付
  - 最小再現例を提供
  - 期待する動作と実際の動作を記述

- **Discussions**: [コミュニティ質問](https://github.com/driller/antipattern-guard2/discussions)
  - 使用方法の質問
  - ベストプラクティスの共有

### 4. 一時的な回避策

```bash
# 最低限の機能で継続
antipattern check src/ \
  --rules .antipattern/rules/*.md \
  --model haiku \
  --timeout 120 \
  --max-workers 1 \
  --no-cache \
  --json-only

# 個別ファイル分析
for file in src/*.py; do
  echo "Analyzing: $file"
  antipattern check "$file" --rules .antipattern/rules/*.md || echo "Failed: $file"
done
```

## 📋 定期メンテナンス

### 週次チェック
```bash
# キャッシュ最適化
antipattern cache prune --max-size 500MB --max-age 7d

# 古い結果削除
find .antipattern/results/ -name "*.json" -mtime +30 -delete
```

### 月次チェック
```bash
# 全キャッシュクリア
antipattern cache clear --all

# 設定確認
antipattern config validate

# アップデート確認
uv sync --upgrade-package antipattern-guard
```

---

**🔧 トラブル解決！** 上記で解決しない問題がある場合は、[GitHub Issues](https://github.com/driller/antipattern-guard2/issues) でご報告ください。