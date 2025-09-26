"""Claude CLI直接呼び出しインターフェース

重要: Claude SDKは完全排除。全てのClaude処理はclaude CLIコマンド経由で実行。
"""

import asyncio
import json
import logging
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from pydantic import ValidationError

from ..core.exceptions import (
    AnalysisError,
    ClaudeAnalysisError,
    LLMResponseError,
)
from ..core.cache import AnalysisCache
from ..core.models import (
    AnalysisFailureReport,
    ClaudeExecutionMetrics,
    ClaudeResponse,
    FileAnalysisResult,
    Violation,
)
from ..utils.prompt_manager import PromptManager

logger = logging.getLogger(__name__)


class ClaudeInterface:
    """Claude CLI直接呼び出しインターフェース

    注意: Claude SDKは使用禁止。全てsubprocess経由でclaude CLIを呼び出す。
    """

    def __init__(
        self,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        cache: Optional[AnalysisCache] = None,
    ):
        """初期化

        Args:
            model: 使用するClaudeモデル (haiku/sonnet/opus). Noneの場合はClaude CLIデフォルト
            system_prompt: システムプロンプト
            cache: 分析結果キャッシュ（Noneの場合はキャッシュなし）
        """
        self.model = model
        self.system_prompt = system_prompt
        self.cache = cache
        self._validate_cli_availability()

    def _validate_cli_availability(self) -> None:
        """Claude CLI利用可能性チェック"""
        try:
            result = subprocess.run(
                ["claude", "--version"], capture_output=True, timeout=5
            )
            if result.returncode != 0:
                raise ClaudeAnalysisError("Claude CLI not available")
        except FileNotFoundError:
            raise ClaudeAnalysisError(
                "Claude CLI not found. Please install: pip install claude-cli"
            )
        except subprocess.TimeoutExpired:
            raise ClaudeAnalysisError("Claude CLI version check timed out")

    async def analyze_file(
        self, file_path: Path, rules_content: str, timeout: float = 60.0
    ) -> FileAnalysisResult:
        """ファイル分析実行（キャッシュ対応）

        Args:
            file_path: 分析対象ファイル
            rules_content: アンチパターンルール内容
            timeout: タイムアウト時間（秒）

        Returns:
            FileAnalysisResult: 分析結果

        Raises:
            ClaudeAnalysisError: Claude CLI実行エラー
            AnalysisError: 分析処理エラー
        """
        start_time = asyncio.get_event_loop().time()

        try:
            # ファイル読み込み
            content = file_path.read_text(encoding="utf-8")
            file_size = len(content.encode("utf-8"))
            rules_size = len(rules_content.encode("utf-8"))
            line_count = len(content.splitlines())

            # キャッシュキー生成（キャッシュ有効時のみ）
            cache_key = None
            if self.cache:
                cache_key = self.cache.generate_cache_key(
                    file_path, rules_content, self.model or "default"
                )
                cached_result = await self.cache.get_cached_result(cache_key)

                if cached_result:
                    logger.info(f"Cache hit for {file_path.name}: {cache_key[:8]}...")
                    return cached_result

            # ルール別に分析を実行
            all_violations = []
            failed_rules = []
            claude_metrics_list = []
            rules_list = self._split_rules(rules_content)

            for rule_id, rule_content in rules_list:
                try:
                    # 単一ルールでの分析
                    prompt = self._build_prompt(file_path, content, rule_content)
                    claude_response = await self._execute_claude_cli(prompt, timeout)
                    violations, metrics = self._parse_claude_response(
                        claude_response, rule_id
                    )

                    all_violations.extend(violations)
                    if metrics:
                        claude_metrics_list.append(metrics)

                except LLMResponseError as e:
                    # ルール単位の失敗は記録し、他のルールは継続
                    failed_rules.append((rule_id, str(e)))
                    logger.warning(f"Rule '{rule_id}' analysis failed: {e}")

            # 失敗レポートの作成
            failure_report = None
            if failed_rules:
                failure_report = AnalysisFailureReport(
                    total_rules=len(rules_list),
                    successful_rules=len(rules_list) - len(failed_rules),
                    failed_rules=failed_rules,
                )

            # Claude メトリクスの統合（最初の成功したルールのメトリクスを使用）
            primary_metrics = claude_metrics_list[0] if claude_metrics_list else None

            # 全ルールが失敗した場合のみ、ファイル分析失敗とする
            if (
                not all_violations
                and failed_rules
                and len(failed_rules) == len(rules_list)
            ):
                error_details = "\\n".join(
                    f"  • {rule}: {error}" for rule, error in failed_rules
                )
                raise AnalysisError(
                    f"All rule analyses failed for {file_path}:\\n{error_details}\\n\\n"
                    f"Troubleshooting:\\n"
                    f"  • Try different model: --model sonnet or --model opus\\n"
                    f"  • Simplify rule descriptions\\n"
                    f"  • Check debug logs in .antipattern/logs/"
                )

            elapsed_time = asyncio.get_event_loop().time() - start_time

            # 分析結果を作成
            analysis_result: FileAnalysisResult = FileAnalysisResult(
                file_path=file_path,
                violations=all_violations,
                analysis_time=elapsed_time,
                model_used=self.model or "default",
                cache_hit=False,
                file_size=file_size,
                line_count=line_count,
                failure_report=failure_report if failed_rules else None,
                claude_metrics=primary_metrics,
            )

            # キャッシュに保存（有効な場合）
            if self.cache and cache_key:
                await self.cache.save_result(
                    cache_key, analysis_result, file_size, rules_size
                )

            return analysis_result

        except Exception as e:
            logger.error(f"Analysis failed for {file_path}: {e}")
            raise ClaudeAnalysisError(f"Analysis failed: {e}")

    def _split_rules(self, rules_content: str) -> List[Tuple[str, str]]:
        """ルール文字列をルール別に分割

        Args:
            rules_content: ルール内容

        Returns:
            List[Tuple[str, str]]: (ルールID, ルール内容)のリスト
        """
        rules = []

        if "## " in rules_content:
            # 複数ルールファイルの場合
            sections = rules_content.split("## ")
            for section in sections[1:]:  # 最初は空のため除外
                if "\\n" in section:
                    rule_name, rule_content = section.split("\\n", 1)
                    rules.append((rule_name.strip(), rule_content.strip()))
        else:
            # 単一ルールファイルの場合
            rules.append(("default", rules_content.strip()))

        return rules

    def _build_prompt(self, file_path: Path, content: str, rules: str) -> str:
        """分析プロンプト構築

        Args:
            file_path: ファイルパス
            content: ファイル内容
            rules: アンチパターンルール

        Returns:
            str: プロンプト文字列
        """
        # PromptManagerを使用してプロンプトを構築
        from ..core.models import PromptManagerSettings

        prompt_settings = PromptManagerSettings(
            prompts_dir=Path(".antipattern/prompts")
        )
        prompt_manager = PromptManager(prompt_settings)

        variables = {
            "file_name": file_path.name,
            "language": self._detect_language(file_path),
            "rules": rules,
            "content": content,
        }

        # detectionプロンプトを読み込み、変数を展開
        prompt = prompt_manager.load_prompt("detection", variables)

        # 最小限のJSONスキーマを明確に指定
        prompt += """

以下のJSON形式で結果を返してください：

```json
{{
  "violations": [
    {{
      "severity": "critical|high|medium|low",
      "line": 行番号（数値）,
      "column": 列番号（数値、0でも可）,
      "matched_text": "問題となるコード文字列",
      "message": "違反内容の簡潔な説明",
      "suggestion": "具体的な改善提案",
      "confidence": 信頼度（0.0-1.0の数値）
    }}
  ]
}}
```

違反がない場合は `{{"violations": []}}` を返してください。
"""
        return prompt

    async def _execute_claude_cli(self, prompt: str, timeout: float) -> str:
        """Claude CLI実行

        Args:
            prompt: プロンプト
            timeout: タイムアウト時間（秒）

        Returns:
            str: Claude CLIの応答

        Raises:
            ClaudeAnalysisError: 実行エラー
        """
        cmd = ["claude", "-p", prompt, "--output-format", "json"]

        if self.model:  # modelが指定されている場合のみ追加
            cmd.extend(["--model", self.model])

        if self.system_prompt:
            cmd.extend(["--system-prompt", self.system_prompt])

        process = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )

        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(), timeout=timeout
            )
        except asyncio.TimeoutError:
            process.kill()
            raise ClaudeAnalysisError(f"Analysis timed out after {timeout} seconds")

        if process.returncode != 0:
            error_msg = stderr.decode("utf-8", errors="ignore")
            raise ClaudeAnalysisError(f"Claude CLI failed: {error_msg}")

        return stdout.decode("utf-8")

    def _parse_claude_response(
        self, response: str, rule_id: str
    ) -> Tuple[List[Violation], Optional[ClaudeExecutionMetrics]]:
        """Claude応答の解析

        Args:
            response: Claude CLI応答
            rule_id: ルールID

        Returns:
            Tuple[List[Violation], Optional[ClaudeExecutionMetrics]]: 違反リストとメトリクス

        Raises:
            LLMResponseError: 応答解析エラー
        """
        try:
            # Claude CLI応答の解析
            # Claude CLIの応答形式によって解析方法を調整
            response_data = json.loads(response)

            # メトリクス情報の抽出（可能な場合）
            metrics = None
            if all(key in response_data for key in ["duration_ms", "total_cost_usd"]):
                try:
                    metrics = ClaudeExecutionMetrics.from_claude_response(
                        ClaudeResponse(**response_data)
                    )
                except Exception as e:
                    logger.debug(f"Could not extract metrics: {e}")

            # LLM結果の抽出
            violations_data = self._extract_violations_json(response_data)

            # Pydantic自動パース＋バリデーション
            violations = []
            for v_data in violations_data.get("violations", []):
                try:
                    # rule_idを自動注入
                    v_data["rule_id"] = rule_id
                    violation = Violation.model_validate(v_data)
                    violations.append(violation)

                except ValidationError as e:
                    # Pydanticバリデーション失敗 = 必須データなし
                    self._save_failed_response(response, rule_id, str(e))
                    raise LLMResponseError(
                        f"Validation failed for rule '{rule_id}': {e}",
                        rule_id,
                        response,
                    )

            return violations, metrics

        except (json.JSONDecodeError, ValidationError) as e:
            # パース失敗は明確にエラーとして処理
            self._save_failed_response(response, rule_id, str(e))
            raise LLMResponseError(
                f"Response parsing failed for rule '{rule_id}': {e}", rule_id, response
            )

    def _extract_violations_json(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """LLM結果からviolations JSONを抽出

        Args:
            response_data: Claude CLI応答データ

        Returns:
            Dict[str, Any]: violations JSON
        """
        # Claude CLIの応答形式に応じて調整
        if "result" in response_data:
            result_text = response_data["result"]
            if "```json" in result_text:
                start = result_text.find("```json") + 7
                end = result_text.find("```", start)
                json_content = result_text[start:end].strip()
                parsed_json = json.loads(json_content)
                return (
                    dict(parsed_json)
                    if isinstance(parsed_json, dict)
                    else {"violations": []}
                )
            else:
                # JSONが直接入っている場合
                try:
                    parsed_json = json.loads(result_text)
                    return (
                        dict(parsed_json)
                        if isinstance(parsed_json, dict)
                        else {"violations": []}
                    )
                except json.JSONDecodeError:
                    # テキスト形式の場合は空の違反リストを返す
                    return {"violations": []}

        # resultフィールドがない場合は、直接violationsを探す
        if "violations" in response_data:
            return {"violations": response_data["violations"]}

        return {"violations": []}

    def _save_failed_response(self, response: str, rule_id: str, error: str) -> None:
        """失敗した応答を保存（デバッグ用）

        Args:
            response: 応答内容
            rule_id: ルールID
            error: エラー内容
        """
        debug_info = {
            "timestamp": datetime.now().isoformat(),
            "rule_id": rule_id,
            "error": error,
            "raw_response": response[:1000],  # 先頭1000文字のみ
            "model": self.model or "default",
        }

        debug_file = Path(
            f".antipattern/logs/failed_analysis_{rule_id}_{int(time.time())}.json"
        )
        debug_file.parent.mkdir(parents=True, exist_ok=True)
        debug_file.write_text(
            json.dumps(debug_info, indent=2, ensure_ascii=False)
        )  # json.dumpsは標準ライブラリなので問題なし

        logger.info(f"Failed response saved to: {debug_file}")

    def _detect_language(self, file_path: Path) -> str:
        """ファイル拡張子から言語検出

        Args:
            file_path: ファイルパス

        Returns:
            str: 言語名
        """
        suffix_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".jsx": "javascript",
            ".tsx": "typescript",
            ".java": "java",
            ".go": "go",
            ".rs": "rust",
            ".c": "c",
            ".cpp": "cpp",
            ".cc": "cpp",
            ".cxx": "cpp",
            ".h": "c",
            ".hpp": "cpp",
            ".rb": "ruby",
            ".php": "php",
            ".cs": "csharp",
            ".swift": "swift",
            ".kt": "kotlin",
            ".scala": "scala",
            ".sh": "bash",
            ".bash": "bash",
            ".zsh": "shell",
            ".yaml": "yaml",
            ".yml": "yaml",
            ".json": "json",
            ".xml": "xml",
            ".html": "html",
            ".css": "css",
            ".scss": "scss",
            ".sass": "sass",
            ".sql": "sql",
            ".md": "markdown",
            ".r": "r",
            ".R": "r",
            ".m": "matlab",
            ".jl": "julia",
            ".lua": "lua",
            ".vim": "vim",
            ".el": "elisp",
        }
        return suffix_map.get(file_path.suffix.lower(), "text")
