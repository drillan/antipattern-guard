"""
カスタムアサーション関数
テストの可読性と保守性を向上させるための専用アサーション
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml
from pydantic import BaseModel, ValidationError

if TYPE_CHECKING:
    from collections.abc import Sequence


class AssertionHelpers:
    """テスト用カスタムアサーション集"""

    @staticmethod
    def assert_pydantic_validation_error(
        model_class: type[BaseModel],
        data: dict[str, Any],
        expected_field: str | None = None,
        expected_error_type: str | None = None,
    ) -> ValidationError:
        """
        Pydanticモデルのバリデーションエラーを検証

        Args:
            model_class: テスト対象のPydanticモデルクラス
            data: バリデーションエラーを起こすデータ
            expected_field: エラーが発生すると期待されるフィールド名
            expected_error_type: 期待されるエラータイプ

        Returns:
            発生したValidationError

        Raises:
            AssertionError: 期待されるエラーが発生しない場合
        """
        try:
            model_class(**data)
            raise AssertionError(
                f"Expected ValidationError for {model_class.__name__} with data {data}"
            )
        except ValidationError as e:
            if expected_field:
                error_fields = [error["loc"][0] for error in e.errors() if error["loc"]]
                assert expected_field in error_fields, (
                    f"Expected error on field '{expected_field}', but got errors on {error_fields}"
                )

            if expected_error_type:
                error_types = [error["type"] for error in e.errors()]
                assert expected_error_type in error_types, (
                    f"Expected error type '{expected_error_type}', but got {error_types}"
                )

            return e

    @staticmethod
    def assert_model_field_default(
        model_instance: BaseModel,
        field_name: str,
        expected_default: Any,
    ) -> None:
        """
        モデルフィールドのデフォルト値を検証

        Args:
            model_instance: テスト対象のモデルインスタンス
            field_name: 検証するフィールド名
            expected_default: 期待されるデフォルト値
        """
        actual_value = getattr(model_instance, field_name)
        assert actual_value == expected_default, (
            f"Field '{field_name}' expected default '{expected_default}', but got '{actual_value}'"
        )

    @staticmethod
    def assert_model_serialization(
        model_instance: BaseModel,
        expected_keys: list[str] | None = None,
        excluded_keys: list[str] | None = None,
    ) -> dict[str, Any]:
        """
        モデルのシリアライゼーションを検証

        Args:
            model_instance: テスト対象のモデルインスタンス
            expected_keys: 期待されるキーのリスト
            excluded_keys: 除外されるべきキーのリスト

        Returns:
            シリアライズされた辞書
        """
        serialized = model_instance.model_dump()

        if expected_keys:
            actual_keys = set(serialized.keys())
            expected_keys_set = set(expected_keys)
            missing_keys = expected_keys_set - actual_keys
            assert not missing_keys, (
                f"Missing expected keys in serialization: {missing_keys}"
            )

        if excluded_keys:
            actual_keys = set(serialized.keys())
            excluded_keys_set = set(excluded_keys)
            unexpected_keys = actual_keys & excluded_keys_set
            assert not unexpected_keys, (
                f"Unexpected keys in serialization: {unexpected_keys}"
            )

        return serialized

    @staticmethod
    def assert_file_content_valid(
        file_path: Path,
        file_type: str = "yaml",
        required_keys: list[str] | None = None,
    ) -> dict[str, Any]:
        """
        ファイル内容の妥当性を検証

        Args:
            file_path: 検証するファイルパス
            file_type: ファイルタイプ（yaml, json）
            required_keys: 必須キーのリスト

        Returns:
            パースされたファイル内容
        """
        assert file_path.exists(), f"File {file_path} does not exist"
        assert file_path.is_file(), f"{file_path} is not a file"

        with open(file_path, "r", encoding="utf-8") as f:
            if file_type == "yaml":
                content = yaml.safe_load(f)
            elif file_type == "json":
                content = json.load(f)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")

        assert content is not None, f"File {file_path} is empty or invalid"

        if required_keys and isinstance(content, dict):
            missing_keys = set(required_keys) - set(content.keys())
            assert not missing_keys, (
                f"Missing required keys in {file_path}: {missing_keys}"
            )

        return content

    @staticmethod
    def assert_directory_permissions(
        directory_path: Path,
        expected_mode: int = 0o755,
    ) -> None:
        """
        ディレクトリのパーミッションを検証

        Args:
            directory_path: 検証するディレクトリパス
            expected_mode: 期待されるパーミッション（8進数）
        """
        assert directory_path.exists(), f"Directory {directory_path} does not exist"
        assert directory_path.is_dir(), f"{directory_path} is not a directory"

        actual_mode = directory_path.stat().st_mode & 0o777
        assert actual_mode == expected_mode, (
            f"Directory {directory_path} has mode {oct(actual_mode)}, expected {oct(expected_mode)}"
        )

    @staticmethod
    def assert_exception_chain(
        exception: Exception,
        expected_chain: Sequence[type[Exception]],
    ) -> None:
        """
        例外チェーンを検証

        Args:
            exception: 検証する例外
            expected_chain: 期待される例外タイプのチェーン
        """
        current_exception: Exception | None = exception
        for i, expected_type in enumerate(expected_chain):
            assert current_exception is not None, (
                f"Exception chain ended unexpectedly at position {i}"
            )
            assert isinstance(current_exception, expected_type), (
                f"Expected {expected_type.__name__} at position {i}, got {type(current_exception).__name__}"
            )
            current_exception = getattr(current_exception, "__cause__", None)

    @staticmethod
    def assert_config_merge(
        base_config: dict[str, Any],
        override_config: dict[str, Any],
        merged_config: dict[str, Any],
    ) -> None:
        """
        設定のマージが正しく行われたことを検証

        Args:
            base_config: ベース設定
            override_config: オーバーライド設定
            merged_config: マージ後の設定
        """

        def check_merge(
            base: dict, override: dict, merged: dict, path: str = ""
        ) -> None:
            for key in override:
                current_path = f"{path}.{key}" if path else key
                assert key in merged, (
                    f"Override key '{current_path}' not found in merged config"
                )

                if isinstance(override[key], dict) and isinstance(base.get(key), dict):
                    check_merge(
                        base.get(key, {}), override[key], merged[key], current_path
                    )
                else:
                    assert merged[key] == override[key], (
                        f"Value at '{current_path}' not properly overridden. Expected {override[key]}, got {merged[key]}"
                    )

            for key in base:
                current_path = f"{path}.{key}" if path else key
                if key not in override:
                    assert key in merged, (
                        f"Base key '{current_path}' not found in merged config"
                    )
                    if isinstance(base[key], dict):
                        assert merged[key] == base[key], (
                            f"Base value at '{current_path}' was modified"
                        )

        check_merge(base_config, override_config, merged_config)

    @staticmethod
    def assert_command_output(
        output: str,
        expected_patterns: list[str] | None = None,
        unexpected_patterns: list[str] | None = None,
    ) -> None:
        """
        コマンド出力を検証

        Args:
            output: コマンドの出力文字列
            expected_patterns: 含まれるべきパターンのリスト
            unexpected_patterns: 含まれてはいけないパターンのリスト
        """
        if expected_patterns:
            for pattern in expected_patterns:
                assert pattern in output, (
                    f"Expected pattern '{pattern}' not found in output:\n{output}"
                )

        if unexpected_patterns:
            for pattern in unexpected_patterns:
                assert pattern not in output, (
                    f"Unexpected pattern '{pattern}' found in output:\n{output}"
                )

    @staticmethod
    def assert_performance(
        execution_time: float,
        max_time: float,
        operation_name: str = "Operation",
    ) -> None:
        """
        パフォーマンス要件を検証

        Args:
            execution_time: 実際の実行時間（秒）
            max_time: 最大許容時間（秒）
            operation_name: 操作名（エラーメッセージ用）
        """
        assert execution_time <= max_time, (
            f"{operation_name} took {execution_time:.3f}s, exceeding limit of {max_time:.3f}s"
        )


# グローバルインスタンスとして提供
assertions = AssertionHelpers()
