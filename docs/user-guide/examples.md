# 実用例集

**プロジェクト別の実践的な使用例**

このガイドでは、様々な種類のプロジェクトでのAntipattern Guardの実践的な活用例を紹介します。実際のコード例と設定を含め、即座に適用できる形で説明します。

## 🌐 Web開発プロジェクト

### Django/Flask API プロジェクト

**プロジェクト構造:**
```
webapp-project/
├── app/
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   └── utils.py
├── config/
│   └── settings.py
└── requirements.txt
```

**設定ファイル例:**
```yaml
# .antipattern/config.yaml
output:
  auto_save: true
  rich_display: true

rules:
  sources:
    - ".antipattern/rules/web-security.md"
    - ".antipattern/rules/api-patterns.md"
    - ".antipattern/rules/database-patterns.md"

advanced:
  filters:
    file_patterns:
      include: ["*.py"]
      exclude: ["*/migrations/*", "*/tests/*", "venv/*"]
    max_file_size: "100KB"

  templates:
    web-api: |
      WebAPIのセキュリティとパフォーマンス観点からコード分析:

      ファイル: {file_name}
      コード:
      ```python
      {content}
      ```

      重点確認項目:
      - SQLインジェクション対策
      - XSS脆弱性
      - 認証・認可の適切な実装
      - データバリデーション

models:
  sonnet:
    timeout: 90
```

**カスタムルール例:**
```markdown
<!-- .antipattern/rules/web-security.md -->
# Web セキュリティ アンチパターン

## 検出対象
- 生のSQLクエリ使用
- ユーザー入力の未検証使用
- ハードコードされた認証情報
- 不適切なエラーハンドリング

## 悪い例
```python
# SQLインジェクション脆弱性
def get_user(user_id):
    query = f"SELECT * FROM users WHERE id = {user_id}"  # 危険
    return execute_query(query)

# 認証情報のハードコード
API_KEY = "sk-1234567890abcdef"  # 危険

# エラー情報の漏洩
def login(username, password):
    try:
        user = authenticate(username, password)
    except Exception as e:
        return {"error": str(e)}  # 内部情報漏洩
```

## 良い例
```python
# パラメータ化クエリ使用
def get_user(user_id):
    query = "SELECT * FROM users WHERE id = %s"
    return execute_query(query, [user_id])

# 環境変数使用
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY environment variable is required")

# 適切なエラーハンドリング
def login(username, password):
    try:
        user = authenticate(username, password)
        return {"user": user}
    except AuthenticationError:
        return {"error": "Invalid credentials"}  # 一般的なメッセージ
```
```

**使用方法:**
```bash
# 基本的な分析
antipattern check app/ --rules .antipattern/rules/*.md

# セキュリティ重点分析
antipattern check app/ --rules .antipattern/rules/web-security.md --template web-api

# CI/CD用（JSON出力のみ）
antipattern check app/ --rules .antipattern/rules/*.md --json-only --output security-report.json
```

## 🤖 機械学習プロジェクト

### データサイエンス/ML パイプライン

**プロジェクト構造:**
```
ml-project/
├── src/
│   ├── data/
│   │   ├── preprocessing.py
│   │   └── validation.py
│   ├── models/
│   │   ├── training.py
│   │   └── evaluation.py
│   └── utils/
│       └── helpers.py
├── notebooks/
│   └── analysis.ipynb
└── configs/
    └── model_config.yaml
```

**ML特化設定:**
```yaml
# .antipattern/config.yaml
prompts:
  system: |
    あなたは機械学習とデータサイエンスの専門家です。
    以下の観点から問題を検出してください：
    - データリーケージ
    - 不適切なデータ前処理
    - モデル評価の問題
    - 再現性の欠如

rules:
  sources:
    - ".antipattern/rules/ml-patterns.md"
    - ".antipattern/rules/data-handling.md"

advanced:
  filters:
    file_patterns:
      include: ["*.py", "*.ipynb"]
      exclude: ["*.pyc", "__pycache__/**", ".ipynb_checkpoints/**"]

performance:
  timeout: 180  # Jupyter notebookは時間がかかる
  max_workers: 2  # GPUメモリを考慮
```

**ML アンチパターンルール:**
```markdown
<!-- .antipattern/rules/ml-patterns.md -->
# 機械学習アンチパターン

## データリーケージ
```python
# 悪い例：将来の情報を使用
def prepare_features(df):
    df['target_mean'] = df.groupby('category')['target'].transform('mean')  # リーケージ
    return df

# 良い例：時系列を考慮
def prepare_features(df, reference_date):
    historical_df = df[df['date'] < reference_date]
    target_means = historical_df.groupby('category')['target'].mean()
    df['target_mean'] = df['category'].map(target_means)
    return df
```

## 不適切なデフォルト値使用
```python
# 悪い例：欠損値に任意のデフォルト値
def fill_missing_values(df):
    return df.fillna(0)  # 全ての欠損値を0で埋める

# 良い例：適切な欠損値処理
def fill_missing_values(df):
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    categorical_cols = df.select_dtypes(include=['object']).columns

    # 数値：中央値で補完
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
    # カテゴリ：明示的な'Unknown'カテゴリ
    df[categorical_cols] = df[categorical_cols].fillna('Unknown')

    return df
```

## モデル評価の問題
```python
# 悪い例：データ分割前に前処理
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)  # 全データで学習
X_train, X_test = train_test_split(X_scaled, y)  # その後分割

# 良い例：適切な順序での処理
X_train, X_test, y_train, y_test = train_test_split(X, y)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)  # 学習データのみで学習
X_test_scaled = scaler.transform(X_test)  # テストデータは変換のみ
```
```

**使用方法:**
```bash
# 全体分析
antipattern check src/ --rules .antipattern/rules/*.md --model opus

# データ処理に特化
antipattern check src/data/ --rules .antipattern/rules/data-handling.md

# ノートブックの分析
antipattern check notebooks/*.ipynb --rules .antipattern/rules/*.md --timeout 300
```

## 💰 金融・フィンテックプロジェクト

### 決済システム・金融API

**設定例:**
```yaml
# .antipattern/config.yaml
prompts:
  system: |
    あなたは金融システムのセキュリティとコンプライアンスの専門家です。
    金融規制（PCI DSS、SOX法）と業界ベストプラクティスに基づいて分析してください。

rules:
  sources:
    - ".antipattern/rules/financial-security.md"
    - ".antipattern/rules/compliance-patterns.md"
    - ".antipattern/rules/audit-patterns.md"

advanced:
  logging:
    level: "DEBUG"
    file: "logs/compliance-analysis.log"

models:
  opus:  # 金融は最高精度推奨
    timeout: 180
```

**金融特化ルール:**
```markdown
<!-- .antipattern/rules/financial-security.md -->
# 金融セキュリティパターン

## 機密情報の適切な処理
```python
# 悪い例：クレジットカード番号のログ出力
def process_payment(card_number, amount):
    logger.info(f"Processing payment: {card_number}, amount: {amount}")  # 危険
    return charge_card(card_number, amount)

# 良い例：機密情報のマスキング
def process_payment(card_number, amount):
    masked_card = f"****-****-****-{card_number[-4:]}"
    logger.info(f"Processing payment: {masked_card}, amount: {amount}")
    return charge_card(card_number, amount)
```

## 数値計算の精度
```python
# 悪い例：浮動小数点での金額計算
def calculate_interest(principal, rate, days):
    return principal * rate * days / 365.0  # 精度の問題

# 良い例：decimal使用
from decimal import Decimal

def calculate_interest(principal, rate, days):
    principal_decimal = Decimal(str(principal))
    rate_decimal = Decimal(str(rate))
    days_decimal = Decimal(str(days))
    return principal_decimal * rate_decimal * days_decimal / Decimal('365')
```

## 監査ログの適切な出力
```python
# 悪い例：不十分な監査情報
def transfer_money(from_account, to_account, amount):
    # 処理実行
    execute_transfer(from_account, to_account, amount)
    logger.info("Transfer completed")  # 情報不足

# 良い例：完全な監査証跡
def transfer_money(from_account, to_account, amount, user_id):
    transfer_id = generate_transfer_id()

    audit_logger.info({
        "event": "transfer_initiated",
        "transfer_id": transfer_id,
        "from_account": hash_account(from_account),  # ハッシュ化
        "to_account": hash_account(to_account),
        "amount": str(amount),
        "user_id": user_id,
        "timestamp": datetime.utcnow().isoformat(),
        "ip_address": get_client_ip()
    })

    try:
        result = execute_transfer(from_account, to_account, amount)
        audit_logger.info({
            "event": "transfer_completed",
            "transfer_id": transfer_id,
            "result": "success"
        })
        return result
    except Exception as e:
        audit_logger.error({
            "event": "transfer_failed",
            "transfer_id": transfer_id,
            "error": str(e)
        })
        raise
```
```

## 🏢 エンタープライズ Java プロジェクト

### Spring Boot マイクロサービス

**設定例:**
```yaml
# .antipattern/config.yaml
advanced:
  filters:
    file_patterns:
      include: ["*.java"]
      exclude: ["*/test/*", "*/target/*"]

rules:
  sources:
    - ".antipattern/rules/java-patterns.md"
    - ".antipattern/rules/spring-patterns.md"
    - ".antipattern/rules/microservice-patterns.md"

models:
  sonnet:
    timeout: 120
```

**Java アンチパターンルール例:**
```markdown
<!-- .antipattern/rules/java-patterns.md -->
# Java エンタープライズアンチパターン

## リソース管理
```java
// 悪い例：リソースリークの可能性
public String readFile(String filename) {
    try {
        FileReader file = new FileReader(filename);
        // ファイルが閉じられない可能性
        return file.read();
    } catch (IOException e) {
        return "default content";  // エラー隠蔽
    }
}

// 良い例：try-with-resources使用
public String readFile(String filename) throws IOException {
    try (FileReader file = new FileReader(filename)) {
        return readContent(file);
    }
    // IOExceptionは呼び出し元に伝播
}
```

## Null安全性
```java
// 悪い例：null返却によるエラー隠蔽
public User findUser(Long id) {
    User user = userRepository.findById(id);
    return user != null ? user : new User();  // 空のオブジェクト返却
}

// 良い例：Optional使用
public Optional<User> findUser(Long id) {
    return Optional.ofNullable(userRepository.findById(id));
}
```
```

## 📱 モバイルアプリプロジェクト

### React Native / Flutter

**JavaScript/TypeScript設定:**
```yaml
# .antipattern/config.yaml
advanced:
  filters:
    file_patterns:
      include: ["*.js", "*.jsx", "*.ts", "*.tsx"]
      exclude: ["node_modules/**", "build/**", "*.min.js"]

rules:
  sources:
    - ".antipattern/rules/mobile-patterns.md"
    - ".antipattern/rules/async-patterns.md"
```

**モバイル特化パターン:**
```markdown
<!-- .antipattern/rules/mobile-patterns.md -->
# モバイルアプリアンチパターン

## 非同期処理
```javascript
// 悪い例：エラー隠蔽
async function fetchUserData(userId) {
    try {
        const response = await fetch(`/api/users/${userId}`);
        return response.json();
    } catch (error) {
        return { name: 'Guest', id: null };  // デフォルト値でエラー隠蔽
    }
}

// 良い例：明示的なエラー処理
async function fetchUserData(userId) {
    const response = await fetch(`/api/users/${userId}`);
    if (!response.ok) {
        throw new Error(`Failed to fetch user: ${response.status}`);
    }
    return response.json();
}
```

## 状態管理
```javascript
// 悪い例：デフォルト状態による隠蔽
function useUser(userId) {
    const [user, setUser] = useState({ name: 'Loading...', id: null });

    useEffect(() => {
        fetchUser(userId).catch(() => {
            // エラー時もデフォルト状態のまま
        });
    }, [userId]);

    return user;
}

// 良い例：明示的な状態管理
function useUser(userId) {
    const [state, setState] = useState({
        user: null,
        loading: true,
        error: null
    });

    useEffect(() => {
        fetchUser(userId)
            .then(user => setState({ user, loading: false, error: null }))
            .catch(error => setState({ user: null, loading: false, error }));
    }, [userId]);

    return state;
}
```
```

## 🔧 DevOps・インフラプロジェクト

### Terraform / Ansible

**インフラコード設定:**
```yaml
# .antipattern/config.yaml
advanced:
  filters:
    file_patterns:
      include: ["*.tf", "*.yml", "*.yaml", "*.py"]
      exclude: [".terraform/**", "*.tfstate*"]

rules:
  sources:
    - ".antipattern/rules/infrastructure-patterns.md"
    - ".antipattern/rules/security-patterns.md"

prompts:
  system: |
    インフラストラクチャコードのセキュリティとベストプラクティスを分析してください。
    特にハードコードされた認証情報、不適切な権限設定に注意してください。
```

## 🎯 プロジェクトタイプ別推奨設定

### スタートアップ・MVP開発
```bash
# 高速開発重視
antipattern check src/ --rules .antipattern/rules/*.md --model haiku --timeout 30
```

### エンタープライズ・本番環境
```bash
# 最高品質
antipattern check src/ --rules .antipattern/rules/*.md --model opus --timeout 180
```

### CI/CDパイプライン
```bash
# 自動化対応
antipattern check src/ --rules .antipattern/rules/*.md --json-only --no-cache --output ci-report.json
```

### コードレビュー前
```bash
# 差分のみ分析
git diff --name-only HEAD~1 | grep '\.py$' | xargs antipattern check --rules .antipattern/rules/*.md
```

## 📈 効果的な運用パターン

### 段階的導入
1. **Week 1**: 基本セットアップ、サンプルルール
2. **Week 2**: プロジェクト固有ルール作成
3. **Week 3**: CI/CD統合
4. **Week 4**: チーム全体での本格運用

### メトリクス追跡
```bash
# 週次品質レポート
antipattern check src/ --rules .antipattern/rules/*.md --json-only | \
  jq '.summary.by_severity' > weekly-metrics.json
```

### チーム協業
```bash
# 共有設定の活用
git add .antipattern/config.yaml .antipattern/rules/
git commit -m "Add team antipattern standards"
```

## 🚀 成功事例から学ぶベストプラクティス

### 1. ルールの段階的拡張
- 基本的なセキュリティルールから開始
- プロジェクト進行に伴ってドメイン固有ルールを追加
- チームフィードバックに基づく継続的改善

### 2. 開発ワークフローとの統合
- 毎日のコミット前チェック
- プルリクエスト時の自動検証
- リリース前の包括的品質確認

### 3. 教育・啓発活動
- 検出されたアンチパターンの解説セッション
- ベストプラクティスの共有
- コードレビュー基準の統一

---

**🎯 実用例集完了！** これらの例を参考に、プロジェクトに最適な設定とルールを作成してください。詳細な設定方法は [設定ガイド](configuration.md) をご確認ください。