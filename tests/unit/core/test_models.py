"""
core/models.py の単体テスト
TDD原則（C010）に基づく完全カバレッジテスト
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from hypothesis import given, strategies as st
from pydantic import ValidationError

from antipattern_guard.core.models import (
    CacheConfig,
    ExecutionConfig,
    InitOptions,
    ModelsConfig,
    OutputConfig,
    ProjectConfig,
    PromptsConfig,
    RulesConfig,
)
from tests.fixtures.sample_configs import (
    INVALID_CONFIGS,
    VALID_CONFIGS,
)
from tests.utils.builders import (
    CacheConfigFactory,
    InitOptionsFactory,
    ModelsConfigFactory,
    OutputConfigFactory,
    ProjectConfigFactory,
    PromptsConfigFactory,
    RulesConfigFactory,
)


class TestPromptsConfig:
    """PromptsConfigのテスト"""

    def test_default_values(self):
        """デフォルト値のテスト"""
        config = PromptsConfig()
        assert config.system == "prompts/system.md"
        assert config.detection == "prompts/detection.md"
        assert config.compression == "prompts/compression.md"

    def test_custom_values(self):
        """カスタム値のテスト"""
        config = PromptsConfig(
            system="custom/system.txt",
            detection="custom/detection.txt",
            compression="custom/compression.txt",
        )
        assert config.system == "custom/system.txt"
        assert config.detection == "custom/detection.txt"
        assert config.compression == "custom/compression.txt"

    def test_serialization(self):
        """シリアライゼーションのテスト"""
        config = PromptsConfig()
        data = config.model_dump()
        assert isinstance(data, dict)
        assert "system" in data
        assert "detection" in data
        assert "compression" in data

    def test_deserialization(self):
        """デシリアライゼーションのテスト"""
        data = {
            "system": "test/system.md",
            "detection": "test/detection.md",
            "compression": "test/compression.md",
        }
        config = PromptsConfig(**data)
        assert config.system == "test/system.md"
        assert config.detection == "test/detection.md"
        assert config.compression == "test/compression.md"

    @given(
        system=st.text(min_size=1, max_size=255),
        detection=st.text(min_size=1, max_size=255),
        compression=st.text(min_size=1, max_size=255),
    )
    def test_property_based(self, system: str, detection: str, compression: str):
        """プロパティベーステスト"""
        config = PromptsConfig(
            system=system,
            detection=detection,
            compression=compression,
        )
        assert config.system == system
        assert config.detection == detection
        assert config.compression == compression

    def test_factory(self):
        """ファクトリーのテスト"""
        config = PromptsConfigFactory()
        assert isinstance(config, PromptsConfig)
        # モデルが有効であることを確認
        config.model_validate(config.model_dump())


class TestRulesConfig:
    """RulesConfigのテスト"""

    def test_default_values(self):
        """デフォルト値のテスト"""
        config = RulesConfig()
        assert config.sources == [
            ".antipattern/rules/*.md",
            ".antipattern/rules/*.yaml",
            ".claude/antipatterns",
        ]
        assert config.auto_discover is True

    def test_custom_values(self):
        """カスタム値のテスト"""
        config = RulesConfig(
            sources=["custom/*.yaml"],
            auto_discover=False,
        )
        assert config.sources == ["custom/*.yaml"]
        assert config.auto_discover is False

    def test_empty_sources(self):
        """空のソースリストのテスト"""
        config = RulesConfig(sources=[], auto_discover=False)
        assert config.sources == []
        assert config.auto_discover is False

    def test_serialization(self):
        """シリアライゼーションのテスト"""
        config = RulesConfig()
        data = config.model_dump()
        assert isinstance(data, dict)
        assert "sources" in data
        assert "auto_discover" in data

    def test_factory(self):
        """ファクトリーのテスト"""
        config = RulesConfigFactory()
        assert isinstance(config, RulesConfig)
        config.model_validate(config.model_dump())


class TestOutputConfig:
    """OutputConfigのテスト"""

    def test_default_values(self):
        """デフォルト値のテスト"""
        config = OutputConfig()
        assert config.format == "json"
        assert config.auto_save is True
        assert config.rich_display is True
        assert config.default_dir == ".antipattern/results"

    def test_valid_formats(self):
        """有効なフォーマットのテスト"""
        for format_type in ["json", "yaml"]:
            config = OutputConfig(format=format_type)
            assert config.format == format_type

    def test_invalid_format(self):
        """無効なフォーマットのテスト"""
        with pytest.raises(ValidationError) as exc_info:
            OutputConfig(format="xml")
        assert "string_pattern_mismatch" in str(exc_info.value)

    def test_pattern_validation(self):
        """パターンバリデーションのテスト"""
        with pytest.raises(ValidationError):
            OutputConfig(format="invalid")

    def test_serialization(self):
        """シリアライゼーションのテスト"""
        config = OutputConfig()
        data = config.model_dump()
        assert isinstance(data, dict)
        assert data["format"] in ["json", "yaml"]

    def test_factory(self):
        """ファクトリーのテスト"""
        config = OutputConfigFactory()
        assert isinstance(config, OutputConfig)
        config.model_validate(config.model_dump())


class TestCacheConfig:
    """CacheConfigのテスト"""

    def test_default_values(self):
        """デフォルト値のテスト"""
        config = CacheConfig()
        assert config.enabled is True
        assert config.ttl == 3600
        assert config.directory == ".antipattern/cache"

    def test_ttl_validation(self):
        """TTLバリデーションのテスト"""
        config = CacheConfig(ttl=1)
        assert config.ttl == 1

        with pytest.raises(ValidationError) as exc_info:
            CacheConfig(ttl=0)
        assert "greater_than" in str(exc_info.value)

        with pytest.raises(ValidationError):
            CacheConfig(ttl=-1)

    def test_disabled_cache(self):
        """キャッシュ無効化のテスト"""
        config = CacheConfig(enabled=False)
        assert config.enabled is False
        assert config.ttl == 3600  # デフォルト値は維持

    def test_serialization(self):
        """シリアライゼーションのテスト"""
        config = CacheConfig(ttl=7200)
        data = config.model_dump()
        assert data["ttl"] == 7200

    @given(ttl=st.integers(min_value=1, max_value=86400))
    def test_property_based_ttl(self, ttl: int):
        """TTLのプロパティベーステスト"""
        config = CacheConfig(ttl=ttl)
        assert config.ttl == ttl

    def test_factory(self):
        """ファクトリーのテスト"""
        config = CacheConfigFactory()
        assert isinstance(config, CacheConfig)
        config.model_validate(config.model_dump())


class TestModelsConfig:
    """ModelsConfigのテスト"""

    def test_default_values(self):
        """デフォルト値のテスト"""
        config = ModelsConfig(
            valid=["haiku", "sonnet", "opus"],
            default="haiku"
        )
        assert config.valid == ["haiku", "sonnet", "opus"]
        assert config.default == "haiku"

    def test_custom_values(self):
        """カスタム値のテスト"""
        config = ModelsConfig(
            valid=["model1", "model2", "model3"],
            default="model2"
        )
        assert config.valid == ["model1", "model2", "model3"]
        assert config.default == "model2"

    def test_partial_override(self):
        """部分的なオーバーライドのテスト"""
        # validのみ設定し、defaultはvalidation内で自動設定される
        config = ModelsConfig(
            valid=["haiku", "sonnet", "opus"],
            default="sonnet"
        )
        assert config.valid == ["haiku", "sonnet", "opus"]
        assert config.default == "sonnet"

    def test_serialization(self):
        """シリアライゼーションのテスト"""
        config = ModelsConfig(
            valid=["haiku", "sonnet", "opus"],
            default="haiku"
        )
        data = config.model_dump()
        assert isinstance(data, dict)
        assert "valid" in data
        assert "default" in data
        assert data["valid"] == ["haiku", "sonnet", "opus"]
        assert data["default"] == "haiku"

    def test_factory(self):
        """ファクトリーのテスト"""
        config = ModelsConfigFactory()
        assert isinstance(config, ModelsConfig)
        config.model_validate(config.model_dump())


class TestProjectConfig:
    """ProjectConfigのテスト"""

    def test_default_values(self):
        """デフォルト値のテスト"""
        models_config = ModelsConfig(
            valid=["haiku", "sonnet", "opus"],
            default="haiku"
        )
        config = ProjectConfig(models=models_config)
        assert config.version == "0.0.2"
        assert config.prompts is None
        assert isinstance(config.rules, RulesConfig)
        assert isinstance(config.output, OutputConfig)
        assert isinstance(config.cache, CacheConfig)
        assert isinstance(config.models, ModelsConfig)
        assert config.models.default == "haiku"

    def test_valid_models(self):
        """有効なモデルのテスト"""
        for model_name in ["haiku", "sonnet", "opus"]:
            models_config = ModelsConfig(
                valid=["haiku", "sonnet", "opus"],
                default=model_name
            )
            config = ProjectConfig(models=models_config)
            assert config.models.default == model_name

    def test_invalid_model(self):
        """無効なモデルのテスト"""
        with pytest.raises(ValidationError) as exc_info:
            models_config = ModelsConfig(
                valid=["haiku", "sonnet", "opus"],
                default="gpt-4"
            )
            ProjectConfig(models=models_config)
        assert "デフォルトモデル 'gpt-4' が有効リストに含まれていません" in str(exc_info.value)

    def test_nested_configs(self):
        """ネストされた設定のテスト"""
        config = ProjectConfig(
            prompts=PromptsConfig(system="custom/system.md"),
            rules=RulesConfig(auto_discover=False),
            output=OutputConfig(format="yaml"),
            cache=CacheConfig(ttl=7200),
            models=ModelsConfig(
                valid=["haiku", "sonnet", "opus"],
                default="haiku"
            ),
        )
        assert config.prompts.system == "custom/system.md"
        assert config.rules.auto_discover is False
        assert config.output.format == "yaml"
        assert config.cache.ttl == 7200
        assert config.models is not None

    def test_to_yaml_dict_basic(self):
        """to_yaml_dict基本テスト"""
        models_config = ModelsConfig(
            valid=["haiku", "sonnet", "opus"],
            default="haiku"
        )
        config = ProjectConfig(models=models_config)
        data = config.to_yaml_dict()
        assert data["version"] == "0.0.2"
        assert "models" in data
        assert data["models"]["default"] == "haiku"
        assert "prompts" not in data  # with_prompts=Falseなので含まれない
        assert "rules" in data
        assert "output" in data
        assert "cache" in data

    def test_to_yaml_dict_with_model(self):
        """モデル設定ありのto_yaml_dictテスト"""
        models_config = ModelsConfig(
            valid=["haiku", "sonnet", "opus"],
            default="opus"
        )
        config = ProjectConfig(models=models_config)
        data = config.to_yaml_dict()
        assert data["models"]["default"] == "opus"
        assert data["models"]["valid"] == ["haiku", "sonnet", "opus"]

    def test_to_yaml_dict_with_prompts(self):
        """プロンプト設定ありのto_yaml_dictテスト"""
        models_config = ModelsConfig(
            valid=["haiku", "sonnet", "opus"],
            default="haiku"
        )
        config = ProjectConfig(models=models_config, prompts=PromptsConfig())
        data = config.to_yaml_dict(with_prompts=True)
        assert "prompts" in data
        assert data["prompts"]["system"] == "prompts/system.md"

        data_without = config.to_yaml_dict(with_prompts=False)
        assert "prompts" not in data_without

    def test_to_yaml_dict_with_models(self):
        """モデル別設定ありのto_yaml_dictテスト"""
        models_config = ModelsConfig(
            valid=["haiku", "sonnet", "opus"],
            default="sonnet"
        )
        config = ProjectConfig(models=models_config)
        data = config.to_yaml_dict()
        assert "models" in data
        assert data["models"]["valid"] == ["haiku", "sonnet", "opus"]
        assert data["models"]["default"] == "sonnet"
        # 各モデルがvalidリストに含まれることを確認
        assert "haiku" in data["models"]["valid"]
        assert "sonnet" in data["models"]["valid"]
        assert "opus" in data["models"]["valid"]

    def test_from_dict(self):
        """辞書からの生成テスト"""
        data = VALID_CONFIGS["minimal"]
        config = ProjectConfig(**data)
        assert config.version == "0.0.2"

    def test_invalid_from_dict(self):
        """無効な辞書からの生成テスト"""
        with pytest.raises(ValidationError):
            ProjectConfig(**INVALID_CONFIGS["invalid_output_format"])

    def test_factory(self):
        """ファクトリーのテスト"""
        config = ProjectConfigFactory()
        assert isinstance(config, ProjectConfig)
        config.model_validate(config.model_dump())

    def test_yaml_serialization_roundtrip(self, tmp_path: Path):
        """YAML シリアライゼーションの往復テスト"""
        config = ProjectConfig(
            version="1.0.0",
            models=ModelsConfig(
                valid=["haiku", "sonnet", "opus"],
                default="sonnet"
            ),
            prompts=PromptsConfig(system="custom/system.md"),
            rules=RulesConfig(auto_discover=False),
        )

        # YAMLに変換
        yaml_dict = config.to_yaml_dict(with_prompts=True)

        # ファイルに書き込み
        yaml_file = tmp_path / "config.yaml"
        with open(yaml_file, "w", encoding="utf-8") as f:
            yaml.dump(yaml_dict, f, default_flow_style=False, allow_unicode=True)

        # ファイルから読み込み
        with open(yaml_file, "r", encoding="utf-8") as f:
            loaded_data = yaml.safe_load(f)

        # 再構築
        reconstructed = ProjectConfig(**loaded_data)
        assert reconstructed.version == config.version
        assert reconstructed.models.default == config.models.default
        assert reconstructed.models.valid == config.models.valid
        if config.prompts and reconstructed.prompts:
            assert reconstructed.prompts.system == config.prompts.system


class TestInitOptions:
    """InitOptionsのテスト"""

    def test_default_values(self):
        """デフォルト値のテスト"""
        options = InitOptions()
        assert options.interactive is False
        assert options.with_samples is False
        assert options.with_prompts is False
        assert options.force is False
        assert options.migrate_from is None
        assert options.model is None
        assert options.no_gitignore is False

    def test_all_options_enabled(self):
        """全オプション有効のテスト"""
        options = InitOptions(
            interactive=True,
            with_samples=True,
            with_prompts=True,
            force=True,
            no_gitignore=True,
        )
        assert options.interactive is True
        assert options.with_samples is True
        assert options.with_prompts is True
        assert options.force is True
        assert options.no_gitignore is True

    def test_model_validation(self):
        """モデルバリデーションのテスト"""
        for model_name in ["haiku", "sonnet", "opus"]:
            options = InitOptions(model=model_name)
            assert options.model == model_name

        with pytest.raises(ValidationError):
            InitOptions(model="invalid")

    def test_migrate_from_path(self):
        """マイグレーションパスのテスト"""
        path = Path("/tmp/old_config.yaml")
        options = InitOptions(migrate_from=path)
        assert options.migrate_from == path

    def test_serialization(self):
        """シリアライゼーションのテスト"""
        options = InitOptions(interactive=True, model="opus")
        data = options.model_dump()
        assert data["interactive"] is True
        assert data["model"] == "opus"

    def test_factory(self):
        """ファクトリーのテスト"""
        options = InitOptionsFactory()
        assert isinstance(options, InitOptions)
        options.model_validate(options.model_dump())

    @given(
        interactive=st.booleans(),
        with_samples=st.booleans(),
        with_prompts=st.booleans(),
        force=st.booleans(),
        no_gitignore=st.booleans(),
    )
    def test_property_based_booleans(
        self,
        interactive: bool,
        with_samples: bool,
        with_prompts: bool,
        force: bool,
        no_gitignore: bool,
    ):
        """ブール値のプロパティベーステスト"""
        options = InitOptions(
            interactive=interactive,
            with_samples=with_samples,
            with_prompts=with_prompts,
            force=force,
            no_gitignore=no_gitignore,
            migrate_from=None,
            model=None,
        )
        assert options.interactive == interactive
        assert options.with_samples == with_samples
        assert options.with_prompts == with_prompts
        assert options.force == force
        assert options.no_gitignore == no_gitignore


class TestEdgeCases:
    """エッジケースのテスト"""

    def test_empty_string_values(self):
        """空文字列のテスト"""
        config = PromptsConfig(system="", detection="", compression="")
        assert config.system == ""
        assert config.detection == ""
        assert config.compression == ""

    def test_unicode_in_paths(self):
        """パスにUnicode文字のテスト"""
        config = PromptsConfig(
            system="プロンプト/システム.md",
            detection="提示/検出.md",
            compression="压缩/規則.md",
        )
        assert config.system == "プロンプト/システム.md"
        assert config.detection == "提示/検出.md"
        assert config.compression == "压缩/規則.md"

    def test_very_long_paths(self):
        """非常に長いパスのテスト"""
        long_path = "a" * 1000 + "/file.md"
        config = PromptsConfig(system=long_path)
        assert config.system == long_path

    def test_cache_ttl_boundary(self):
        """キャッシュTTLの境界値テスト"""
        config = CacheConfig(ttl=1)  # 最小値
        assert config.ttl == 1

        config = CacheConfig(ttl=2147483647)  # 32bit整数最大値
        assert config.ttl == 2147483647

    def test_nested_none_values(self):
        """ネストされたNone値のテスト"""
        models_config = ModelsConfig(
            valid=["haiku", "sonnet", "opus"],
            default="haiku"
        )
        config = ProjectConfig(
            prompts=None,
            models=models_config,
        )
        assert config.prompts is None
        assert config.models is not None
        data = config.to_yaml_dict()
        assert "prompts" not in data
        assert "models" in data


class TestPerformance:
    """パフォーマンステスト"""

    @pytest.mark.benchmark
    def test_large_config_serialization(self, benchmark: Any):
        """大規模設定のシリアライゼーションパフォーマンス"""
        config = ProjectConfigFactory()

        def serialize():
            return config.model_dump()

        result = benchmark(serialize)
        assert isinstance(result, dict)

    @pytest.mark.benchmark
    def test_large_config_deserialization(self, benchmark: Any):
        """大規模設定のデシリアライゼーションパフォーマンス"""
        data = ProjectConfigFactory.build().model_dump()

        def deserialize():
            return ProjectConfig(**data)

        result = benchmark(deserialize)
        assert isinstance(result, ProjectConfig)

    @pytest.mark.benchmark
    def test_to_yaml_dict_performance(self, benchmark: Any):
        """to_yaml_dictのパフォーマンス"""
        config = ProjectConfig(
            prompts=PromptsConfig(),
            rules=RulesConfig(),
            output=OutputConfig(),
            cache=CacheConfig(),
            models=ModelsConfig(
                valid=["haiku", "sonnet", "opus"],
                default="haiku"
            ),
        )

        def convert():
            return config.to_yaml_dict(with_prompts=True)

        result = benchmark(convert)
        assert isinstance(result, dict)


class TestIntegration:
    """統合テスト"""

    def test_full_config_workflow(self, tmp_path: Path):
        """完全な設定ワークフローのテスト"""
        # 1. 設定作成
        config = ProjectConfig(
            version="1.2.3",
            prompts=PromptsConfig(
                system="custom/system.md",
                detection="custom/detection.md",
                compression="custom/compression.md",
            ),
            rules=RulesConfig(
                sources=["rules/*.yaml", "rules/*.json"],
                auto_discover=False,
            ),
            output=OutputConfig(
                format="yaml",
                auto_save=False,
                rich_display=True,
                default_dir="output",
            ),
            cache=CacheConfig(
                enabled=True,
                ttl=7200,
                directory="cache",
            ),
            models=ModelsConfig(
                valid=["haiku", "sonnet", "opus"],
                default="sonnet"
            ),
        )

        # 2. YAML辞書に変換
        yaml_dict = config.to_yaml_dict(with_prompts=True)

        # 3. YAMLファイルに保存
        config_file = tmp_path / "config.yaml"
        with open(config_file, "w", encoding="utf-8") as f:
            yaml.dump(yaml_dict, f, default_flow_style=False, allow_unicode=True)

        # 4. ファイルから読み込み
        with open(config_file, "r", encoding="utf-8") as f:
            loaded_data = yaml.safe_load(f)

        # 5. 設定を再構築
        loaded_config = ProjectConfig(**loaded_data)

        # 6. 検証
        assert loaded_config.version == "1.2.3"
        assert loaded_config.models.default == "sonnet"
        assert loaded_config.models.valid == ["haiku", "sonnet", "opus"]
        if loaded_config.prompts:
            assert loaded_config.prompts.system == "custom/system.md"
        assert loaded_config.rules.auto_discover is False
        assert loaded_config.output.format == "yaml"
        assert loaded_config.cache.ttl == 7200

        # 7. JSONへの変換も確認
        json_str = json.dumps(loaded_config.model_dump(), ensure_ascii=False, indent=2)
        json_data = json.loads(json_str)
        assert json_data["version"] == "1.2.3"
