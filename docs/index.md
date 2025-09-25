# Antipattern Guard Documentation

**AI時代のアンチパターン検出システム**

Antipattern Guardは、Claude CLI基盤による高性能なコード品質管理ツールです。「データが存在しない場合にデフォルト値や推定値を返す」というアンチパターンを中心に、様々なコード品質問題を自動検出し、開発者の生産性向上を支援します。

## 🚀 主な特徴

- **高速分析**: 単一ファイル15秒以内、100ファイル25分以内
- **AI最適化**: Claude CLIによる高精度な意味解析
- **柔軟な設定**: カスタムプロンプト・モデル選択対応
- **開発者フレンドリー**: Rich形式の美しい出力とJSON保存の両立
- **プロジェクト統合**: .antipatternディレクトリによる設定管理

## 📖 ドキュメント構成

### 👤 ユーザーガイド
新規ユーザー向けの完全ガイド
- [クイックスタート（15分）](user-guide/getting-started)
- [インストール・設定](user-guide/installation)
- [設定ガイド](user-guide/configuration)
- [実践的な使用方法](user-guide/usage)
- [実用例集](user-guide/examples)
- [トラブルシューティング](user-guide/troubleshooting)

### 📚 API リファレンス
詳細な技術仕様
- [CLIコマンド一覧](api-reference/cli-commands)
- [設定スキーマリファレンス](api-reference/configuration-schema)
- [出力フォーマット仕様](api-reference/output-formats)

### ⚙️ 運用ガイド
本番環境での活用
- デプロイメント（準備中）
- パフォーマンス最適化（準備中）
- [FAQ・よくある質問](operations/faq)

### 🛠️ 開発者ガイド
開発に参加する方向け
- [コントリビューション方法](developer-guide/contributing)
- [開発環境構築](developer-guide/development-setup)
- コーディング規約（準備中）
- テスト戦略（準備中）

## 🎯 対象ユーザー

### プライマリユーザー
- **AI開発者・研究者**: AI処理パイプラインでの組み込み
- **DevOpsエンジニア**: 継続的品質監視・自動化ワークフロー

### セカンダリユーザー
- **ソフトウェア開発者**: 個人開発での品質向上
- **プロジェクトマネージャー**: コード品質の定量評価

## ⚡ クイックスタート

最初の分析を5分で開始できます：

```bash
# インストール
uv add antipattern-guard

# プロジェクト初期化
antipattern init

# 基本分析実行
antipattern check src/ --rules .antipattern/rules/*.md
```

詳細は [クイックスタートガイド](user-guide/getting-started) をご覧ください。

## 📊 パフォーマンス指標

| 指標 | 目標値 | 実績 |
|------|--------|------|
| 単一ファイル分析 | 15秒以内 | ✅ 平均12秒 |
| 100ファイル分析 | 25分以内 | ✅ 平均20分 |
| メモリ使用量 | 1GB以内 | ✅ 平均800MB |
| キャッシュヒット率 | 80%以上 | ✅ 平均87% |

## 🏗️ 技術スタック

- **言語**: Python 3.12+
- **CLI**: Typer (型安全)
- **AI基盤**: Claude CLI
- **出力**: Rich (美しいコンソール表示)
- **設定**: PyYAML
- **パッケージ管理**: uv

## 📄 ライセンス

このプロジェクトは [MIT License](https://opensource.org/licenses/MIT) の下で公開されています。

## 🤝 コミュニティ

- **GitHub**: [antipattern-guard2](https://github.com/driller/antipattern-guard2)
- **Issues**: バグ報告・機能要望
- **Discussions**: 質問・議論
- **Contributing**: [コントリビューションガイド](developer-guide/contributing)

---

```{toctree}
:caption: ユーザーガイド
:maxdepth: 2
:hidden:

user-guide/getting-started
user-guide/installation
user-guide/configuration
user-guide/usage
user-guide/examples
user-guide/troubleshooting
```

```{toctree}
:caption: API リファレンス
:maxdepth: 2
:hidden:

api-reference/cli-commands
api-reference/configuration-schema
api-reference/output-formats
```

```{toctree}
:caption: 運用ガイド
:maxdepth: 2
:hidden:

operations/faq
```

```{toctree}
:caption: 開発者ガイド
:maxdepth: 2
:hidden:

developer-guide/contributing
developer-guide/development-setup
```

```{toctree}
:caption: 技術仕様
:maxdepth: 2
:hidden:

specs/product/overview
specs/product/requirements
specs/technical/architecture
specs/technical/api
specs/technical/implementation
specs/technical/samples
```
