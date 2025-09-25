"""
core/exceptions.py の単体テスト
TDD原則（C010）に基づく例外クラスの完全カバレッジテスト
"""

from __future__ import annotations

import traceback
from typing import Any, Type

import pytest
from hypothesis import given, strategies as st

from antipattern_guard.core.exceptions import (
    AntipatternGuardError,
    ConfigurationError,
    DirectoryCreationError,
    FileWriteError,
    GitignoreUpdateError,
    InitializationError,
    ValidationError,
)
from tests.utils.assertions import assertions


class TestAntipatternGuardError:
    """基底例外クラスのテスト"""

    def test_basic_instantiation(self):
        """基本的なインスタンス化のテスト"""
        error = AntipatternGuardError("Test error message")
        assert str(error) == "Test error message"
        assert isinstance(error, Exception)

    def test_empty_message(self):
        """空メッセージのテスト"""
        error = AntipatternGuardError()
        assert str(error) == ""

    def test_inheritance(self):
        """継承関係のテスト"""
        error = AntipatternGuardError("test")
        assert isinstance(error, AntipatternGuardError)
        assert isinstance(error, Exception)
        assert issubclass(AntipatternGuardError, Exception)

    @given(message=st.text())
    def test_property_based_messages(self, message: str):
        """メッセージのプロパティベーステスト"""
        error = AntipatternGuardError(message)
        assert str(error) == message

    def test_with_multiple_args(self):
        """複数引数のテスト"""
        error = AntipatternGuardError("Error", "Additional", "Info")
        assert "Error" in str(error)

    def test_raise_and_catch(self):
        """例外の発生とキャッチのテスト"""
        with pytest.raises(AntipatternGuardError) as exc_info:
            raise AntipatternGuardError("Test exception")
        assert str(exc_info.value) == "Test exception"

    def test_traceback_preservation(self):
        """トレースバック保持のテスト"""
        try:
            raise AntipatternGuardError("Test error")
        except AntipatternGuardError as e:
            tb = traceback.format_exc()
            assert "AntipatternGuardError: Test error" in tb
            assert "test_traceback_preservation" in tb


class TestConfigurationError:
    """設定関連エラーのテスト"""

    def test_inheritance(self):
        """継承関係のテスト"""
        error = ConfigurationError("Config error")
        assert isinstance(error, ConfigurationError)
        assert isinstance(error, AntipatternGuardError)
        assert isinstance(error, Exception)

    def test_typical_usage(self):
        """典型的な使用例のテスト"""
        error = ConfigurationError("Invalid configuration: missing 'version' field")
        assert "Invalid configuration" in str(error)
        assert "missing 'version' field" in str(error)

    def test_raise_from_parent(self):
        """親例外からの連鎖テスト"""
        try:
            try:
                raise ValueError("Original error")
            except ValueError as e:
                raise ConfigurationError("Configuration failed") from e
        except ConfigurationError as e:
            assert str(e) == "Configuration failed"
            assert e.__cause__ is not None
            assert isinstance(e.__cause__, ValueError)
            assert str(e.__cause__) == "Original error"

    @given(config_key=st.text(min_size=1, max_size=50))
    def test_property_based_config_errors(self, config_key: str):
        """設定キーのプロパティベーステスト"""
        error = ConfigurationError(f"Invalid config key: {config_key}")
        assert config_key in str(error)


class TestDirectoryCreationError:
    """ディレクトリ作成エラーのテスト"""

    def test_inheritance(self):
        """継承関係のテスト"""
        error = DirectoryCreationError("Failed to create directory")
        assert isinstance(error, DirectoryCreationError)
        assert isinstance(error, AntipatternGuardError)

    def test_with_path_info(self):
        """パス情報付きエラーのテスト"""
        path = "/path/to/directory"
        error = DirectoryCreationError(f"Cannot create directory: {path}")
        assert path in str(error)

    def test_permission_error_scenario(self):
        """権限エラーシナリオのテスト"""
        error = DirectoryCreationError("Permission denied: /root/.antipattern")
        assert "Permission denied" in str(error)
        assert "/root/.antipattern" in str(error)

    def test_already_exists_scenario(self):
        """既存ディレクトリシナリオのテスト"""
        error = DirectoryCreationError("Directory already exists: .antipattern")
        assert "already exists" in str(error)


class TestGitignoreUpdateError:
    """.gitignore更新エラーのテスト"""

    def test_inheritance(self):
        """継承関係のテスト"""
        error = GitignoreUpdateError("Failed to update .gitignore")
        assert isinstance(error, GitignoreUpdateError)
        assert isinstance(error, AntipatternGuardError)

    def test_typical_scenarios(self):
        """典型的なシナリオのテスト"""
        scenarios = [
            "File not found: .gitignore",
            "Permission denied: cannot write to .gitignore",
            "Invalid pattern in .gitignore",
            "Failed to add .antipattern/ to .gitignore",
        ]
        for scenario in scenarios:
            error = GitignoreUpdateError(scenario)
            assert str(error) == scenario

    def test_with_line_info(self):
        """行情報付きエラーのテスト"""
        error = GitignoreUpdateError("Error at line 42: invalid pattern")
        assert "line 42" in str(error)


class TestInitializationError:
    """初期化エラーのテスト"""

    def test_inheritance(self):
        """継承関係のテスト"""
        error = InitializationError("Initialization failed")
        assert isinstance(error, InitializationError)
        assert isinstance(error, AntipatternGuardError)

    def test_common_scenarios(self):
        """一般的なシナリオのテスト"""
        scenarios = [
            "Project already initialized",
            "Cannot initialize: not a git repository",
            "Failed to create .antipattern directory",
            "Configuration template not found",
        ]
        for scenario in scenarios:
            error = InitializationError(scenario)
            assert str(error) == scenario

    def test_with_suggestions(self):
        """提案付きエラーのテスト"""
        error = InitializationError(
            "Already initialized. Use --force to reinitialize"
        )
        assert "Use --force" in str(error)

    def test_chained_initialization_error(self):
        """連鎖初期化エラーのテスト"""
        try:
            try:
                raise DirectoryCreationError("Cannot create directory")
            except DirectoryCreationError as e:
                raise InitializationError("Initialization failed") from e
        except InitializationError as e:
            assert e.__cause__ is not None
            assert isinstance(e.__cause__, DirectoryCreationError)


class TestValidationError:
    """バリデーションエラーのテスト"""

    def test_inheritance(self):
        """継承関係のテスト"""
        error = ValidationError("Validation failed")
        assert isinstance(error, ValidationError)
        assert isinstance(error, AntipatternGuardError)

    def test_field_validation_errors(self):
        """フィールドバリデーションエラーのテスト"""
        errors = [
            "Field 'version' is required",
            "Invalid type for 'timeout': expected int, got str",
            "Value 'ttl' must be greater than 0",
            "Pattern mismatch for 'model': expected haiku|sonnet|opus",
        ]
        for error_msg in errors:
            error = ValidationError(error_msg)
            assert str(error) == error_msg

    def test_multiple_validation_errors(self):
        """複数バリデーションエラーのテスト"""
        error = ValidationError(
            "Multiple validation errors:\n"
            "- Field 'name' is required\n"
            "- Invalid value for 'timeout'"
        )
        assert "Multiple validation errors" in str(error)
        assert "Field 'name' is required" in str(error)

    @given(
        field_name=st.text(min_size=1, max_size=30),
        expected_type=st.sampled_from(["str", "int", "float", "bool", "list", "dict"]),
    )
    def test_property_based_type_errors(self, field_name: str, expected_type: str):
        """型エラーのプロパティベーステスト"""
        error = ValidationError(
            f"Invalid type for '{field_name}': expected {expected_type}"
        )
        assert field_name in str(error)
        assert expected_type in str(error)


class TestFileWriteError:
    """ファイル書き込みエラーのテスト"""

    def test_inheritance(self):
        """継承関係のテスト"""
        error = FileWriteError("Failed to write file")
        assert isinstance(error, FileWriteError)
        assert isinstance(error, AntipatternGuardError)

    def test_common_file_errors(self):
        """一般的なファイルエラーのテスト"""
        scenarios = [
            "Permission denied: config.yaml",
            "Disk full: cannot write to .antipattern/results/report.json",
            "File is locked: .antipattern/.cache/data.pkl",
            "Invalid path: /nonexistent/directory/file.txt",
        ]
        for scenario in scenarios:
            error = FileWriteError(scenario)
            assert str(error) == scenario

    def test_with_errno_info(self):
        """errno情報付きエラーのテスト"""
        error = FileWriteError("[Errno 13] Permission denied: 'file.txt'")
        assert "Errno 13" in str(error)
        assert "Permission denied" in str(error)

    @given(filename=st.text(min_size=1, max_size=255))
    def test_property_based_filenames(self, filename: str):
        """ファイル名のプロパティベーステスト"""
        error = FileWriteError(f"Cannot write to file: {filename}")
        assert filename in str(error)


class TestExceptionHierarchy:
    """例外階層全体のテスト"""

    def test_all_exceptions_inherit_from_base(self):
        """すべての例外が基底クラスを継承"""
        exception_classes = [
            ConfigurationError,
            DirectoryCreationError,
            GitignoreUpdateError,
            InitializationError,
            ValidationError,
            FileWriteError,
        ]
        for exc_class in exception_classes:
            assert issubclass(exc_class, AntipatternGuardError)
            assert issubclass(exc_class, Exception)

    def test_catch_by_base_class(self):
        """基底クラスでのキャッチテスト"""
        exception_classes = [
            ConfigurationError,
            DirectoryCreationError,
            GitignoreUpdateError,
            InitializationError,
            ValidationError,
            FileWriteError,
        ]

        for exc_class in exception_classes:
            with pytest.raises(AntipatternGuardError):
                raise exc_class("Test error")

    def test_specific_catch(self):
        """特定例外のキャッチテスト"""

        def raise_config_error():
            raise ConfigurationError("Config error")

        with pytest.raises(ConfigurationError) as exc_info:
            raise_config_error()
        assert isinstance(exc_info.value, ConfigurationError)
        assert not isinstance(exc_info.value, ValidationError)

    def test_exception_chain_handling(self):
        """例外チェーンのハンドリングテスト"""
        try:
            try:
                try:
                    raise FileWriteError("Cannot write file")
                except FileWriteError as e:
                    raise DirectoryCreationError("Directory error") from e
            except DirectoryCreationError as e:
                raise InitializationError("Init failed") from e
        except InitializationError as e:
            # チェーンの検証
            assert str(e) == "Init failed"
            assert e.__cause__ is not None
            assert isinstance(e.__cause__, DirectoryCreationError)
            assert e.__cause__.__cause__ is not None
            assert isinstance(e.__cause__.__cause__, FileWriteError)


class TestExceptionUsagePatterns:
    """例外使用パターンのテスト"""

    def test_context_manager_pattern(self):
        """コンテキストマネージャーパターンのテスト"""

        class ConfigManager:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_val, exc_tb):
                if exc_type is ValidationError:
                    # ValidationErrorを ConfigurationError に変換
                    raise ConfigurationError("Configuration validation failed") from exc_val
                return False

        with pytest.raises(ConfigurationError) as exc_info:
            with ConfigManager():
                raise ValidationError("Invalid value")

        assert "Configuration validation failed" in str(exc_info.value)

    def test_error_aggregation_pattern(self):
        """エラー集約パターンのテスト"""
        errors = []

        # 複数のバリデーションエラーを収集
        try:
            raise ValidationError("Field 'name' is required")
        except ValidationError as e:
            errors.append(e)

        try:
            raise ValidationError("Invalid type for 'timeout'")
        except ValidationError as e:
            errors.append(e)

        if errors:
            combined_message = "Multiple errors:\n" + "\n".join(
                f"- {str(e)}" for e in errors
            )
            final_error = ValidationError(combined_message)
            assert "Multiple errors" in str(final_error)
            assert "Field 'name' is required" in str(final_error)
            assert "Invalid type for 'timeout'" in str(final_error)

    def test_retry_pattern(self):
        """リトライパターンのテスト"""
        attempts = 0
        max_attempts = 3

        with pytest.raises(FileWriteError):
            while attempts < max_attempts:
                attempts += 1
                try:
                    # ファイル書き込みの模擬
                    raise FileWriteError(f"Attempt {attempts} failed")
                except FileWriteError:
                    if attempts >= max_attempts:
                        raise
                    continue  # リトライ

        assert attempts == max_attempts

    def test_fallback_pattern(self):
        """フォールバックパターンのテスト"""

        def load_config(path: str):
            if "invalid" in path:
                raise ConfigurationError(f"Cannot load config from {path}")
            return {"loaded": True}

        def load_with_fallback():
            paths = ["invalid/config.yaml", "also_invalid.yaml", "valid.yaml"]
            last_error = None

            for path in paths:
                try:
                    return load_config(path)
                except ConfigurationError as e:
                    last_error = e
                    continue

            if last_error:
                raise InitializationError("All config paths failed") from last_error

        # 成功ケース
        result = load_with_fallback()
        assert result == {"loaded": True}

        # 失敗ケース
        def load_config_always_fails(path: str):
            raise ConfigurationError(f"Cannot load config from {path}")

        def load_with_fallback_fails():
            paths = ["invalid1.yaml", "invalid2.yaml"]
            last_error = None

            for path in paths:
                try:
                    return load_config_always_fails(path)
                except ConfigurationError as e:
                    last_error = e
                    continue

            if last_error:
                raise InitializationError("All config paths failed") from last_error

        with pytest.raises(InitializationError) as exc_info:
            load_with_fallback_fails()
        assert "All config paths failed" in str(exc_info.value)


class TestExceptionStringRepresentation:
    """例外の文字列表現のテスト"""

    def test_str_representation(self):
        """__str__表現のテスト"""
        error = AntipatternGuardError("Test message")
        assert str(error) == "Test message"

    def test_repr_representation(self):
        """__repr__表現のテスト"""
        error = AntipatternGuardError("Test message")
        assert "AntipatternGuardError" in repr(error)

    def test_unicode_in_messages(self):
        """メッセージ内のUnicode文字のテスト"""
        messages = [
            "エラーが発生しました",
            "错误发生了",
            "Une erreur s'est produite",
            "🚨 Error occurred! 🚨",
            "Ошибка произошла",
        ]
        for message in messages:
            error = AntipatternGuardError(message)
            assert str(error) == message

    def test_multiline_messages(self):
        """複数行メッセージのテスト"""
        message = """Configuration error:
        - Missing field 'name'
        - Invalid type for 'timeout'
        - Unknown option 'invalid_key'"""

        error = ConfigurationError(message)
        assert "Missing field 'name'" in str(error)
        assert "Invalid type for 'timeout'" in str(error)
        assert "Unknown option 'invalid_key'" in str(error)


class TestPerformance:
    """パフォーマンステスト"""

    @pytest.mark.benchmark
    def test_exception_creation_performance(self, benchmark: Any):
        """例外作成のパフォーマンス"""

        def create_exception():
            return AntipatternGuardError("Performance test error")

        result = benchmark(create_exception)
        assert isinstance(result, AntipatternGuardError)

    @pytest.mark.benchmark
    def test_exception_raising_performance(self, benchmark: Any):
        """例外発生のパフォーマンス"""

        def raise_and_catch():
            try:
                raise ValidationError("Performance test")
            except ValidationError:
                pass

        benchmark(raise_and_catch)

    @pytest.mark.benchmark
    def test_exception_chain_performance(self, benchmark: Any):
        """例外チェーンのパフォーマンス"""

        def create_chain():
            try:
                try:
                    raise FileWriteError("Base error")
                except FileWriteError as e:
                    raise InitializationError("Chained error") from e
            except InitializationError:
                pass

        benchmark(create_chain)