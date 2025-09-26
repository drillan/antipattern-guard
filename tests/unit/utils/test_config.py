"""ConfigGenerator完全テスト - 理想実装

CRITICAL原則適用:
- C010: TDD必須 - Red-Green-Refactor
- C004: 理想実装ファースト - 最高品質テスト一括実装
- C009: 妥協実装絶対禁止 - 段階的改善禁止
- C011: データ正確性絶対遵守 - 一次データ推測禁止
- C002: エラー迂回絶対禁止 - 完全エラーハンドリング
"""

import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import yaml

from antipattern_guard.core.exceptions import ConfigurationError, FileWriteError
from antipattern_guard.core.models import (
    ExecutionConfig,
    ProjectConfig,
    PromptsConfig,
    ConfigGeneratorSettings,
    ModelsConfig,
)
from antipattern_guard.utils.config import ConfigGenerator


class TestConfigGeneratorInitialization:
    """ConfigGenerator初期化テスト"""

    def test_initialization_valid_directory(self):
        """有効ディレクトリでの初期化テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            base_dir = Path(temp_dir) / ".antipattern"
            base_dir.mkdir()

            settings = ConfigGeneratorSettings(base_dir=base_dir)
            generator = ConfigGenerator(settings)

            assert generator.base_dir == base_dir
            assert generator.config_path == base_dir / "config.yaml"

    def test_initialization_nonexistent_directory(self):
        """存在しないディレクトリでの初期化エラーテスト"""
        nonexistent_dir = Path("/nonexistent/path")

        settings = ConfigGeneratorSettings(base_dir=nonexistent_dir)
        with pytest.raises(ConfigurationError) as exc_info:
            ConfigGenerator(settings)

        assert "基底ディレクトリが存在しません" in str(exc_info.value)
        assert str(nonexistent_dir) in str(exc_info.value)

    def test_initialization_with_pathlib_path(self):
        """Pathlibパスオブジェクトでの初期化テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            base_dir = Path(temp_dir) / ".antipattern"
            base_dir.mkdir()

            settings = ConfigGeneratorSettings(base_dir=base_dir)
            generator = ConfigGenerator(settings)

            assert isinstance(generator.base_dir, Path)
            assert isinstance(generator.config_path, Path)


class TestConfigGeneratorConfigGeneration:
    """ConfigGenerator設定生成テスト"""

    @pytest.fixture
    def temp_generator(self):
        """テスト用ConfigGeneratorフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            base_dir = Path(temp_dir) / ".antipattern"
            base_dir.mkdir()
            settings = ConfigGeneratorSettings(base_dir=base_dir)
            yield ConfigGenerator(settings)

    def test_generate_config_default(self, temp_generator):
        """デフォルト設定生成テスト"""
        config = temp_generator.generate_config(
            model="",
            with_prompts=False,
            max_workers=4,
            valid_models=["haiku", "sonnet", "opus"]
        )

        assert isinstance(config, ProjectConfig)
        assert config.models.default is None  # デフォルトはNone（空文字列の場合）
        assert config.prompts is None
        assert config.models is not None
        assert config.models.valid == ["haiku", "sonnet", "opus"]
        assert config.models.default is None
        assert config.version == "0.0.2"  # ProjectConfigのデフォルト

    def test_generate_config_with_model(self, temp_generator):
        """モデル指定での設定生成テスト"""
        config = temp_generator.generate_config(
            model="sonnet",
            with_prompts=False,
            max_workers=4,
            valid_models=["haiku", "sonnet", "opus"]
        )

        assert config.models.default == "sonnet"
        assert config.prompts is None
        assert config.models is not None
        assert config.models.default == "sonnet"

    def test_generate_config_with_prompts(self, temp_generator):
        """プロンプト設定付き生成テスト"""
        config = temp_generator.generate_config(
            model="",
            with_prompts=True,
            max_workers=4,
            valid_models=["haiku", "sonnet", "opus"]
        )

        assert config.models.default is None
        assert isinstance(config.prompts, PromptsConfig)
        assert config.models is not None
        assert config.models.default is None

    def test_generate_config_with_model_and_prompts(self, temp_generator):
        """全オプション指定での設定生成テスト"""
        config = temp_generator.generate_config(
            model="opus",
            with_prompts=True,
            max_workers=4,
            valid_models=["haiku", "sonnet", "opus"]
        )

        assert config.models.default == "opus"
        assert isinstance(config.prompts, PromptsConfig)
        assert config.models is not None
        assert config.models.default == "opus"

    @patch("antipattern_guard.utils.config.PromptsConfig")
    def test_generate_config_prompts_import_handling(
        self, mock_prompts_config, temp_generator
    ):
        """PromptsConfig動的インポートテスト"""
        from antipattern_guard.core.models import PromptsConfig
        
        # 実際のPromptsConfigインスタンスを作成
        real_prompts = PromptsConfig()
        mock_prompts_config.return_value = real_prompts

        config = temp_generator.generate_config(
            model="",
            with_prompts=True,
            max_workers=4,
            valid_models=["haiku", "sonnet", "opus"]
        )

        mock_prompts_config.assert_called_once()
        assert config.prompts == real_prompts


class TestConfigGeneratorConfigSaving:
    """ConfigGenerator設定保存テスト"""

    @pytest.fixture
    def temp_generator(self):
        """テスト用ConfigGeneratorフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            base_dir = Path(temp_dir) / ".antipattern"
            base_dir.mkdir()
            settings = ConfigGeneratorSettings(base_dir=base_dir)
            yield ConfigGenerator(settings)

    @pytest.fixture
    def sample_config(self):
        """テスト用設定オブジェクト"""
        models = ModelsConfig(valid=["haiku", "sonnet", "opus"], default="sonnet")
        return ProjectConfig(prompts=None, models=models)

    def test_save_config_new_file(self, temp_generator, sample_config):
        """新規ファイル保存テスト"""
        temp_generator.save_config(sample_config)

        assert temp_generator.config_path.exists()
        content = temp_generator.config_path.read_text(encoding="utf-8")
        assert "default: sonnet" in content
        assert 'version: "0.0.2"' in content

    def test_save_config_existing_file_without_force(
        self, temp_generator, sample_config
    ):
        """既存ファイルの強制上書きなしエラーテスト"""
        # 既存ファイル作成
        temp_generator.config_path.write_text("existing content", encoding="utf-8")

        with pytest.raises(FileWriteError) as exc_info:
            temp_generator.save_config(sample_config, force=False)

        assert "config.yaml already exists" in str(exc_info.value)
        assert "Use --force to overwrite" in str(exc_info.value)

    def test_save_config_existing_file_with_force(self, temp_generator, sample_config):
        """既存ファイルの強制上書きテスト"""
        # 既存ファイル作成
        temp_generator.config_path.write_text("existing content", encoding="utf-8")

        temp_generator.save_config(sample_config, force=True)

        assert temp_generator.config_path.exists()
        content = temp_generator.config_path.read_text(encoding="utf-8")
        assert "default: sonnet" in content
        assert "existing content" not in content

    def test_save_config_with_prompts(self, temp_generator):
        """プロンプト設定付き保存テスト"""
        prompts_config = PromptsConfig()
        models = ModelsConfig(valid=["haiku", "sonnet", "opus"], default="haiku")
        config = ProjectConfig(prompts=prompts_config, models=models)

        temp_generator.save_config(config)

        content = temp_generator.config_path.read_text(encoding="utf-8")
        assert "models:" in content
        assert "default: haiku" in content
        assert "prompts:" in content
        assert "system: " in content
        assert "detection: " in content

    def test_save_config_none_model(self, temp_generator):
        """Noneモデル設定での保存テスト"""
        models = ModelsConfig(valid=["haiku", "sonnet", "opus"], default=None)
        config = ProjectConfig(prompts=None, models=models)

        temp_generator.save_config(config)

        content = temp_generator.config_path.read_text(encoding="utf-8")
        assert "default: null" in content  # デフォルトモデルがnull
        assert "# CLIデフォルトを使用" in content  # コメントで説明  # コメントアウトされた例

    @patch("pathlib.Path.write_text")
    def test_save_config_write_error(
        self, mock_write_text, temp_generator, sample_config
    ):
        """ファイル書き込みエラーテスト"""
        mock_write_text.side_effect = OSError("Permission denied")

        with pytest.raises(FileWriteError) as exc_info:
            temp_generator.save_config(sample_config)

        assert "設定ファイル保存失敗" in str(exc_info.value)
        assert "Permission denied" in str(exc_info.value)


class TestConfigGeneratorYAMLGeneration:
    """ConfigGenerator YAML生成テスト"""

    @pytest.fixture
    def temp_generator(self):
        """テスト用ConfigGeneratorフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            base_dir = Path(temp_dir) / ".antipattern"
            base_dir.mkdir()
            settings = ConfigGeneratorSettings(base_dir=base_dir)
            yield ConfigGenerator(settings)

    def test_generate_yaml_with_model(self, temp_generator):
        """モデル指定YAML生成テスト"""
        models = ModelsConfig(valid=["haiku", "sonnet", "opus"], default="opus")
        config = ProjectConfig(prompts=None, models=models)

        yaml_content = temp_generator._generate_yaml_with_comments(config)

        assert 'version: "0.0.2"' in yaml_content
        assert "models:" in yaml_content
        assert "default: opus" in yaml_content

    def test_generate_yaml_without_model(self, temp_generator):
        """モデル未指定YAML生成テスト"""
        models = ModelsConfig(valid=["haiku", "sonnet", "opus"], default=None)
        config = ProjectConfig(prompts=None, models=models)

        yaml_content = temp_generator._generate_yaml_with_comments(config)

        # デフォルトがnullの場合、CLIデフォルトを使用することを示すコメントがあるはず
        assert "default: null" in yaml_content or "default: None" in yaml_content
        assert "# CLIデフォルトを使用" in yaml_content

    def test_generate_yaml_with_prompts(self, temp_generator):
        """プロンプト設定YAML生成テスト"""
        prompts_config = PromptsConfig()
        models = ModelsConfig(valid=["haiku", "sonnet", "opus"], default="sonnet")
        config = ProjectConfig(prompts=prompts_config, models=models)

        yaml_content = temp_generator._generate_yaml_with_comments(config)

        assert "# プロンプト設定（--with-prompts時に追加）" in yaml_content
        assert "prompts:" in yaml_content
        assert "system: " in yaml_content
        assert "detection: " in yaml_content
        assert "compression: " in yaml_content

    def test_generate_yaml_rules_section(self, temp_generator):
        """ルール設定セクションYAML生成テスト"""
        models = ModelsConfig(valid=["haiku", "sonnet", "opus"], default="sonnet")
        config = ProjectConfig(prompts=None, models=models)

        yaml_content = temp_generator._generate_yaml_with_comments(config)

        assert "# ルール設定" in yaml_content
        assert "rules:" in yaml_content
        assert "sources:" in yaml_content
        assert "auto_discover:" in yaml_content

    def test_generate_yaml_output_section(self, temp_generator):
        """出力設定セクションYAML生成テスト"""
        models = ModelsConfig(valid=["haiku", "sonnet", "opus"], default="sonnet")
        config = ProjectConfig(prompts=None, models=models)

        yaml_content = temp_generator._generate_yaml_with_comments(config)

        assert "# 出力設定" in yaml_content
        assert "output:" in yaml_content
        assert "format:" in yaml_content
        assert "auto_save:" in yaml_content
        assert "rich_display:" in yaml_content
        assert "default_dir:" in yaml_content

    def test_generate_yaml_cache_section(self, temp_generator):
        """キャッシュ設定セクションYAML生成テスト"""
        models = ModelsConfig(valid=["haiku", "sonnet", "opus"], default="sonnet")
        config = ProjectConfig(prompts=None, models=models)

        yaml_content = temp_generator._generate_yaml_with_comments(config)

        assert "# キャッシュ設定" in yaml_content
        assert "cache:" in yaml_content
        assert "enabled:" in yaml_content
        assert "ttl:" in yaml_content
        assert "directory:" in yaml_content

    def test_generate_yaml_models_section_when_present(self, temp_generator):
        """モデル別設定セクション（存在時）YAML生成テスト"""
        models_config = ModelsConfig(
            valid=["haiku", "sonnet", "opus"],
            default="sonnet"
        )
        config = ProjectConfig(prompts=None, models=models_config)

        yaml_content = temp_generator._generate_yaml_with_comments(config)

        assert "models:" in yaml_content
        assert "valid:" in yaml_content
        assert "default:" in yaml_content
        assert "haiku" in yaml_content
        assert "sonnet" in yaml_content
        assert "opus" in yaml_content


class TestConfigGeneratorConfigLoading:
    """ConfigGenerator設定読み込みテスト"""

    @pytest.fixture
    def temp_generator(self):
        """テスト用ConfigGeneratorフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            base_dir = Path(temp_dir) / ".antipattern"
            base_dir.mkdir()
            settings = ConfigGeneratorSettings(base_dir=base_dir)
            yield ConfigGenerator(settings)

    def test_load_config_nonexistent_file(self, temp_generator):
        """存在しないファイルの読み込みテスト"""
        with pytest.raises(ConfigurationError) as exc_info:
            temp_generator.load_config()

        assert "設定ファイルが存在しません" in str(exc_info.value)

    def test_load_config_valid_file(self, temp_generator):
        """有効ファイルの読み込みテスト"""
        # 有効なYAMLファイルを作成（新スキーマ準拠）
        yaml_content = """
version: "0.0.2"
model: sonnet
execution:
  max_workers: 4
  timeout: 60
models:
  valid: ["haiku", "sonnet", "opus"]
  default: "sonnet"
rules:
  sources: ["rules/*.md"]
  auto_discover: true
output:
  format: "json"
  auto_save: true
  rich_display: true
  default_dir: ".antipattern"
cache:
  enabled: true
  ttl: 3600
  directory: ".antipattern/cache"
"""
        temp_generator.config_path.write_text(yaml_content, encoding="utf-8")

        config = temp_generator.load_config()

        assert isinstance(config, ProjectConfig)
        assert config.version == "0.0.2"
        assert config.models.default == "sonnet"
        assert config.prompts is None
        assert config.models is not None
        assert config.models.valid == ["haiku", "sonnet", "opus"]
        assert config.models.default == "sonnet"

    def test_load_config_empty_file(self, temp_generator):
        """空ファイルの読み込みテスト"""
        temp_generator.config_path.write_text("", encoding="utf-8")

        with pytest.raises(ConfigurationError) as exc_info:
            temp_generator.load_config()

        assert "空の設定ファイルです" in str(exc_info.value)

    def test_load_config_minimal_data(self, temp_generator):
        """最小限データファイルの読み込みテスト（必須フィールド不足でエラー）"""
        yaml_content = 'version: "0.0.2"'
        temp_generator.config_path.write_text(yaml_content, encoding="utf-8")

        with pytest.raises(ConfigurationError) as exc_info:
            temp_generator.load_config()

        assert "execution設定が必須です" in str(exc_info.value)

    def test_load_config_invalid_yaml(self, temp_generator):
        """不正YAMLファイルの読み込みエラーテスト"""
        invalid_yaml = "version: invalid: yaml: structure:"
        temp_generator.config_path.write_text(invalid_yaml, encoding="utf-8")

        with pytest.raises(ConfigurationError) as exc_info:
            temp_generator.load_config()

        assert "設定ファイル解析失敗" in str(exc_info.value)

    def test_load_config_read_error(self, temp_generator):
        """ファイル読み込みエラーテスト"""
        # ファイルを作成して読み取り権限を削除
        temp_generator.config_path.write_text("test content")
        temp_generator.config_path.chmod(0o000)  # 読み取り権限を削除

        try:
            with pytest.raises(ConfigurationError) as exc_info:
                temp_generator.load_config()

            assert "設定ファイル解析失敗" in str(exc_info.value)
        finally:
            # テスト後に権限を復元（クリーンアップのため）
            try:
                temp_generator.config_path.chmod(0o644)
            except (OSError, FileNotFoundError):
                pass  # ファイルが既に削除されている場合は無視

    @patch("antipattern_guard.utils.config.yaml.safe_load")
    def test_load_config_yaml_parse_error(self, mock_yaml_load, temp_generator):
        """YAML解析エラーテスト"""
        temp_generator.config_path.write_text("some content", encoding="utf-8")
        mock_yaml_load.side_effect = yaml.YAMLError("Invalid YAML")

        with pytest.raises(ConfigurationError) as exc_info:
            temp_generator.load_config()

        assert "設定ファイル解析失敗" in str(exc_info.value)
        assert "Invalid YAML" in str(exc_info.value)

    def test_load_config_with_prompts_data(self, temp_generator):
        """プロンプトデータ付き読み込みテスト（必須フィールド不足でエラー）"""
        yaml_content = """
version: "0.0.2"
prompts:
  system: "custom_system.md"
  detection: "custom_detection.md"
  compression: "custom_compression.md"
"""
        temp_generator.config_path.write_text(yaml_content, encoding="utf-8")

        with pytest.raises(ConfigurationError) as exc_info:
            temp_generator.load_config()

        assert "execution設定が必須です" in str(exc_info.value)


class TestConfigGeneratorIntegration:
    """ConfigGenerator統合テスト"""

    @pytest.fixture
    def temp_generator(self):
        """テスト用ConfigGeneratorフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            base_dir = Path(temp_dir) / ".antipattern"
            base_dir.mkdir()
            settings = ConfigGeneratorSettings(base_dir=base_dir)
            yield ConfigGenerator(settings)

    def test_save_and_load_roundtrip(self, temp_generator):
        """保存・読み込みラウンドトリップテスト"""
        # 設定生成
        original_config = temp_generator.generate_config(
            model="opus",
            with_prompts=False,
            max_workers=4,
            valid_models=["haiku", "sonnet", "opus"]
        )

        # 保存
        temp_generator.save_config(original_config)

        # 読み込み
        loaded_config = temp_generator.load_config()

        # 検証
        assert loaded_config is not None
        assert loaded_config.version == original_config.version
        assert loaded_config.models.default == original_config.models.default
        assert loaded_config.prompts == original_config.prompts
        assert loaded_config.models.valid == original_config.models.valid

    def test_save_and_load_with_prompts_roundtrip(self, temp_generator):
        """プロンプト付き保存・読み込みラウンドトリップテスト"""
        # プロンプト付き設定生成
        original_config = temp_generator.generate_config(
            model="sonnet",
            with_prompts=True,
            max_workers=4,
            valid_models=["haiku", "sonnet", "opus"]
        )

        # 保存
        temp_generator.save_config(original_config)

        # 読み込み
        loaded_config = temp_generator.load_config()

        # 検証
        assert loaded_config is not None
        assert loaded_config.version == original_config.version
        assert loaded_config.models.default == original_config.models.default
        assert loaded_config.prompts is not None  # PromptsConfigが存在

    def test_multiple_save_operations(self, temp_generator):
        """複数回保存操作テスト"""
        # 初回保存
        config1 = temp_generator.generate_config(
            model="haiku",
            with_prompts=False,
            max_workers=4,
            valid_models=["haiku", "sonnet", "opus"]
        )
        temp_generator.save_config(config1)

        # 2回目保存（強制上書き）
        config2 = temp_generator.generate_config(
            model="opus",
            with_prompts=False,
            max_workers=4,
            valid_models=["haiku", "sonnet", "opus"]
        )
        temp_generator.save_config(config2, force=True)

        # 読み込みと検証
        loaded_config = temp_generator.load_config()
        assert loaded_config.models.default == "opus"  # 最新の設定が読み込まれる

    def test_yaml_format_validation(self, temp_generator):
        """生成されるYAML形式検証テスト"""
        config = temp_generator.generate_config(
            model="sonnet",
            with_prompts=False,
            max_workers=4,
            valid_models=["haiku", "sonnet", "opus"]
        )
        temp_generator.save_config(config)

        # ファイル内容を直接読み取ってYAML形式を検証
        yaml_content = temp_generator.config_path.read_text(encoding="utf-8")

        # YAML構文の有効性確認
        try:
            parsed_data = yaml.safe_load(yaml_content)
            assert isinstance(parsed_data, dict)
            assert "version" in parsed_data
            assert "models" in parsed_data
        except yaml.YAMLError:
            pytest.fail("Generated YAML is not valid")


class TestConfigGeneratorErrorHandling:
    """ConfigGeneratorエラーハンドリングテスト"""

    def test_error_propagation_from_initialization(self):
        """初期化エラーの適切な伝播テスト"""
        from antipattern_guard.utils.config import ConfigGeneratorSettings
        
        with pytest.raises(ConfigurationError):
            settings = ConfigGeneratorSettings(base_dir=Path("/nonexistent"))
            ConfigGenerator(settings)

    def test_error_propagation_from_save(self):
        """保存エラーの適切な伝播テスト"""
        from antipattern_guard.utils.config import ConfigGeneratorSettings
        
        with tempfile.TemporaryDirectory() as temp_dir:
            base_dir = Path(temp_dir) / ".antipattern"
            base_dir.mkdir()
            settings = ConfigGeneratorSettings(base_dir=base_dir)
            generator = ConfigGenerator(settings)

            # 既存ファイル作成
            generator.config_path.write_text("existing", encoding="utf-8")

            models = ModelsConfig(valid=["haiku", "sonnet", "opus"], default="sonnet")
            config = ProjectConfig(prompts=None, models=models)

            with pytest.raises(FileWriteError):
                generator.save_config(config, force=False)

    def test_error_propagation_from_load(self):
        """読み込みエラーの適切な伝播テスト"""
        from antipattern_guard.utils.config import ConfigGeneratorSettings
        
        with tempfile.TemporaryDirectory() as temp_dir:
            base_dir = Path(temp_dir) / ".antipattern"
            base_dir.mkdir()
            settings = ConfigGeneratorSettings(base_dir=base_dir)
            generator = ConfigGenerator(settings)

            # 不正なYAMLファイル作成
            generator.config_path.write_text(
                "invalid: yaml: structure:", encoding="utf-8"
            )

            with pytest.raises(ConfigurationError):
                generator.load_config()
