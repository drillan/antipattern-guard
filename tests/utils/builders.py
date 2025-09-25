"""
テストデータビルダー
Factory-boyパターンに基づくテストデータ生成
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import factory
from factory import Factory
from faker import Faker

# Antipattern Guardのモデルをインポート
from antipattern_guard.core.models import (
    CacheConfig,
    InitOptions,
    ModelsConfig,
    OutputConfig,
    ProjectConfig,
    PromptsConfig,
    RulesConfig,
)

fake = Faker("ja_JP")


class PromptsConfigFactory(Factory):
    """PromptsConfig用のファクトリー"""

    class Meta:
        model = PromptsConfig

    system: str = factory.LazyFunction(lambda: f"prompts/{fake.word()}.md")
    detection: str = factory.LazyFunction(lambda: f"prompts/{fake.word()}.md")
    compression: str = factory.LazyFunction(lambda: f"prompts/{fake.word()}.md")


class RulesConfigFactory(Factory):
    """RulesConfig用のファクトリー"""

    class Meta:
        model = RulesConfig

    sources: list[str] = factory.LazyFunction(
        lambda: [f".antipattern/rules/*.{ext}" for ext in ["md", "yaml"]]
    )
    auto_discover: bool = factory.Faker("boolean")


class OutputConfigFactory(Factory):
    """OutputConfig用のファクトリー"""

    class Meta:
        model = OutputConfig

    format: str = factory.Faker(
        "random_element", elements=["json", "yaml"]
    )  # 正しいフォーマットのみ
    default_dir: str = factory.LazyFunction(
        lambda: f".antipattern/results/{fake.word()}"
    )
    auto_save: bool = factory.Faker("boolean")
    rich_display: bool = factory.Faker("boolean")


class CacheConfigFactory(Factory):
    """CacheConfig用のファクトリー"""

    class Meta:
        model = CacheConfig

    enabled: bool = True
    directory: str = factory.LazyFunction(lambda: f".antipattern/cache/{fake.word()}")
    ttl: int = factory.Faker(
        "random_int", min=1, max=86400
    )  # min=1 because gt=0 validation


class ModelsConfigFactory(Factory):
    """ModelsConfig用のファクトリー"""

    class Meta:
        model = ModelsConfig

    haiku: dict[str, int] = factory.LazyFunction(
        lambda: {
            "timeout": fake.random_int(10, 60),
            "max_tokens": fake.random_int(500, 1500),
        }
    )
    sonnet: dict[str, int] = factory.LazyFunction(
        lambda: {
            "timeout": fake.random_int(30, 90),
            "max_tokens": fake.random_int(1000, 3000),
        }
    )
    opus: dict[str, int] = factory.LazyFunction(
        lambda: {
            "timeout": fake.random_int(60, 180),
            "max_tokens": fake.random_int(2000, 6000),
        }
    )


class ProjectConfigFactory(Factory):
    """ProjectConfig用のファクトリー"""

    class Meta:
        model = ProjectConfig

    version: str = factory.LazyFunction(
        lambda: f"{fake.random_int(0, 9)}.{fake.random_int(0, 9)}.{fake.random_int(0, 9)}"
    )
    model: str | None = factory.Faker(
        "random_element", elements=[None, "haiku", "sonnet", "opus"]
    )
    prompts: PromptsConfig | None = factory.SubFactory(PromptsConfigFactory)
    rules: RulesConfig = factory.SubFactory(RulesConfigFactory)
    output: OutputConfig = factory.SubFactory(OutputConfigFactory)
    cache: CacheConfig = factory.SubFactory(CacheConfigFactory)
    models: ModelsConfig | None = factory.SubFactory(ModelsConfigFactory)


class InitOptionsFactory(Factory):
    """InitOptions用のファクトリー"""

    class Meta:
        model = InitOptions

    interactive: bool = factory.Faker("boolean")
    with_samples: bool = factory.Faker("boolean")
    with_prompts: bool = factory.Faker("boolean")
    force: bool = False
    migrate_from: Path | None = None
    model: str | None = factory.Faker(
        "random_element", elements=[None, "haiku", "sonnet", "opus"]
    )
    no_gitignore: bool = factory.Faker("boolean")


@dataclass
class TestDataScenarios:
    """
    テストシナリオ用のデータセット
    特定のテストケース用に事前定義されたデータの組み合わせ
    """

    @staticmethod
    def minimal_config() -> dict[str, Any]:
        """最小限の設定データ"""
        return {
            "name": "minimal_project",
            "version": "0.0.1",
            "models": {
                "provider": "openai",
                "model_name": "gpt-4",
            },
        }

    @staticmethod
    def invalid_config_missing_required() -> dict[str, Any]:
        """必須フィールドが欠けている無効な設定"""
        return {
            "version": "0.0.1",
            # nameフィールドが欠けている
        }

    @staticmethod
    def invalid_config_wrong_types() -> dict[str, Any]:
        """型が間違っている無効な設定"""
        return {
            "name": 123,  # should be string
            "version": "0.0.1",
            "models": {
                "provider": "openai",
                "model_name": "gpt-4",
                "temperature": "hot",  # should be float
                "max_tokens": "many",  # should be int
            },
        }

    @staticmethod
    def config_with_environment_overrides() -> dict[str, Any]:
        """環境変数でオーバーライドされることを想定した設定"""
        return {
            "name": "env_test_project",
            "version": "0.0.1",
            "models": {
                "provider": "${ANTIPATTERN_MODEL_PROVIDER}",
                "model_name": "${ANTIPATTERN_MODEL_NAME}",
                "api_key": "${ANTIPATTERN_API_KEY}",
            },
        }

    @staticmethod
    def large_config() -> dict[str, Any]:
        """大規模な設定データ（パフォーマンステスト用）"""
        return {
            "name": "large_project",
            "version": "1.0.0",
            "description": fake.text(max_nb_chars=1000),
            "prompts": {
                "template_path": ".antipattern/prompts",
                "language": "ja",
                "max_prompt_length": 10000,
                "system_prompt": fake.text(max_nb_chars=500),
                "user_prompt_template": fake.text(max_nb_chars=500),
                "custom_templates": {
                    f"template_{i}": fake.text(max_nb_chars=200) for i in range(50)
                },
            },
            "rules": {
                "enabled": True,
                "custom_rules_path": ".antipattern/rules",
                "severity_levels": ["critical", "error", "warning", "info", "debug"],
                "custom_rules": [
                    {
                        "id": f"rule_{i}",
                        "name": fake.sentence(),
                        "description": fake.paragraph(),
                        "severity": fake.random_element(
                            elements=["error", "warning", "info"]
                        ),
                        "pattern": fake.word(),
                    }
                    for i in range(100)
                ],
            },
            "output": {
                "format": "json",
                "output_path": ".antipattern/reports",
                "verbose": True,
                "show_details": True,
                "save_to_file": True,
            },
            "cache": {
                "enabled": True,
                "cache_path": ".antipattern/.cache",
                "ttl": 3600,
                "max_size": 1000,
                "cleanup_interval": 86400,
            },
            "models": {
                "provider": "openai",
                "model_name": "gpt-4",
                "temperature": 0.7,
                "max_tokens": 2000,
                "timeout": 60,
            },
        }


@dataclass
class FileSystemBuilder:
    """テスト用のファイルシステム構造を構築"""

    base_path: Path

    def create_project_structure(
        self, with_git: bool = True, with_antipattern: bool = False
    ) -> None:
        """プロジェクト構造を作成"""
        self.base_path.mkdir(parents=True, exist_ok=True)

        if with_git:
            (self.base_path / ".git").mkdir(exist_ok=True)
            (self.base_path / ".gitignore").touch()

        if with_antipattern:
            self.create_antipattern_structure()

        # 基本的なプロジェクトファイル
        (self.base_path / "README.md").write_text("# Test Project\n")
        (self.base_path / "pyproject.toml").write_text("[project]\nname = 'test'\n")

        # ソースコードディレクトリ
        src_dir = self.base_path / "src"
        src_dir.mkdir(exist_ok=True)
        (src_dir / "__init__.py").touch()
        (src_dir / "main.py").write_text("def main():\n    pass\n")

    def create_antipattern_structure(self) -> Path:
        """.antipatternディレクトリ構造を作成"""
        antipattern_dir = self.base_path / ".antipattern"
        antipattern_dir.mkdir(exist_ok=True)

        # サブディレクトリ
        (antipattern_dir / "rules").mkdir(exist_ok=True)
        (antipattern_dir / "prompts").mkdir(exist_ok=True)
        (antipattern_dir / "reports").mkdir(exist_ok=True)
        (antipattern_dir / ".cache").mkdir(exist_ok=True)

        # デフォルトファイル
        (antipattern_dir / "config.yaml").touch()

        return antipattern_dir

    def add_sample_files(self, num_files: int = 5) -> list[Path]:
        """サンプルファイルを追加"""
        files = []
        for i in range(num_files):
            file_path = self.base_path / f"sample_{i}.py"
            file_path.write_text(f"# Sample file {i}\nprint('Hello from sample {i}')\n")
            files.append(file_path)
        return files


# テストデータビルダーのヘルパー関数
def create_valid_project_config(**overrides: Any) -> ProjectConfig:
    """有効なProjectConfigインスタンスを生成"""
    return ProjectConfigFactory(**overrides)


def create_invalid_project_config() -> dict[str, Any]:
    """無効なProjectConfig用データを生成"""
    return TestDataScenarios.invalid_config_wrong_types()


def create_file_system_for_test(
    base_path: Path, scenario: str = "basic"
) -> FileSystemBuilder:
    """テスト用ファイルシステムを生成"""
    builder = FileSystemBuilder(base_path)

    if scenario == "basic":
        builder.create_project_structure(with_git=True, with_antipattern=False)
    elif scenario == "initialized":
        builder.create_project_structure(with_git=True, with_antipattern=True)
    elif scenario == "no_git":
        builder.create_project_structure(with_git=False, with_antipattern=False)
    elif scenario == "complex":
        builder.create_project_structure(with_git=True, with_antipattern=True)
        builder.add_sample_files(num_files=10)

    return builder
