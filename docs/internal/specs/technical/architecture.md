# アーキテクチャ設計仕様書

## アーキテクチャ概要

antipattern-guard は**Claude CLI基盤のシンプルアーキテクチャ**により、直接的なAI分析処理と最適なパフォーマンスを実現します。

## 設計原則

### 1. Simplicity-First Architecture
- **単一責任の原則**: 各モジュールは1つの明確な責任を持つ
- **状態レス設計**: 複雑な状態管理を完全排除
- **最小依存**: 必要最小限の外部ライブラリのみ使用

### 2. Performance-First Design
- **Claude CLI直接呼び出し**: シンプルで高効率な分析処理
- **ワンパス処理**: ファイル全体の一括処理による最適化
- **並列処理**: 複数ファイルの同時分析

### 3. AI-Integration Optimized
- **JSON-First出力**: AI処理チェーンに最適化
- **構造化データ**: 機械処理に適したフォーマット
- **プロンプト最適化**: トークン効率を重視

## システム全体構成

```
┌─────────────────────────────────────────────────────────────┐
│                    antipattern-guard                        │
├─────────────────────────────────────────────────────────────┤
│  CLI Layer (typer)                                         │
│  ├─ Command Parser                                          │
│  ├─ Option Validation                                       │
│  └─ Output Formatter                                        │
├─────────────────────────────────────────────────────────────┤
│  Core Engine Layer                                         │
│  ├─ Analysis Orchestrator                                   │
│  ├─ Rule Processor (from legacy)                           │
│  └─ Result Aggregator                                       │
├─────────────────────────────────────────────────────────────┤
│  Integration Layer                                          │
│  ├─ Claude CLI Interface                                    │
│  ├─ Prompt Builder                                          │
│  └─ Model Selector                                          │
├─────────────────────────────────────────────────────────────┤
│  Data Layer                                                │
│  ├─ Cache Manager (from legacy)                            │
│  ├─ Rule Compressor (from legacy)                          │
│  └─ File Handler                                            │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│                External Dependencies                        │
├─────────────────────────────────────────────────────────────┤
│  Claude CLI (claude)                                       │
│  ├─ Model: haiku/sonnet/opus                               │
│  ├─ System Prompt Support                                   │
│  └─ JSON Output Format                                      │
└─────────────────────────────────────────────────────────────┘
```

## コアモジュール設計

### 1. CLI Layer (`cli.py`)

**責任**: ユーザーインターフェースと入力検証

```python
# typerベースのCLI実装
@app.command()
def check(
    path: Annotated[Path, typer.Argument()],
    rules: Annotated[List[Path], typer.Option()],
    model: Annotated[Optional[str], typer.Option()] = None,
    system_prompt: Annotated[str, typer.Option()] = None,
    json_output: bool = True,  # デフォルトJSON
    **kwargs
) -> None:
    """ファイル分析実行"""
    pass
```

**主要機能**:
- コマンドライン引数の解析・検証
- 設定ファイルの読み込み
- エラーハンドリングと結果表示

### 2. Analysis Orchestrator (`core/analyzer.py`)

**責任**: 分析プロセスの統合管理

```python
class AnalysisOrchestrator:
    """分析プロセスの中央制御"""

    def __init__(self, config: Config):
        self.claude_interface = ClaudeInterface(config)
        self.rule_processor = RuleProcessor()
        self.cache_manager = CacheManager()

    async def analyze_file(self, file_path: Path, rules: List[Path]) -> AnalysisResult:
        """単一ファイル分析"""
        # 1. キャッシュチェック
        cache_key = self._generate_cache_key(file_path, rules)
        if cached := self.cache_manager.get(cache_key):
            return cached

        # 2. ルール処理（圧縮・最適化）
        processed_rules = await self.rule_processor.process(rules)

        # 3. Claude CLI実行
        result = await self.claude_interface.analyze(file_path, processed_rules)

        # 4. 結果キャッシュ
        self.cache_manager.set(cache_key, result)

        return result

    async def analyze_directory(self, dir_path: Path, rules: List[Path]) -> List[AnalysisResult]:
        """ディレクトリ並列分析"""
        files = self._discover_files(dir_path)

        # 並列実行（CPUコア数に応じて調整）
        semaphore = asyncio.Semaphore(os.cpu_count())
        tasks = [self._analyze_with_semaphore(semaphore, f, rules) for f in files]

        return await asyncio.gather(*tasks)
```

### 3. Claude CLI Interface (`integration/claude_cli.py`)

**責任**: Claude CLIとの直接連携

```python
class ClaudeInterface:
    """Claude CLI直接呼び出しインターフェース"""

    def __init__(self, config: Config):
        self.model = config.model
        self.system_prompt = config.system_prompt
        self.timeout = config.timeout
        self._validate_cli_availability()

    async def analyze(self, file_path: Path, rules: ProcessedRules) -> AnalysisResult:
        """Claude CLI経由分析実行"""

        # 1. プロンプト構築
        prompt = self.prompt_builder.build(
            file_content=file_path.read_text(),
            rules=rules,
            template=self.config.template
        )

        # 2. Claude CLI実行
        cmd = [
            "claude",
            "-p", prompt,
            "--output-format", "json"
        ]

        if self.model:  # modelが指定されている場合のみ追加
            cmd.extend(["--model", self.model])

        if self.system_prompt:
            cmd.extend(["--system-prompt", self.system_prompt])

        # 3. 非同期実行
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            timeout=self.timeout
        )

        stdout, stderr = await process.communicate()

        if process.returncode != 0:
            raise ClaudeAnalysisError(f"Claude CLI failed: {stderr.decode()}")

        # 4. 結果解析
        return self._parse_claude_response(stdout.decode())

    def _parse_claude_response(self, response: str) -> AnalysisResult:
        """Claude応答の解析"""
        # Claude CLIの応答はJSONラッパー形式
        wrapper = json.loads(response)

        if 'result' in wrapper:
            # resultフィールド内のJSONを抽出
            result_text = wrapper['result']
            if '```json' in result_text:
                # Markdown JSONブロックから抽出
                start = result_text.find('```json') + 7
                end = result_text.find('```', start)
                json_content = result_text[start:end].strip()
                return AnalysisResult.from_dict(json.loads(json_content))

        raise ClaudeAnalysisError("Invalid Claude response format")
```

### 4. 継承コンポーネント

既存プロジェクトから価値ある機能を選択的に継承：

#### Rule Processor (`data/rule_processor.py`)
```python
class RuleProcessor:
    """ルール圧縮・処理（既存機能継承）"""

    def __init__(self, compression_enabled: bool = True):
        self.compressor = RuleCompressor() if compression_enabled else None
        self.cache = RuleCache()

    async def process(self, rule_files: List[Path]) -> ProcessedRules:
        """ルールファイルの処理・圧縮"""
        # 既存の圧縮アルゴリズムを使用
        rules_content = [f.read_text() for f in rule_files]

        if self.compressor:
            # 91%トークン削減の圧縮実行
            compressed = self.compressor.compress(rules_content)
            return ProcessedRules(compressed=compressed, original=rules_content)

        return ProcessedRules(original=rules_content)
```

#### Cache Manager (`data/cache_manager.py`)
```python
class CacheManager:
    """分析結果キャッシュ（既存機能継承）"""

    def __init__(self, cache_dir: Path = Path(".antipattern/cache")):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # 既存のJSONキャッシュシステムを継承
        self.json_cache = JSONCacheManager(self.cache_dir)

    def get(self, cache_key: str) -> Optional[AnalysisResult]:
        """キャッシュ取得"""
        return self.json_cache.get_compressed_rule(cache_key)

    def set(self, cache_key: str, result: AnalysisResult) -> None:
        """キャッシュ保存"""
        self.json_cache.store_compressed_rule(cache_key, result)
```

## データフロー

### 単一ファイル分析フロー

```
[ファイルパス] → [キャッシュチェック] → [ルール処理・圧縮]
                      ↓                        ↓
                 [キャッシュヒット]          [プロンプト構築]
                      ↓                        ↓
                 [結果返却] ←─────────── [Claude CLI実行]
                                           ↓
                                      [結果解析・キャッシュ]
                                           ↓
                                      [AnalysisResult]
```

### 複数ファイル分析フロー

```
[ディレクトリ] → [ファイル発見] → [並列分析タスク生成]
                                      ↓
                              [Semaphore制御並列実行]
                                      ↓
                              [個別ファイル分析結果]
                                      ↓
                              [結果集約・統計生成]
                                      ↓
                              [統合AnalysisResult]
```

## ディレクトリ構造

### .antipatternディレクトリ

プロジェクトルートに`.antipattern`ディレクトリを作成し、プロジェクト固有の設定とデータを管理：

```
.antipattern/
├── config.yaml          # プロジェクト設定ファイル
├── rules/               # プロジェクト固有ルール
│   ├── *.md            # Markdownフォーマットルール
│   └── *.yaml          # YAMLフォーマットルール
├── prompts/            # プロンプト管理
│   ├── system.md      # システムプロンプト
│   ├── detection.md   # アンチパターン検出指示
│   └── compression.md # ルール圧縮指示
├── cache/               # キャッシュデータ
│   ├── rules/          # 圧縮ルールレポート
│   │   ├── rule_compression_*.md
│   │   └── compression_summary.md
│   └── analysis/       # 分析結果キャッシュ
│       └── *.json
├── results/            # デフォルト出力先
│   └── YYYY-MM-DD/     # 日付別整理
│       ├── HH-MM-SS_analysis.json
│       └── HH-MM-SS_summary.txt
└── logs/               # デバッグログ・エラー情報
    └── YYYY-MM-DD/     # 日付別整理
        ├── HH-MM-SS_debug.log
        └── HH-MM-SS_error.log  # エラー発生時
```

### ディレクトリ初期化

```python
class DirectoryManager:
    """プロジェクトディレクトリの管理"""

    def __init__(self, project_root: Path = Path.cwd()):
        self.base_dir = project_root / ".antipattern"

    def initialize(self):
        """必要なディレクトリ構造を作成"""
        directories = [
            self.base_dir / "rules",
            self.base_dir / "prompts",
            self.base_dir / "cache" / "rules",
            self.base_dir / "cache" / "analysis",
            self.base_dir / "results",
            self.base_dir / "logs"
        ]
        for dir in directories:
            dir.mkdir(parents=True, exist_ok=True)
```

## 設定管理

### 設定階層

1. **CLIオプション** (最高優先度)
2. **環境変数** (`ANTIPATTERN_*`)
3. **プロジェクト設定** (`.antipattern/config.yaml`)
4. **ユーザー設定** (`~/.antipattern/config.yaml`)
5. **デフォルト値** (コード内定義)

### 設定スキーマ

```yaml
# .antipattern/config.yaml (プロジェクト設定)
# model: "sonnet"  # 省略時はClaude CLIのデフォルトを使用（推奨）

# プロンプト設定 (ファイル参照または直接記述)
prompts:
  system: prompts/system.md       # システムプロンプト
  detection: prompts/detection.md # 検出指示
  compression: prompts/compression.md # 圧縮指示
  # または直接記述:
  # system: |
  #   あなたはセキュリティ専門家です...

output:
  auto_save: true          # 自動的に.antipattern/results/に保存
  rich_display: true       # Rich形式で標準出力

# モデル別設定
models:
  haiku:
    timeout: 30
    max_tokens: 1000
  sonnet:
    timeout: 60
    max_tokens: 2000
  opus:
    timeout: 120
    max_tokens: 4000

# キャッシュ設定
cache:
  enabled: true
  ttl: 3600  # 1時間
  max_size: "1GB"

# プロンプトテンプレート
templates:
  default: |
    以下のコードを分析し、アンチパターンを検出してください。

    ファイル: {file_name}
    ルール: {rules}

    コード:
    ```{language}
    {content}
    ```

  security-focused: |
    セキュリティ観点からコードを分析してください。
    {content}
```

## エラーハンドリング戦略

### エラー分類と対応

1. **CLI実行エラー**
   - Claude CLI未インストール → 明確なインストール指示
   - 認証エラー → 認証設定ガイド表示
   - タイムアウト → リトライ提案

2. **ファイル処理エラー**
   - ファイル未存在 → パス確認提示
   - 読み込み権限 → 権限修正指示
   - ファイルサイズ超過 → 制限値表示

3. **分析エラー**
   - プロンプト構築失敗 → テンプレート確認
   - 結果解析失敗 → Claude応答ログ出力
   - キャッシュエラー → キャッシュクリア提案

### エラーハンドリング実装

```python
class ErrorHandler:
    """統合エラーハンドリング"""

    @staticmethod
    def handle_cli_error(error: subprocess.CalledProcessError) -> str:
        """CLI実行エラーの処理"""
        if error.returncode == 127:
            return "Claude CLI not found. Please install: pip install claude-cli"
        elif "authentication" in error.stderr.decode().lower():
            return "Authentication failed. Run: claude auth login"
        else:
            return f"Claude CLI error: {error.stderr.decode()}"

    @staticmethod
    def handle_file_error(error: Exception, file_path: Path) -> str:
        """ファイル関連エラーの処理"""
        if isinstance(error, FileNotFoundError):
            return f"File not found: {file_path}"
        elif isinstance(error, PermissionError):
            return f"Permission denied: {file_path}"
        else:
            return f"File error: {error}"
```

## パフォーマンス最適化

### 1. 並列処理設計

```python
# CPUコア数に基づく最適な並列度
MAX_CONCURRENT = min(os.cpu_count(), 8)  # 最大8並列

# セマフォによるリソース制御
semaphore = asyncio.Semaphore(MAX_CONCURRENT)

async def analyze_with_limit(file_path: Path) -> AnalysisResult:
    async with semaphore:
        return await analyzer.analyze(file_path)
```

### 2. キャッシュ戦略

- **キーアルゴリズム**: SHA256(file_content + rules_hash)
- **TTL管理**: デフォルト1時間、設定可能
- **LRU排除**: メモリ制限時の古いキャッシュ削除
- **自動無効化**: ファイル変更時のキャッシュクリア

### 3. メモリ最適化

- **ストリーミング処理**: 大ファイルの部分読み込み
- **結果ページング**: 大量結果の分割処理
- **プロンプト最適化**: 不要なコンテキスト削除

## 拡張性設計

### プラグインアーキテクチャ（将来拡張）

```python
class AnalysisPlugin:
    """プラグインベースクラス"""

    def pre_analysis(self, file_path: Path) -> Dict[str, Any]:
        """分析前処理"""
        pass

    def post_analysis(self, result: AnalysisResult) -> AnalysisResult:
        """分析後処理"""
        pass

# 使用例
plugins = [
    SecurityAnalysisPlugin(),
    PerformanceAnalysisPlugin(),
    ComplianceAnalysisPlugin()
]

for plugin in plugins:
    result = plugin.post_analysis(result)
```

### API化準備

```python
# 将来のFastAPI統合準備
class AnalysisAPI:
    """REST API インターフェース"""

    def __init__(self, orchestrator: AnalysisOrchestrator):
        self.orchestrator = orchestrator

    async def analyze_endpoint(self, request: AnalysisRequest) -> AnalysisResponse:
        """API分析エンドポイント"""
        result = await self.orchestrator.analyze_file(
            request.file_path,
            request.rules
        )
        return AnalysisResponse.from_result(result)
```

## セキュリティ考慮事項

### 1. 入力検証
- ファイルパスのディレクトリトラバーサル対策
- ルールファイルのサイズ制限
- プロンプトインジェクション対策

### 2. プロセス実行制御
- Claude CLI実行時の権限制限
- タイムアウト設定による無限実行防止
- 出力サイズ制限

### 3. 機密情報保護
- 一時ファイルの安全な削除
- キャッシュデータの暗号化（オプション）
- ログ出力時の機密情報マスク

## 品質保証

### テスト戦略

1. **単体テスト**: 各モジュールの個別機能
2. **統合テスト**: Claude CLIとの連携
3. **E2Eテスト**: 実際のファイル分析シナリオ
4. **パフォーマンステスト**: 応答時間・リソース使用量

### 監視・ロギング

```python
# 構造化ログ
logger.info("analysis_started", extra={
    "file_path": str(file_path),
    "model": config.model,
    "rules_count": len(rules)
})

logger.info("analysis_completed", extra={
    "duration": elapsed_time,
    "violations_count": len(result.violations),
    "cache_hit": cache_hit
})
```

## まとめ

本アーキテクチャは以下の特徴により、高性能で保守しやすいシステムを実現します：

1. **シンプル性**: 複雑な状態管理を排除した明確な責任分離
2. **高性能**: Claude CLI直接利用による最適化
3. **拡張性**: プラグイン機構による将来的な機能拡張
4. **信頼性**: 包括的なエラーハンドリングとテスト戦略

既存プロジェクトの価値ある機能（ルール圧縮・キャッシュ）を継承しつつ、新しいアーキテクチャで革新的な性能向上を実現します。