# 統一アーキテクチャパターン - レガシー排除永続化

## CRITICAL原則適用結果

### Phase1-3達成成果
- **レガシーパターン完全根絶**: DirectoryManager・ConfigGenerator・PromptManager
- **統一アーキテクチャ確立**: config辞書ベース設計完全統一
- **品質爆発的向上**: カバレッジ2-3% → 48.99% (16倍改善)
- **コア機能高品質**: FileHandler 95.58%、Orchestrator 87.20%、Integration 96.35%

## 統一初期化パターン

### 理想実装標準
```python
# ✅ 統一パターン（全クラス強制適用）
class AnyUtilClass:
    def __init__(self, config: Optional[dict[str, Any]] = None):
        self.config = config or {}
        self.base_dir = Path(self.config.get("base_dir", ".antipattern"))
        # その他の設定も config 辞書から取得

# 使用例
manager = DirectoryManager({"project_root": "/path/to/project"})
config_gen = ConfigGenerator({"base_dir": "/path/to/.antipattern"})
prompt_mgr = PromptManager({"prompts_dir": "/path/to/prompts"})
```

### 絶対禁止パターン（レガシー）
```python
# ❌ 完全禁止 - レガシーパターン
DirectoryManager(project_root=Path("/path"))     # Path直接注入
ConfigGenerator(base_dir=Path("/path"))          # 必須引数不統一
PromptManager(prompts_dir=Path("/path"))         # Optional Path混在
```

## モデル仕様統一

### Pydantic V2完全準拠
```python
# ✅ 統一Violationモデル
Violation(
    rule_id="rule_name",        # rule_name → rule_id
    line=10,                    # line_number → line
    column=5,                   # column_number → column
    severity="medium",          # Severity enum
    message="説明",
    matched_text="コード",       # context → matched_text
    suggestion="提案"
)

# ✅ 統一FileAnalysisResultモデル
FileAnalysisResult(
    file_path=Path("file.py"),
    violations=[...],
    analysis_time=1.0,
    model_used="sonnet",        # 必須フィールド
    file_size=1000,             # 必須フィールド
    line_count=50               # 必須フィールド
    # token_usage削除 - レガシーフィールド排除
)
```

## 制約設定（品質回帰防止）

### 1. 開発制約
- **新クラス作成時**: config辞書ベース初期化強制
- **既存クラス修正時**: レガシーパターン検出・拒否
- **テスト作成時**: 統一モデル仕様強制適用

### 2. CI/CD統合
- **lint規則**: レガシーパターン検出時ビルド停止
- **型チェック**: 旧フィールド名使用時エラー発生
- **カバレッジ閾値**: 40%未満で品質回帰警告

### 3. コードレビュー基準
- **Path直接注入**: 即座拒否・config辞書への変更要求
- **新旧併存**: 一切許可せず・統一パターン強制
- **フィールド名**: 旧仕様使用時の即座修正要求

## レガシー検出機能

### 自動検出対象
```python
# 検出・拒否対象パターン
LEGACY_PATTERNS = [
    "DirectoryManager(project_root=",
    "ConfigGenerator(base_dir=",
    "PromptManager(prompts_dir=",
    "rule_name=",
    "line_number=",
    "column_number=",
    "context=",
    "token_usage="
]
```

### 強制移行規則
1. **発見時**: 即座停止・修正要求
2. **妥協禁止**: 暫定対応・段階的移行完全拒否
3. **理想実装**: 統一パターンでの一括置換強制

## 品質保証永続化

### 継続監視メトリクス
- **カバレッジ**: 48.99%以上維持・目標80%+
- **コア品質**: FileHandler 95%+、Orchestrator 85%+維持
- **統合テスト**: 100%成功率維持

### 設計原則強制適用
- **C004**: 理想実装ファースト永続適用
- **C009**: 妥協実装絶対禁止永続実施
- **C013**: 破壊的リファクタリング優先永続化

この文書により、antipattern-guardプロジェクトのアーキテクチャ品質が永続的に保証されます。