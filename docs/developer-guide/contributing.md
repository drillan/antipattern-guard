# コントリビューションガイド

**Antipattern Guardへの貢献方法**

Antipattern Guardプロジェクトへのコントリビュートを歓迎します！このガイドでは、効果的にプロジェクトに貢献する方法を説明します。

## 🤝 コントリビュートの方法

### コントリビュートできる領域

1. **バグ修正**: 問題の報告と修正
2. **新機能開発**: 機能要求の実装
3. **ドキュメント改善**: 説明の追加・改善
4. **テスト追加**: テストカバレッジの向上
5. **パフォーマンス改善**: 処理速度・メモリ使用量の最適化
6. **ユーザビリティ向上**: CLI・出力の改善

### 難易度別コントリビュート

#### 🟢 初心者向け（Good First Issue）
- ドキュメントの誤字修正
- コード例の追加
- エラーメッセージの改善
- テストケースの追加

#### 🟡 中級者向け
- 新しいCLIオプションの追加
- 出力フォーマットの改善
- キャッシュ機能の拡張
- ルール検証機能の強化

#### 🔴 上級者向け
- 新しいClaudeモデルの対応
- アーキテクチャの改善
- パフォーマンスの最適化
- セキュリティ強化

## 📝 開始前の準備

### 1. Issue の確認・作成

**既存Issueの確認:**
- [Open Issues](https://github.com/driller/antipattern-guard2/issues) を確認
- `good-first-issue` ラベルの付いたものから開始推奨
- 取り組む前にコメントで意思表示

**新しいIssue作成:**
```markdown
## 概要
[問題の概要を簡潔に説明]

## 現在の動作
[現在どうなっているか]

## 期待される動作
[どうなってほしいか]

## 再現手順
1. [手順1]
2. [手順2]
3. [問題が発生]

## 環境情報
- OS: [macOS 14.0]
- Python: [3.12.0]
- antipattern-guard: [0.0.2]
- uv: [0.4.0]

## 追加情報
[関連する情報があれば]
```

### 2. Development Discussion

大きな変更を行う前は、[Discussions](https://github.com/driller/antipattern-guard2/discussions) で相談することを推奨します。

## 🛠️ 開発環境の構築

### 基本セットアップ

```bash
# 1. リポジトリをフォーク
# GitHub上でForkボタンをクリック

# 2. ローカルにクローン
git clone https://github.com/YOUR_USERNAME/antipattern-guard2.git
cd antipattern-guard2

# 3. 開発環境セットアップ
uv sync --dev

# 4. 開発用の追加依存関係インストール
uv add --dev pytest pytest-cov mypy ruff pre-commit

# 5. pre-commit設定
uv run pre-commit install
```

### 開発用設定

```bash
# 開発モードでのインストール
uv pip install -e .

# 設定確認
uv run antipattern --version

# テスト実行確認
uv run pytest
```

## 🔄 開発ワークフロー

### ブランチ戦略

```bash
# メインブランチから最新を取得
git checkout main
git pull upstream main

# 機能ブランチ作成
git checkout -b feature/your-feature-name
# または
git checkout -b fix/issue-number-description
```

### ブランチ命名規則

- **機能追加**: `feature/description`
- **バグ修正**: `fix/issue-number-description`
- **ドキュメント**: `docs/description`
- **リファクタリング**: `refactor/description`
- **テスト**: `test/description`

**例:**
```bash
git checkout -b feature/add-model-selection
git checkout -b fix/123-timeout-error
git checkout -b docs/update-installation-guide
```

### 開発プロセス

#### 1. コード変更

**品質基準遵守:**
- CLAUDE.mdの規約に従う
- 型ヒントを必須で追加
- エラーハンドリングを適切に実装
- テストを同時に作成

```python
# 良い例: 型ヒント付き、適切なエラーハンドリング
def analyze_file(file_path: Path, rules: List[Path]) -> AnalysisResult:
    """ファイルを分析してアンチパターンを検出する

    Args:
        file_path: 分析対象ファイルパス
        rules: 適用するルールファイルのリスト

    Returns:
        分析結果

    Raises:
        FileNotFoundError: ファイルが存在しない場合
        ValueError: ルールファイルが無効な場合
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not rules:
        raise ValueError("At least one rule file is required")

    # 実装...
```

#### 2. テスト作成

**テスト要件:**
- 新機能には必ずテストを追加
- バグ修正時は再現テストを作成
- テストカバレッジ90%以上を維持

```python
# tests/test_analyzer.py
import pytest
from pathlib import Path
from antipattern_guard.core.analyzer import analyze_file
from antipattern_guard.core.models import AnalysisResult

class TestAnalyzer:
    def test_analyze_file_success(self, tmp_path):
        """正常なファイル分析のテスト"""
        # テストファイル作成
        test_file = tmp_path / "test.py"
        test_file.write_text("def test(): return data if data else 'default'")

        rule_file = tmp_path / "rule.md"
        rule_file.write_text("# Test Rule\nDetect default values")

        # 分析実行
        result = analyze_file(test_file, [rule_file])

        # 検証
        assert isinstance(result, AnalysisResult)
        assert result.file_path == test_file
        assert len(result.violations) >= 0

    def test_analyze_file_not_found(self, tmp_path):
        """ファイル未存在時のエラーテスト"""
        nonexistent_file = tmp_path / "nonexistent.py"
        rule_file = tmp_path / "rule.md"
        rule_file.write_text("# Test Rule")

        with pytest.raises(FileNotFoundError):
            analyze_file(nonexistent_file, [rule_file])

    def test_analyze_file_no_rules(self, tmp_path):
        """ルールファイル未指定時のエラーテスト"""
        test_file = tmp_path / "test.py"
        test_file.write_text("print('hello')")

        with pytest.raises(ValueError, match="At least one rule file is required"):
            analyze_file(test_file, [])
```

#### 3. 品質チェック

**コミット前必須チェック:**
```bash
# 型チェック
uv run mypy src/

# リンティング
uv run ruff check .

# フォーマット
uv run ruff format .

# テスト実行
uv run pytest

# カバレッジ確認
uv run pytest --cov=antipattern_guard --cov-report=term-missing

# 全チェック一括実行
uv run pre-commit run --all-files
```

#### 4. コミットとプッシュ

**コミットメッセージ規約:**
```bash
# 基本形式
type(scope): description

# 例
feat(cli): add --model option for Claude model selection
fix(cache): resolve cache corruption issue
docs(readme): update installation instructions
test(analyzer): add edge case tests for file processing
refactor(core): simplify error handling logic
```

**タイプ一覧:**
- `feat`: 新機能
- `fix`: バグ修正
- `docs`: ドキュメント
- `test`: テスト
- `refactor`: リファクタリング
- `perf`: パフォーマンス改善
- `chore`: その他の変更

**コミット例:**
```bash
git add .
git commit -m "feat(cli): add support for custom system prompts

- Add --system-prompt and --system-prompt-file options
- Update help text and documentation
- Add validation for prompt file existence
- Include tests for new functionality"

git push origin feature/custom-system-prompts
```

## 📋 プルリクエストの作成

### PR テンプレート

```markdown
## 概要
[変更内容の概要を記述]

## 変更内容
- [具体的な変更点1]
- [具体的な変更点2]
- [具体的な変更点3]

## 関連Issue
Closes #[issue番号]

## テスト
- [ ] 新しいテストを追加済み
- [ ] 既存のテストが全て通過
- [ ] マニュアルテストを実施済み

## チェックリスト
- [ ] コードが規約に準拠している
- [ ] 型チェックが通過している
- [ ] ドキュメントが更新されている
- [ ] CHANGELOG.mdが更新されている（必要に応じて）

## スクリーンショット・実行例
[実際の動作確認がある場合]
```

### PR作成手順

1. **GitHub上でPR作成**
   - フォークしたリポジトリからオリジナルへのPR
   - タイトルは明確で簡潔に
   - ラベルを適切に付与

2. **レビュー対応**
   - 指摘事項には迅速に対応
   - 議論がある場合は建設的に対話
   - 必要に応じて追加コミット

3. **マージ準備**
   - CIが全て通過していることを確認
   - コンフリクトがないことを確認

## 🧪 テスト指針

### テスト分類

#### 単体テスト
- 各モジュール・関数の個別テスト
- モックを活用した独立性確保
- エッジケース・エラーケースのカバー

```python
def test_rule_processor_empty_rules():
    """空のルールリストの処理テスト"""
    processor = RuleProcessor()
    with pytest.raises(ValueError, match="No rules provided"):
        processor.process([])
```

#### 統合テスト
- 複数モジュール間の連携テスト
- 実際のファイル・設定を使用
- E2Eシナリオの検証

```python
def test_end_to_end_analysis(tmp_path):
    """エンドツーエンド分析テスト"""
    # テスト環境セットアップ
    setup_test_project(tmp_path)

    # CLI実行
    result = runner.invoke(cli, ['check', str(tmp_path / 'src'), '--rules', str(tmp_path / 'rules')])

    # 結果検証
    assert result.exit_code == 0
    assert "violations found" in result.output
```

#### パフォーマンステスト
- 実行時間の測定
- メモリ使用量の確認
- 大量ファイルでの動作確認

```python
def test_performance_large_project(benchmark):
    """大量ファイルでのパフォーマンステスト"""
    def analyze_large_project():
        return analyze_directory(LARGE_PROJECT_PATH, RULE_FILES)

    result = benchmark(analyze_large_project)
    assert benchmark.stats['mean'] < 60.0  # 60秒以内
```

### テスト実行

```bash
# 基本テスト実行
uv run pytest

# 詳細出力
uv run pytest -v

# カバレッジ付き
uv run pytest --cov=antipattern_guard --cov-report=html

# 特定のテストのみ
uv run pytest tests/test_cli.py::test_check_command

# パフォーマンステスト
uv run pytest --benchmark-only

# 並列実行
uv run pytest -n auto
```

## 📚 ドキュメント貢献

### ドキュメント改善

1. **誤字・脱字の修正**
2. **説明の明確化**
3. **新しい使用例の追加**
4. **翻訳（将来的に）**

### ドキュメント構造

```
docs/
├── user-guide/         # ユーザー向けガイド
├── developer-guide/    # 開発者向けガイド
├── api-reference/      # APIリファレンス
├── specs/             # 技術仕様
└── operations/        # 運用ガイド
```

### ドキュメント作成・編集

```bash
# ドキュメント編集
vim docs/user-guide/new-guide.md

# ビルド確認
cd docs
uv run make html

# ブラウザで確認
open _build/html/index.html
```

## 🏷️ Issue・PR ラベル

### Issue ラベル
- `bug`: バグ報告
- `enhancement`: 機能要求
- `documentation`: ドキュメント関連
- `good-first-issue`: 初心者向け
- `help-wanted`: コントリビューター募集
- `question`: 質問
- `wontfix`: 対応しない

### PR ラベル
- `ready-for-review`: レビュー準備完了
- `work-in-progress`: 作業中
- `breaking-change`: 破壊的変更
- `needs-tests`: テスト追加必要
- `needs-docs`: ドキュメント更新必要

## 🚀 リリースプロセス

### バージョニング

Semantic Versioning (SemVer) を採用:
- **MAJOR**: 破壊的変更
- **MINOR**: 機能追加（後方互換)
- **PATCH**: バグ修正

現在は開発段階のため `0.0.x` を維持。

### リリース手順

1. **変更内容の整理**
2. **CHANGELOG.md更新**
3. **バージョンタグ作成**
4. **PyPIへの公開**（メンテナーのみ）

## 📞 コミュニケーション

### 連絡方法

1. **GitHub Issues**: バグ報告・機能要求
2. **GitHub Discussions**: 一般的な質問・議論
3. **プルリクエスト**: コード関連の議論

### コミュニケーション指針

- **建設的で敬意ある対話**
- **明確で具体的な情報提供**
- **オープンで透明性のある議論**
- **多様性と包容性の尊重**

## 🎯 コントリビューターへの感謝

### 認証システム

- README.mdのContributorsセクションに名前を記載
- 大きな貢献については、リリースノートで特別に言及
- GitHub Profileでの貢献の可視化

### 継続的な関わり

- 定期的なメンテナー招待
- 重要な決定への意見参加
- 技術仕様策定への参画

---

**🤝 コントリビュート準備完了！**

質問やサポートが必要な場合は、[GitHub Discussions](https://github.com/driller/antipattern-guard2/discussions) でお気軽にお尋ねください。あなたの貢献をお待ちしています！