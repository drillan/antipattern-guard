# antipattern-guard 仕様書

このディレクトリには、antipattern-guard プロジェクトの各種仕様書が含まれています。

## 仕様書構成

### プロダクト仕様 (`product/`)
- [`overview.md`](product/overview.md) - プロジェクト概要、目標、背景 ✅
- [`requirements.md`](product/requirements.md) - 機能要件・非機能要件 ✅

### 技術仕様 (`technical/`)
- [`architecture.md`](technical/architecture.md) - システムアーキテクチャ設計 ✅
- [`api.md`](technical/api.md) - CLI API仕様とインターフェース定義 ✅
- [`implementation.md`](technical/implementation.md) - 実装詳細とガイドライン ✅
- [`samples.md`](technical/samples.md) - サンプルプロジェクト仕様・品質基準・テスト戦略 ✅

## 仕様書の読み方

1. **プロジェクト理解**: まず [`product/overview.md`](product/overview.md) でプロジェクト全体を把握
2. **要件理解**: [`product/requirements.md`](product/requirements.md) で機能要件を確認
3. **設計理解**: [`technical/architecture.md`](technical/architecture.md) でアーキテクチャを理解
4. **実装準備**: [`technical/api.md`](technical/api.md) と [`technical/implementation.md`](technical/implementation.md) で実装詳細を確認
5. **品質保証**: [`technical/samples.md`](technical/samples.md) でサンプル品質基準・テスト戦略を確認

## 仕様書更新ルール

- 仕様変更は必ずこれらのドキュメントを最初に更新
- 実装前に関係者による仕様レビューを実施
- 実装完了後、仕様と実装の整合性を確認
- API・実装変更時は `samples/` の同期更新を実施（[`technical/samples.md`](technical/samples.md) 参照）

## バージョン管理

各仕様書は Git で管理され、重要な変更はタグ付けされます。