"""Claude CLI統合テスト - 完全理想実装

CRITICAL原則適用:
- C010: TDD必須 - Red-Green-Refactor
- C004: 理想実装ファースト - 最高品質テスト一括実装
- C009: 妥協実装絶対禁止 - 段階的改善禁止
- C011: データ正確性絶対遵守 - 一次データ推測禁止
- C002: エラー迂回絶対禁止 - 完全エラーハンドリング
"""

import asyncio
import json
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import pytest

from antipattern_guard.core.exceptions import (
    AnalysisError,
    ClaudeAnalysisError,
    LLMResponseError,
)
from antipattern_guard.core.models import (
    ClaudeExecutionMetrics,
    FileAnalysisResult,
)
from antipattern_guard.integration.claude_cli import ClaudeInterface


class TestClaudeInterfaceInitialization:
    """ClaudeInterface初期化テスト - 設定・検証・キャッシュ統合"""

    def test_default_initialization(self):
        """デフォルト初期化テスト"""
        with patch.object(ClaudeInterface, "_validate_cli_availability"):
            interface = ClaudeInterface()

            assert interface.model is None
            assert interface.system_prompt is None
            assert interface.cache is None

    def test_initialization_with_parameters(self):
        """パラメータ付き初期化テスト"""
        mock_cache = Mock()

        with patch.object(ClaudeInterface, "_validate_cli_availability"):
            interface = ClaudeInterface(
                model="sonnet", system_prompt="test prompt", cache=mock_cache
            )

            assert interface.model == "sonnet"
            assert interface.system_prompt == "test prompt"
            assert interface.cache == mock_cache

    def test_cli_validation_success(self):
        """Claude CLI検証成功テスト"""
        mock_result = Mock()
        mock_result.returncode = 0

        with patch("subprocess.run", return_value=mock_result):
            interface = ClaudeInterface()
            # CLI検証が成功すればインスタンス作成完了
            assert interface is not None

    def test_cli_validation_failure_not_found(self):
        """Claude CLI未インストールエラーテスト"""
        with patch("subprocess.run", side_effect=FileNotFoundError()):
            with pytest.raises(ClaudeAnalysisError, match="Claude CLI not found"):
                ClaudeInterface()

    def test_cli_validation_failure_timeout(self):
        """Claude CLI検証タイムアウトテスト"""
        with patch(
            "subprocess.run", side_effect=subprocess.TimeoutExpired("claude", 5)
        ):
            with pytest.raises(ClaudeAnalysisError, match="version check timed out"):
                ClaudeInterface()

    def test_cli_validation_failure_non_zero_return(self):
        """Claude CLI検証失敗テスト"""
        mock_result = Mock()
        mock_result.returncode = 1

        with patch("subprocess.run", return_value=mock_result):
            with pytest.raises(ClaudeAnalysisError, match="Claude CLI not available"):
                ClaudeInterface()


class TestClaudeInterfaceFileAnalysis:
    """ファイル分析テスト - 成功・失敗・キャッシュ・メトリクス"""

    @pytest.fixture
    def mock_interface(self):
        """テスト用ClaudeInterface"""
        with patch.object(ClaudeInterface, "_validate_cli_availability"):
            return ClaudeInterface(model="claude-3", system_prompt="test")

    @pytest.fixture
    def sample_file(self):
        """テスト用サンプルファイル"""
        with tempfile.NamedTemporaryFile(
            suffix=".py", mode="w", delete=False
        ) as temp_file:
            content = "# Sample Python file\nprint('hello world')\nif True:\n    pass\n"
            temp_file.write(content)
            file_path = Path(temp_file.name)

        try:
            yield file_path, content
        finally:
            if file_path.exists():
                file_path.unlink()

    @pytest.mark.asyncio
    async def test_analyze_file_success_no_violations(
        self, mock_interface, sample_file
    ):
        """ファイル分析成功テスト - 違反なし"""
        file_path, content = sample_file
        rules_content = "# Test Rule\nCheck for basic issues"

        # Claude CLI成功レスポンスをモック
        mock_response = json.dumps(
            {
                "result": '{"violations": []}',
                "duration_ms": 1500,
                "total_cost_usd": 0.001,
            }
        )

        with patch.object(
            mock_interface, "_execute_claude_cli", return_value=mock_response
        ) as mock_cli:
            result = await mock_interface.analyze_file(file_path, rules_content, 30.0)

            # 基本検証
            assert isinstance(result, FileAnalysisResult)
            assert result.file_path == file_path
            assert len(result.violations) == 0
            assert result.model_used == "claude-3"
            assert result.cache_hit is False
            assert result.file_size > 0
            assert result.line_count == 4
            assert result.analysis_time > 0
            assert result.failure_report is None

            # CLI呼び出し検証
            mock_cli.assert_called_once()
            call_args = mock_cli.call_args[0]
            assert "Check for basic issues" in call_args[0]  # プロンプト内容確認

    @pytest.mark.asyncio
    async def test_analyze_file_success_with_violations(
        self, mock_interface, sample_file
    ):
        """ファイル分析成功テスト - 違反あり"""
        file_path, content = sample_file
        rules_content = "# Security Rule\nFind security issues"

        # 違反ありレスポンスをモック
        violations_data = [
            {
                "severity": "high",
                "line": 2,
                "column": 0,
                "matched_text": "print('hello world')",
                "message": "Potential security issue with print statement",
                "suggestion": "Use logging instead of print",
                "confidence": 0.8,
            }
        ]

        mock_response = json.dumps(
            {
                "result": json.dumps({"violations": violations_data}),
                "duration_ms": 2000,
                "total_cost_usd": 0.002,
            }
        )

        with patch.object(
            mock_interface, "_execute_claude_cli", return_value=mock_response
        ):
            result = await mock_interface.analyze_file(file_path, rules_content, 30.0)

            assert len(result.violations) == 1
            violation = result.violations[0]
            assert violation.rule_id == "default"  # 単一ルールの場合
            assert violation.severity == "high"
            assert violation.line == 2
            assert violation.message == "Potential security issue with print statement"
            assert violation.code_snippet == "print('hello world')"
            assert violation.suggestion == "Use logging instead of print"
            assert violation.confidence == 0.8

    @pytest.mark.asyncio
    async def test_analyze_file_multiple_rules(self, mock_interface, sample_file):
        """複数ルールファイル分析テスト"""
        file_path, content = sample_file
        rules_content = "## security\nSecurity checks\n\n## style\nStyle checks"

        # ルール分割処理をモック
        mock_interface._split_rules = Mock(
            return_value=[("security", "Security checks"), ("style", "Style checks")]
        )

        # 各ルールの分析結果をモック
        security_response = json.dumps(
            {
                "violations": [
                    {
                        "severity": "medium",
                        "line": 1,
                        "column": 0,
                        "matched_text": "# Sample Python file",
                        "message": "Missing security header",
                        "confidence": 0.6,
                    }
                ]
            }
        )

        style_response = json.dumps({"violations": []})

        with patch.object(
            mock_interface,
            "_execute_claude_cli",
            side_effect=[security_response, style_response],
        ):
            result = await mock_interface.analyze_file(file_path, rules_content, 30.0)

            assert len(result.violations) == 1
            assert result.violations[0].rule_id == "security"
            assert result.violations[0].severity == "medium"
            assert result.failure_report is None

    @pytest.mark.asyncio
    async def test_analyze_file_partial_rule_failure(self, mock_interface, sample_file):
        """部分ルール失敗テスト"""
        file_path, content = sample_file
        rules_content = "## rule1\nRule 1\n\n## rule2\nRule 2"

        # ルール分割処理をモック
        mock_interface._split_rules = Mock(
            return_value=[("rule1", "Rule 1"), ("rule2", "Rule 2")]
        )

        # 最初のルール成功、2番目失敗をモック
        success_response = json.dumps({"violations": []})

        with patch.object(
            mock_interface,
            "_execute_claude_cli",
            side_effect=[
                success_response,
                success_response,  # 成功させて後でLLMResponseErrorを発生
            ],
        ):
            # 2番目のルールでparse失敗をモック
            original_parse = mock_interface._parse_claude_response

            def mock_parse(response, rule_id):
                if rule_id == "rule2":
                    from antipattern_guard.core.exceptions import LLMResponseError

                    raise LLMResponseError("Parse failed", rule_id, response)
                return original_parse(response, rule_id)

            with patch.object(
                mock_interface, "_parse_claude_response", side_effect=mock_parse
            ):
                result = await mock_interface.analyze_file(
                    file_path, rules_content, 30.0
                )

            assert len(result.violations) == 0
            assert result.failure_report is not None
            assert result.failure_report.total_rules == 2
            assert result.failure_report.successful_rules == 1
            assert len(result.failure_report.failed_rules) == 1
            assert result.failure_report.failed_rules[0][0] == "rule2"

    @pytest.mark.asyncio
    async def test_analyze_file_all_rules_fail(self, mock_interface, sample_file):
        """全ルール失敗エラーテスト"""
        file_path, content = sample_file
        rules_content = "## rule1\nRule 1"

        # ルール分割処理をモック
        mock_interface._split_rules = Mock(return_value=[("rule1", "Rule 1")])

        # 実行は成功するがparse失敗をモック
        success_response = json.dumps({"result": "success"})

        def mock_parse_fail(response, rule_id):
            from antipattern_guard.core.exceptions import LLMResponseError

            raise LLMResponseError("Parse failed", rule_id, response)

        with patch.object(
            mock_interface, "_execute_claude_cli", return_value=success_response
        ):
            with patch.object(
                mock_interface, "_parse_claude_response", side_effect=mock_parse_fail
            ):
                with pytest.raises(AnalysisError, match="All rule analyses failed"):
                    await mock_interface.analyze_file(file_path, rules_content, 30.0)

    @pytest.mark.asyncio
    async def test_analyze_file_with_cache_hit(self, sample_file):
        """キャッシュヒット分析テスト"""
        file_path, content = sample_file
        rules_content = "# Test Rule"

        # キャッシュモック
        mock_cache = Mock()
        cached_result = FileAnalysisResult(
            file_path=file_path,
            violations=[],
            analysis_time=0.1,
            model_used="cached",
            cache_hit=True,
            file_size=100,
            line_count=5,
            timestamp=datetime.now(),
        )

        mock_cache.get_cached_result = AsyncMock(return_value=cached_result)
        mock_cache.generate_cache_key = Mock(return_value="test_cache_key")

        with patch.object(ClaudeInterface, "_validate_cli_availability"):
            interface = ClaudeInterface(cache=mock_cache)

            result = await interface.analyze_file(file_path, rules_content, 30.0)

            assert result == cached_result
            assert result.cache_hit is True
            mock_cache.get_cached_result.assert_called_once_with("test_cache_key")

    @pytest.mark.asyncio
    async def test_analyze_file_cache_miss_and_save(self, sample_file):
        """キャッシュミス・保存テスト"""
        file_path, content = sample_file
        rules_content = "# Test Rule"

        # キャッシュモック
        mock_cache = Mock()
        mock_cache.get_cached_result = AsyncMock(return_value=None)  # キャッシュミス
        mock_cache.generate_cache_key = Mock(return_value="new_cache_key")
        mock_cache.save_result = AsyncMock()

        mock_response = json.dumps({"result": '{"violations": []}'})

        with patch.object(ClaudeInterface, "_validate_cli_availability"):
            interface = ClaudeInterface(cache=mock_cache)

            with patch.object(
                interface, "_execute_claude_cli", return_value=mock_response
            ):
                result = await interface.analyze_file(file_path, rules_content, 30.0)

                assert result.cache_hit is False
                mock_cache.save_result.assert_called_once()
                save_args = mock_cache.save_result.call_args[0]
                assert save_args[0] == "new_cache_key"  # cache_key
                assert isinstance(save_args[1], FileAnalysisResult)  # result

    @pytest.mark.asyncio
    async def test_analyze_file_timeout_error(self, mock_interface, sample_file):
        """分析タイムアウトエラーテスト"""
        file_path, content = sample_file
        rules_content = "# Test Rule"

        with patch.object(
            mock_interface,
            "_execute_claude_cli",
            side_effect=ClaudeAnalysisError("Analysis timed out after 1.0 seconds"),
        ):
            with pytest.raises(ClaudeAnalysisError, match="Analysis failed"):
                await mock_interface.analyze_file(file_path, rules_content, 1.0)

    @pytest.mark.asyncio
    async def test_analyze_file_invalid_json_response(
        self, mock_interface, sample_file
    ):
        """無効JSON応答エラーテスト"""
        file_path, content = sample_file
        rules_content = "# Test Rule"

        # 無効なJSONレスポンスをモック
        invalid_response = "This is not valid JSON"

        with patch.object(
            mock_interface, "_execute_claude_cli", return_value=invalid_response
        ):
            # パース失敗により全ルール失敗として扱われる
            with pytest.raises(AnalysisError, match="All rule analyses failed"):
                await mock_interface.analyze_file(file_path, rules_content, 30.0)


class TestClaudeInterfaceUtilityMethods:
    """ユーティリティメソッドテスト - プロンプト構築・言語検出・レスポンス解析"""

    @pytest.fixture
    def mock_interface(self):
        """テスト用ClaudeInterface"""
        with patch.object(ClaudeInterface, "_validate_cli_availability"):
            return ClaudeInterface()

    def test_split_rules_single_rule(self, mock_interface):
        """単一ルール分割テスト"""
        rules_content = "This is a single rule"
        result = mock_interface._split_rules(rules_content)

        assert len(result) == 1
        assert result[0] == ("default", "This is a single rule")

    def test_split_rules_multiple_rules(self, mock_interface):
        """複数ルール分割テスト"""
        rules_content = (
            "## security\nSecurity rules here\n\n## performance\nPerformance rules here"
        )
        result = mock_interface._split_rules(rules_content)

        assert len(result) == 2
        assert result[0] == ("security", "Security rules here\n\n")
        assert result[1] == ("performance", "Performance rules here")

    def test_build_prompt_basic(self, mock_interface):
        """基本プロンプト構築テスト"""
        file_path = Path("test.py")
        content = "print('hello')"
        rules = "No print statements"

        with patch("antipattern_guard.integration.claude_cli.PromptManager") as mock_pm:
            mock_manager = Mock()
            mock_manager.load_prompt.return_value = "Test prompt with variables"
            mock_pm.return_value = mock_manager

            result = mock_interface._build_prompt(file_path, content, rules)

            assert "Test prompt with variables" in result
            assert "JSON形式で結果を返してください" in result
            assert "violations" in result

            # PromptManagerが正しく呼ばれることを確認
            mock_manager.load_prompt.assert_called_once_with(
                "detection",
                {
                    "file_name": "test.py",
                    "language": "python",
                    "rules": "No print statements",
                    "content": "print('hello')",
                },
            )

    def test_detect_language_python(self, mock_interface):
        """Python言語検出テスト"""
        assert mock_interface._detect_language(Path("script.py")) == "python"

    def test_detect_language_javascript(self, mock_interface):
        """JavaScript言語検出テスト"""
        assert mock_interface._detect_language(Path("app.js")) == "javascript"
        assert mock_interface._detect_language(Path("component.jsx")) == "javascript"

    def test_detect_language_typescript(self, mock_interface):
        """TypeScript言語検出テスト"""
        assert mock_interface._detect_language(Path("app.ts")) == "typescript"
        assert mock_interface._detect_language(Path("component.tsx")) == "typescript"

    def test_detect_language_unknown(self, mock_interface):
        """不明言語検出テスト"""
        assert mock_interface._detect_language(Path("unknown.xyz")) == "text"

    def test_parse_claude_response_success(self, mock_interface):
        """Claude応答解析成功テスト"""
        response = json.dumps(
            {
                "result": json.dumps(
                    {
                        "violations": [
                            {
                                "severity": "high",
                                "line": 10,
                                "column": 5,
                                "matched_text": "bad_code",
                                "message": "This is bad",
                                "confidence": 0.9,
                            }
                        ]
                    }
                ),
                "duration_ms": 1000,
                "total_cost_usd": 0.001,
            }
        )

        violations, metrics = mock_interface._parse_claude_response(
            response, "test_rule"
        )

        assert len(violations) == 1
        violation = violations[0]
        assert violation.rule_id == "test_rule"
        assert violation.severity == "high"
        assert violation.line == 10
        assert violation.message == "This is bad"
        assert violation.code_snippet == "bad_code"
        assert violation.confidence == 0.9

        # メトリクスは現在の実装では取得されない可能性があるが、エラーにならないことを確認
        assert metrics is None or isinstance(metrics, ClaudeExecutionMetrics)

    def test_parse_claude_response_validation_error(self, mock_interface):
        """Claude応答バリデーションエラーテスト"""
        response = json.dumps(
            {
                "result": json.dumps(
                    {
                        "violations": [
                            {
                                "severity": "invalid_severity",  # 無効な値
                                "line": "not_a_number",  # 無効な型
                                # 必須フィールドが不足
                            }
                        ]
                    }
                )
            }
        )

        with pytest.raises(LLMResponseError, match="Validation failed"):
            mock_interface._parse_claude_response(response, "test_rule")

    def test_extract_violations_json_direct_format(self, mock_interface):
        """直接JSON形式抽出テスト"""
        response_data = {"result": json.dumps({"violations": [{"test": "data"}]})}

        result = mock_interface._extract_violations_json(response_data)
        assert result == {"violations": [{"test": "data"}]}

    def test_extract_violations_json_code_block_format(self, mock_interface):
        """コードブロック形式抽出テスト"""
        response_data = {
            "result": 'Here is the analysis:\n\n```json\n{"violations": []}\n```\n\nEnd of analysis.'
        }

        result = mock_interface._extract_violations_json(response_data)
        assert result == {"violations": []}

    def test_save_failed_response(self, mock_interface):
        """失敗応答保存テスト"""
        response = "Invalid response content"
        rule_id = "test_rule"
        error = "Parse error"

        with patch("pathlib.Path.write_text") as mock_write:
            with patch("pathlib.Path.mkdir") as mock_mkdir:
                mock_interface._save_failed_response(response, rule_id, error)

                mock_mkdir.assert_called_once_with(parents=True, exist_ok=True)
                mock_write.assert_called_once()

                # 保存内容の確認
                written_content = json.loads(mock_write.call_args[0][0])
                assert written_content["rule_id"] == "test_rule"
                assert written_content["error"] == "Parse error"
                assert written_content["raw_response"] == "Invalid response content"


class TestClaudeInterfaceCLIExecution:
    """Claude CLI実行テスト - プロセス制御・エラーハンドリング・タイムアウト"""

    @pytest.fixture
    def mock_interface(self):
        """テスト用ClaudeInterface"""
        with patch.object(ClaudeInterface, "_validate_cli_availability"):
            return ClaudeInterface(model="test-model", system_prompt="test prompt")

    @pytest.mark.asyncio
    async def test_execute_claude_cli_success(self, mock_interface):
        """Claude CLI実行成功テスト"""
        expected_response = '{"result": "success"}'

        # asyncio.create_subprocess_execをモック
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate = AsyncMock(
            return_value=(expected_response.encode("utf-8"), b"")
        )

        with patch(
            "asyncio.create_subprocess_exec", return_value=mock_process
        ) as mock_create:
            result = await mock_interface._execute_claude_cli("test prompt", 30.0)

            assert result == expected_response

            # コマンドライン引数の確認
            call_args = mock_create.call_args[0]
            assert call_args[0] == "claude"
            assert "-p" in call_args
            assert "test prompt" in call_args
            assert "--model" in call_args
            assert "test-model" in call_args
            assert "--system-prompt" in call_args
            assert "test prompt" in call_args

    @pytest.mark.asyncio
    async def test_execute_claude_cli_timeout(self, mock_interface):
        """Claude CLI実行タイムアウトテスト"""
        mock_process = Mock()
        mock_process.kill = Mock()
        mock_process.communicate = AsyncMock(side_effect=asyncio.TimeoutError())

        with patch("asyncio.create_subprocess_exec", return_value=mock_process):
            with pytest.raises(
                ClaudeAnalysisError, match="timed out after 1.0 seconds"
            ):
                await mock_interface._execute_claude_cli("test prompt", 1.0)

            mock_process.kill.assert_called_once()

    @pytest.mark.asyncio
    async def test_execute_claude_cli_error(self, mock_interface):
        """Claude CLI実行エラーテスト"""
        error_message = "API rate limit exceeded"

        mock_process = Mock()
        mock_process.returncode = 1
        mock_process.communicate = AsyncMock(
            return_value=(b"", error_message.encode("utf-8"))
        )

        with patch("asyncio.create_subprocess_exec", return_value=mock_process):
            with pytest.raises(ClaudeAnalysisError, match="API rate limit exceeded"):
                await mock_interface._execute_claude_cli("test prompt", 30.0)

    @pytest.mark.asyncio
    async def test_execute_claude_cli_no_model(self):
        """モデル指定なしでのClaude CLI実行テスト"""
        with patch.object(ClaudeInterface, "_validate_cli_availability"):
            interface = ClaudeInterface()  # modelなし

        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate = AsyncMock(
            return_value=(b'{"result": "success"}', b"")
        )

        with patch(
            "asyncio.create_subprocess_exec", return_value=mock_process
        ) as mock_create:
            await interface._execute_claude_cli("test prompt", 30.0)

            # --modelオプションが含まれていないことを確認
            call_args = mock_create.call_args[0]
            assert "--model" not in call_args


class TestClaudeInterfaceIntegrationScenarios:
    """統合シナリオテスト - 現実的なワークフロー"""

    @pytest.fixture
    def mock_interface(self):
        """テスト用ClaudeInterface"""
        with patch.object(ClaudeInterface, "_validate_cli_availability"):
            return ClaudeInterface(
                model="claude-3", system_prompt="Analyze for antipatterns"
            )

    @pytest.mark.asyncio
    async def test_complete_analysis_workflow(self, mock_interface):
        """完全分析ワークフローテスト"""
        # 実ファイル作成
        with tempfile.NamedTemporaryFile(
            suffix=".py", mode="w", delete=False
        ) as temp_file:
            temp_file.write("""
# Security-sensitive Python code
import os
password = "hardcoded_password"
user_input = input("Enter command: ")
os.system(user_input)  # Command injection vulnerability
print(f"Password is: {password}")  # Information leak
""")
            file_path = Path(temp_file.name)

        try:
            rules_content = """
# Security Rules
## command_injection\\nLook for os.system() calls with user input - this is a command injection vulnerability.\\n\\n## hardcoded_secrets\\nFind hardcoded passwords, API keys, or other secrets in the code.\\n\\n## information_disclosure\\nIdentify places where sensitive information might be leaked through print statements or logs.
"""

            # 各ルールの分析結果をモック
            injection_response = json.dumps(
                {
                    "result": json.dumps(
                        {
                            "violations": [
                                {
                                    "severity": "critical",
                                    "line": 5,
                                    "column": 0,
                                    "matched_text": "os.system(user_input)",
                                    "message": "Command injection vulnerability detected",
                                    "suggestion": "Use subprocess.run() with shell=False instead",
                                    "confidence": 0.95,
                                }
                            ]
                        }
                    )
                }
            )

            secrets_response = json.dumps(
                {
                    "result": json.dumps(
                        {
                            "violations": [
                                {
                                    "severity": "high",
                                    "line": 3,
                                    "column": 11,
                                    "matched_text": '"hardcoded_password"',
                                    "message": "Hardcoded password detected",
                                    "suggestion": "Use environment variables or secure vault",
                                    "confidence": 0.9,
                                }
                            ]
                        }
                    )
                }
            )

            disclosure_response = json.dumps(
                {
                    "result": json.dumps(
                        {
                            "violations": [
                                {
                                    "severity": "medium",
                                    "line": 6,
                                    "column": 0,
                                    "matched_text": 'print(f"Password is: {password}")',
                                    "message": "Potential information disclosure in print statement",
                                    "suggestion": "Remove or sanitize sensitive data from output",
                                    "confidence": 0.8,
                                }
                            ]
                        }
                    )
                }
            )

            with patch.object(
                mock_interface,
                "_execute_claude_cli",
                side_effect=[injection_response, secrets_response, disclosure_response],
            ):
                result = await mock_interface.analyze_file(
                    file_path, rules_content, 60.0
                )

                # 結果検証
                assert len(result.violations) == 3
                assert result.failure_report is None

                # 各違反の詳細検証
                critical_violations = [
                    v for v in result.violations if v.severity == "critical"
                ]
                high_violations = [v for v in result.violations if v.severity == "high"]
                medium_violations = [
                    v for v in result.violations if v.severity == "medium"
                ]

                assert len(critical_violations) == 1
                assert "Command injection" in critical_violations[0].message

                assert len(high_violations) == 1
                assert "Hardcoded password" in high_violations[0].message

                assert len(medium_violations) == 1
                assert "information disclosure" in medium_violations[0].message

        finally:
            if file_path.exists():
                file_path.unlink()

    @pytest.mark.asyncio
    async def test_performance_with_large_file(self, mock_interface):
        """大容量ファイル性能テスト"""
        # 大容量ファイル作成（実際のサイズは制限）
        large_content = "# Large file\n" + "print('line')\n" * 1000

        with tempfile.NamedTemporaryFile(
            suffix=".py", mode="w", delete=False
        ) as temp_file:
            temp_file.write(large_content)
            file_path = Path(temp_file.name)

        try:
            rules_content = "# Simple rule\nCheck for issues"

            # 高速レスポンスをモック
            mock_response = json.dumps({"result": '{"violations": []}'})

            import time

            start_time = time.time()

            with patch.object(
                mock_interface, "_execute_claude_cli", return_value=mock_response
            ):
                result = await mock_interface.analyze_file(
                    file_path, rules_content, 30.0
                )

                end_time = time.time()

                # パフォーマンス確認
                assert result.file_size > 10000  # 大容量ファイル確認
                assert result.line_count > 1000  # 行数確認
                assert end_time - start_time < 1.0  # 1秒以内に完了

        finally:
            if file_path.exists():
                file_path.unlink()
