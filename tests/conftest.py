"""
共通テストフィクスチャとヘルパー関数
TDD原則（C010）とDRY原則（C012）に基づく共通テスト基盤
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, Any, Generator
from unittest.mock import MagicMock

import pytest
import yaml
from freezegun import freeze_time
from pydantic import BaseModel

if TYPE_CHECKING:
    pass

# プロジェクトのルートをPythonパスに追加
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

# テスト実行時の環境変数設定
os.environ["ANTIPATTERN_GUARD_ENV"] = "test"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


# ========================================
# 基本フィクスチャ
# ========================================


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """一時ディレクトリのフィクスチャ"""
    with TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def temp_project_dir(temp_dir: Path) -> Generator[Path, None, None]:
    """プロジェクト構造を持つ一時ディレクトリ"""
    project_dir = temp_dir / "test_project"
    project_dir.mkdir(parents=True, exist_ok=True)

    # 基本的なプロジェクト構造を作成
    (project_dir / ".git").mkdir(exist_ok=True)
    (project_dir / "src").mkdir(exist_ok=True)
    (project_dir / ".gitignore").touch()

    yield project_dir

    # クリーンアップは自動


@pytest.fixture
def antipattern_dir(temp_project_dir: Path) -> Path:
    """.antipatternディレクトリを持つプロジェクト"""
    antipattern_path = temp_project_dir / ".antipattern"
    antipattern_path.mkdir(exist_ok=True)
    return antipattern_path


# ========================================
# 設定関連フィクスチャ
# ========================================


@pytest.fixture
def sample_config_data() -> dict[str, Any]:
    """サンプル設定データ"""
    return {
        "version": "1.0.0",
        "project": {
            "name": "test_project",
            "description": "Test project for antipattern-guard",
            "root_path": ".",
        },
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
            "temperature": 0.7,
            "max_tokens": 2000,
            "timeout": 30,
        },
        "rules": {
            "enabled": True,
            "custom_rules_path": ".antipattern/rules",
            "severity_levels": ["error", "warning", "info"],
        },
        "prompts": {
            "template_path": ".antipattern/prompts",
            "language": "ja",
        },
        "output": {
            "format": "json",
            "output_path": ".antipattern/reports",
            "verbose": False,
        },
        "cache": {
            "enabled": True,
            "cache_path": ".antipattern/.cache",
            "ttl": 3600,
        },
    }


@pytest.fixture
def sample_yaml_config(
    temp_project_dir: Path, sample_config_data: dict[str, Any]
) -> Path:
    """YAMLファイルとして保存された設定"""
    config_path = temp_project_dir / ".antipattern" / "config.yaml"
    config_path.parent.mkdir(parents=True, exist_ok=True)

    with open(config_path, "w", encoding="utf-8") as f:
        yaml.dump(sample_config_data, f, default_flow_style=False, allow_unicode=True)

    return config_path


# ========================================
# モック関連フィクスチャ
# ========================================


@pytest.fixture
def mock_llm_client() -> MagicMock:
    """LLMクライアントのモック"""
    mock = MagicMock()
    mock.generate.return_value = {
        "response": "モックレスポンス",
        "tokens_used": 100,
        "model": "gpt-4",
    }
    return mock


@pytest.fixture
def mock_file_system(monkeypatch: pytest.MonkeyPatch) -> None:
    """ファイルシステム操作のモック"""
    mock_open = MagicMock()
    mock_open.return_value.__enter__ = MagicMock(return_value=mock_open)
    mock_open.return_value.__exit__ = MagicMock(return_value=None)
    monkeypatch.setattr("builtins.open", mock_open)


@pytest.fixture
def frozen_time():
    """時刻を固定するフィクスチャ"""
    with freeze_time("2024-01-01 12:00:00"):
        yield


# ========================================
# テストデータビルダー
# ========================================


class TestDataBuilder:
    """テストデータ生成ヘルパー"""

    @staticmethod
    def create_project_config(**kwargs: Any) -> dict[str, Any]:
        """ProjectConfig用のテストデータ生成"""
        base_config = {
            "name": kwargs.get("name", "test_project"),
            "version": kwargs.get("version", "0.0.1"),
            "description": kwargs.get("description", "Test project"),
            "models": TestDataBuilder.create_models_config(),
            "rules": TestDataBuilder.create_rules_config(),
            "prompts": TestDataBuilder.create_prompts_config(),
            "output": TestDataBuilder.create_output_config(),
            "cache": TestDataBuilder.create_cache_config(),
        }
        base_config.update(kwargs)
        return base_config

    @staticmethod
    def create_models_config(**kwargs: Any) -> dict[str, Any]:
        """ModelsConfig用のテストデータ生成"""
        base_config = {
            "provider": kwargs.get("provider", "openai"),
            "model_name": kwargs.get("model_name", "gpt-4"),
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens", 2000),
            "timeout": kwargs.get("timeout", 30),
        }
        base_config.update(kwargs)
        return base_config

    @staticmethod
    def create_rules_config(**kwargs: Any) -> dict[str, Any]:
        """RulesConfig用のテストデータ生成"""
        base_config = {
            "enabled": kwargs.get("enabled", True),
            "custom_rules_path": kwargs.get("custom_rules_path", ".antipattern/rules"),
            "severity_levels": kwargs.get(
                "severity_levels", ["error", "warning", "info"]
            ),
        }
        base_config.update(kwargs)
        return base_config

    @staticmethod
    def create_prompts_config(**kwargs: Any) -> dict[str, Any]:
        """PromptsConfig用のテストデータ生成"""
        base_config = {
            "template_path": kwargs.get("template_path", ".antipattern/prompts"),
            "language": kwargs.get("language", "ja"),
        }
        base_config.update(kwargs)
        return base_config

    @staticmethod
    def create_output_config(**kwargs: Any) -> dict[str, Any]:
        """OutputConfig用のテストデータ生成"""
        base_config = {
            "format": kwargs.get("format", "json"),
            "output_path": kwargs.get("output_path", ".antipattern/reports"),
            "verbose": kwargs.get("verbose", False),
        }
        base_config.update(kwargs)
        return base_config

    @staticmethod
    def create_cache_config(**kwargs: Any) -> dict[str, Any]:
        """CacheConfig用のテストデータ生成"""
        base_config = {
            "enabled": kwargs.get("enabled", True),
            "cache_path": kwargs.get("cache_path", ".antipattern/.cache"),
            "ttl": kwargs.get("ttl", 3600),
        }
        base_config.update(kwargs)
        return base_config


@pytest.fixture
def test_data_builder() -> TestDataBuilder:
    """TestDataBuilderのインスタンス"""
    return TestDataBuilder()


# ========================================
# カスタムアサーション
# ========================================


class CustomAssertions:
    """カスタムアサーションヘルパー"""

    @staticmethod
    def assert_valid_pydantic_model(model: BaseModel) -> None:
        """Pydanticモデルのバリデーション確認"""
        assert isinstance(model, BaseModel)
        # モデルが有効であることを確認
        model.model_validate(model.model_dump())

    @staticmethod
    def assert_file_created(file_path: Path) -> None:
        """ファイルが作成されたことを確認"""
        assert file_path.exists(), f"File {file_path} should exist"
        assert file_path.is_file(), f"{file_path} should be a file"

    @staticmethod
    def assert_directory_structure(
        base_path: Path, expected_structure: list[str]
    ) -> None:
        """ディレクトリ構造が期待通りか確認"""
        for relative_path in expected_structure:
            full_path = base_path / relative_path
            assert full_path.exists(), f"Expected path {full_path} does not exist"

    @staticmethod
    def assert_yaml_valid(file_path: Path) -> dict[str, Any]:
        """YAMLファイルが有効であることを確認"""
        with open(file_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        assert data is not None, "YAML file should contain data"
        return data

    @staticmethod
    def assert_exception_message(exception: Exception, expected_message: str) -> None:
        """例外メッセージが期待通りか確認"""
        assert expected_message in str(exception), (
            f"Expected '{expected_message}' in exception message"
        )


@pytest.fixture
def assert_custom() -> CustomAssertions:
    """カスタムアサーションのインスタンス"""
    return CustomAssertions()


# ========================================
# パフォーマンステスト用フィクスチャ
# ========================================


@pytest.fixture
def benchmark_threshold() -> dict[str, float]:
    """パフォーマンステストの閾値"""
    return {
        "unit_test_max_duration": 1.0,  # 単体テスト最大実行時間（秒）
        "integration_test_max_duration": 5.0,  # 統合テスト最大実行時間（秒）
        "e2e_test_max_duration": 30.0,  # E2Eテスト最大実行時間（秒）
    }


# ========================================
# テスト設定
# ========================================


def pytest_configure(config: pytest.Config) -> None:
    """pytest設定のカスタマイズ"""
    config.addinivalue_line(
        "markers",
        "unit: Mark test as a unit test",
    )
    config.addinivalue_line(
        "markers",
        "integration: Mark test as an integration test",
    )
    config.addinivalue_line(
        "markers",
        "e2e: Mark test as an end-to-end test",
    )
    config.addinivalue_line(
        "markers",
        "property: Mark test as a property-based test",
    )
    config.addinivalue_line(
        "markers",
        "slow: Mark test as slow (>1s)",
    )
    config.addinivalue_line(
        "markers",
        "benchmark: Mark test as a performance benchmark",
    )


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    """テストコレクション時の処理"""
    for item in items:
        # テストファイルパスに基づいて自動的にマーカーを付与
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "e2e" in str(item.fspath):
            item.add_marker(pytest.mark.e2e)
        elif "property" in str(item.fspath):
            item.add_marker(pytest.mark.property)
