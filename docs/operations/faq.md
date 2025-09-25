# よくある質問 (FAQ)

**Antipattern Guard についてよくある質問と回答**

## 🚀 基本的な質問

### Q1: Antipattern Guard とは何ですか？

**A:** Antipattern Guardは、AI時代のコード品質管理ツールです。Claude CLI基盤により、「データが存在しない場合にデフォルト値や推定値を返す」というアンチパターンを中心に、様々なコード品質問題を自動検出します。

**主な特徴:**
- 高速分析（単一ファイル15秒以内）
- AI による高精度な意味解析
- 美しいRich出力とJSON保存の両立
- プロジェクト統合可能な設定管理

### Q2: なぜ既存のリンターではなく Antipattern Guard を使うべきなのですか？

**A:** 既存のリンターとは以下の点で異なります：

| 観点 | 従来のリンター | Antipattern Guard |
|------|---------------|-------------------|
| **検出方法** | 構文解析・パターンマッチ | AI による意味理解 |
| **検出精度** | 表面的な問題 | 文脈を考慮した分析 |
| **カスタマイズ** | 限定的 | プロンプト・ルールで柔軟対応 |
| **アンチパターン** | 一般的なもののみ | 特定ドメインのアンチパターン |

**併用推奨:** ESLint、Pylintなどと組み合わせることで、包括的なコード品質管理が可能です。

### Q3: どのようなプログラミング言語に対応していますか？

**A:** Claude AIの能力に依存するため、主要なプログラミング言語に幅広く対応しています：

**完全対応:**
- Python, JavaScript, TypeScript
- Java, C#, Go, Rust
- C, C++, PHP, Ruby

**部分対応:**
- Swift, Kotlin, Dart
- Shell Script, PowerShell
- SQL, HTML, CSS

**注意:** ルールファイルで言語固有のアンチパターンを定義することで、検出精度を向上できます。

## 🔧 インストール・設定関連

### Q4: インストールに失敗します

**A:** 最も多い原因とその対処法：

1. **Python バージョンが古い**
```bash
# Python 3.12+ が必要
python --version
pyenv install 3.12.0  # 必要に応じて
```

2. **uv がインストールされていない**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc
```

3. **Claude CLI の認証問題**
```bash
claude auth login
# ブラウザで認証を完了
```

詳細は [インストールガイド](../user-guide/installation.md) をご確認ください。

### Q5: Claude CLI の認証でエラーが出ます

**A:** 以下の手順で解決できます：

1. **アカウント確認**
   - [Claude.ai](https://claude.ai) でアカウント作成済みか確認
   - ログイン可能か確認

2. **再認証実行**
```bash
claude auth logout
claude auth login
```

3. **環境変数での設定（代替方法）**
```bash
export ANTHROPIC_API_KEY="your_api_key_here"
```

4. **プランの確認**
   - Pro プランではOpusモデル利用不可
   - 使用量制限を確認

### Q6: 設定ファイルが読み込まれません

**A:** 設定の優先順位を確認してください：

1. コマンドラインオプション（最高優先度）
2. 環境変数 (`ANTIPATTERN_*`)
3. プロジェクト設定 (`.antipattern/config.yaml`)
4. ユーザー設定 (`~/.antipattern/config.yaml`)

**確認方法:**
```bash
# 実効設定の確認
antipattern config show --effective

# 設定検証
antipattern config validate
```

## ⚡ 使用方法関連

### Q7: 分析にかかる時間が長すぎます

**A:** 以下の方法でパフォーマンスを改善できます：

**即効性のある対策:**
```bash
# 軽量モデル使用
antipattern check src/ --rules .antipattern/rules/*.md --model haiku

# 並列数調整
antipattern check src/ --rules .antipattern/rules/*.md --max-workers 2

# ファイルサイズ制限
antipattern check src/ --rules .antipattern/rules/*.md --max-file-size 50KB
```

**根本的な対策:**
- 大きなファイルを除外
- 不要なファイル（minified、generated）を除外
- キャッシュの活用（デフォルト有効）

### Q8: メモリ使用量が多すぎます

**A:** メモリ使用量を抑制する方法：

```bash
# 並列数削減
antipattern check src/ --rules .antipattern/rules/*.md --max-workers 1

# メモリ制限設定
antipattern check src/ --rules .antipattern/rules/*.md --memory-limit 512MB

# 分割実行
find src/ -name "*.py" | head -10 | xargs antipattern check --rules .antipattern/rules/*.md
```

### Q9: アンチパターンが検出されません

**A:** 検出率を上げる方法：

1. **ルールファイルの確認**
```bash
# ルール存在確認
ls -la .antipattern/rules/
antipattern rules validate .antipattern/rules/*.md
```

2. **モデルの変更**
```bash
# 高精度モデル使用
antipattern check src/ --rules .antipattern/rules/*.md --model opus
```

3. **プロンプトのカスタマイズ**
```bash
# カスタムプロンプト
antipattern check src/ --rules .antipattern/rules/*.md --system-prompt "厳密にアンチパターンを検出してください"
```

4. **サンプルルールの使用**
```bash
# サンプルルール再生成
antipattern init --with-samples --force
```

## 🎛️ 高度な使用方法

### Q10: カスタムルールを作成したいのですが？

**A:** ルールファイルはMarkdown形式で作成できます：

```markdown
<!-- .antipattern/rules/custom-rule.md -->
# カスタムアンチパターンルール

## 検出対象
- デフォルト値によるエラー隠蔽
- ハードコードされた設定値

## 検出例
```python
# 悪い例
def get_user(user_id):
    user = db.get(user_id)
    return user if user else {"name": "Unknown"}  # デフォルト値でエラー隠蔽

# 良い例
def get_user(user_id):
    user = db.get(user_id)
    if not user:
        raise UserNotFoundError(f"User {user_id} not found")
    return user
```

## 改善提案
明示的な例外を発生させるか、Noneを返して呼び出し元で適切に処理する
```

### Q11: チーム開発での運用方法は？

**A:** チーム開発でのベストプラクティス：

1. **共通設定の管理**
```bash
# プロジェクトに.antipatternディレクトリを含める
git add .antipattern/config.yaml
git add .antipattern/rules/
git commit -m "Add antipattern configuration"
```

2. **CI/CD統合**
```yaml
# GitHub Actions例
- name: Antipattern Check
  run: |
    uv run antipattern check src/ \
      --rules .antipattern/rules/*.md \
      --json-only \
      --output antipattern-report.json
```

3. **レビュープロセス**
```bash
# プルリクエスト前チェック
git diff --name-only HEAD~1 | grep '\.py$' | \
  xargs antipattern check --rules .antipattern/rules/*.md
```

### Q12: 結果をカスタム形式で出力できますか？

**A:** JSON出力を加工することで様々な形式に対応できます：

```bash
# CSV形式での出力
antipattern check src/ --rules .antipattern/rules/*.md --json-only | \
  jq -r '.violations[] | [.file, .line, .severity, .message] | @csv'

# 重要度別の件数
antipattern check src/ --rules .antipattern/rules/*.md --json-only | \
  jq '.summary.by_severity'

# ファイル別統計
antipattern check src/ --rules .antipattern/rules/*.md --json-only | \
  jq '.summary.by_file'
```

## 🔒 セキュリティ・プライバシー関連

### Q13: コードがClaudeのAIに送信されるのですか？

**A:** はい。Antipattern Guardは Claude CLI を使用してコード分析を行うため、分析対象のコードはAnthropic社のClaudeサービスに送信されます。

**セキュリティ考慮事項:**
- 機密性の高いコードの分析は注意が必要
- Anthropicの[プライバシーポリシー](https://www.anthropic.com/privacy)を確認
- 必要に応じて除外パターンを使用

**機密ファイルの除外例:**
```bash
antipattern check src/ \
  --exclude "*/secrets/*" \
  --exclude "*.key" \
  --exclude "*password*" \
  --rules .antipattern/rules/*.md
```

### Q14: プライベートな情報が結果に含まれませんか？

**A:** 分析結果にはコードスニペットが含まれる可能性があります：

**対策:**
1. **結果の暗号化**
```bash
antipattern check src/ --rules .antipattern/rules/*.md --output report.json
gpg --encrypt --recipient your@email.com report.json
```

2. **機密情報の除外**
```bash
# JSON出力からの機密情報除去
antipattern check src/ --rules .antipattern/rules/*.md --json-only | \
  jq 'del(.violations[].code_snippet | select(test("password|token|key")))'
```

3. **Rich出力のみ使用**
```bash
# ファイル保存しない
antipattern check src/ --rules .antipattern/rules/*.md --no-save
```

## 💰 コスト関連

### Q15: Claude API の利用料金はどのくらいかかりますか？

**A:** 利用料金はClaudeのプランとモデルによって異なります：

**目安（2025年9月時点）:**
- **Haiku**: 低コスト（大量分析に適している）
- **Sonnet**: バランス型（通常使用推奨）
- **Opus**: 高コスト・高精度（重要な分析のみ）

**コスト削減のヒント:**
```bash
# 開発中は軽量モデル
antipattern check src/ --rules .antipattern/rules/*.md --model haiku

# キャッシュ活用（デフォルト有効）
antipattern check src/ --rules .antipattern/rules/*.md --cache

# 不要なファイル除外
antipattern check src/ --exclude "*_test.py" --exclude "*.min.js" --rules .antipattern/rules/*.md
```

### Q16: プランによる制限はありますか？

**A:** Claude のプランによる制限があります：

| プラン | Haiku | Sonnet | Opus |
|--------|-------|--------|------|
| **Free** | 制限あり | 制限あり | ❌ |
| **Pro** | ✅ | ✅ | ❌ |
| **Team** | ✅ | ✅ | ✅ |

**推奨設定:**
```bash
# Pro プラン（推奨）
antipattern check src/ --rules .antipattern/rules/*.md --model sonnet
```

## 🛠️ 技術的な質問

### Q17: 既存のCIパイプラインに統合できますか？

**A:** はい、様々なCI/CDシステムに統合可能です：

**GitHub Actions:**
```yaml
jobs:
  antipattern:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v1
      - run: uv sync
      - run: uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
```

**Jenkins:**
```groovy
pipeline {
    agent any
    stages {
        stage('Antipattern Check') {
            steps {
                sh 'uv run antipattern check src/ --rules .antipattern/rules/*.md --json-only'
            }
        }
    }
}
```

### Q18: Dockerで実行できますか？

**A:** Dockerコンテナでの実行も可能です：

```dockerfile
FROM python:3.12-slim

# uv インストール
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

COPY . .

ENV ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
CMD ["uv", "run", "antipattern", "check", "src/", "--rules", ".antipattern/rules/*.md"]
```

### Q19: 大規模プロジェクト（1000+ ファイル）での使用は可能ですか？

**A:** 可能ですが、以下の点に注意してください：

**推奨設定:**
```bash
# 並列処理とタイムアウト調整
antipattern check src/ \
  --rules .antipattern/rules/*.md \
  --max-workers 4 \
  --timeout 120 \
  --model haiku

# 段階的分析
antipattern check src/core/ --rules .antipattern/rules/*.md
antipattern check src/utils/ --rules .antipattern/rules/*.md
```

**パフォーマンス目安:**
- 1000ファイル: 25-45分
- メモリ使用量: 1-2GB
- キャッシュ効果: 2回目以降は大幅短縮

## 📞 サポート・コミュニティ

### Q20: 問題が発生した時はどこに相談すればよいですか？

**A:** 以下の方法でサポートを受けられます：

1. **ドキュメント確認**
   - [トラブルシューティング](../user-guide/troubleshooting.md)
   - [使用方法ガイド](../user-guide/usage.md)

2. **GitHub Issues**（バグ報告・機能要望）
   - [Issues ページ](https://github.com/driller/antipattern-guard2/issues)
   - デバッグ情報を含めて報告

3. **GitHub Discussions**（質問・議論）
   - [Discussions ページ](https://github.com/driller/antipattern-guard2/discussions)
   - コミュニティでの情報共有

4. **メールサポート**
   - 緊急時やプライベートな問題

### Q21: コントリビュート（貢献）したいのですが？

**A:** コントリビュートを歓迎します！

**方法:**
1. **ドキュメント改善**
   - 誤字修正、説明の追加
   - 使用例の追加

2. **バグ修正**
   - 問題の報告と修正
   - テストの追加

3. **新機能開発**
   - 機能提案
   - 実装とテスト

**開始方法:**
1. [コントリビューションガイド](../developer-guide/contributing.md) を確認
2. Issueで提案・相談
3. フォーク→開発→プルリクエスト

---

**❓ 他にご質問がある場合は、[GitHub Discussions](https://github.com/driller/antipattern-guard2/discussions) でお気軽にお尋ねください！**