"""PromptManager完全テスト - 理想実装

CRITICAL原則適用:
- C010: TDD必須 - Red-Green-Refactor
- C004: 理想実装ファースト - 最高品質テスト一括実装
- C009: 妥協実装絶対禁止 - 段階的改善禁止
- C011: データ正確性絶対遵守 - 一次データ推測禁止
- C002: エラー迂回絶対禁止 - 完全エラーハンドリング
"""

import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from antipattern_guard.core.models import PromptManagerSettings
from antipattern_guard.utils.prompt_manager import PromptManager


class TestPromptManagerInitialization:
    """PromptManager初期化テスト"""

    def test_initialization_default_path(self):
        """デフォルトパスでの初期化テスト"""
        settings = PromptManagerSettings(prompts_dir=Path(".antipattern/prompts"))
        manager = PromptManager(settings)

        assert manager.prompts_dir == Path(".antipattern/prompts")
        assert manager.settings.system_prompt == "system.md"

    def test_initialization_custom_path(self):
        """カスタムパスでの初期化テスト"""
        custom_path = Path("/custom/prompts")
        settings = PromptManagerSettings(
            prompts_dir=custom_path, system_prompt="custom_system.md"
        )
        manager = PromptManager(settings)

        assert manager.prompts_dir == custom_path
        assert manager.settings.system_prompt == "custom_system.md"

    def test_initialization_pathlib_compatibility(self):
        """Pathlibオブジェクトの互換性テスト"""
        settings = PromptManagerSettings(prompts_dir=Path(".antipattern/prompts"))
        manager = PromptManager(settings)

        assert isinstance(manager.prompts_dir, Path)
        assert isinstance(manager.settings.prompts_dir, Path)

    def test_default_prompts_content(self):
        """デフォルトプロンプト内容テスト"""
        settings = PromptManagerSettings(prompts_dir=Path(".antipattern/prompts"))
        manager = PromptManager(settings)

        # 必須プロンプトタイプの存在確認
        assert hasattr(manager, "DEFAULT_PROMPTS")
        assert "system" in manager.DEFAULT_PROMPTS
        assert "detection" in manager.DEFAULT_PROMPTS
        assert "compression" in manager.DEFAULT_PROMPTS

        # 各プロンプトの内容が空でないことを確認
        for prompt_type, content in manager.DEFAULT_PROMPTS.items():
            assert isinstance(content, str)
            assert len(content) > 0

    def test_default_prompts_system_content(self):
        """システムプロンプト内容確認テスト"""
        settings = PromptManagerSettings(prompts_dir=Path(".antipattern/prompts"))
        manager = PromptManager(settings)
        system_prompt = manager.DEFAULT_PROMPTS["system"]

        assert "経験豊富なソフトウェアエンジニア" in system_prompt
        assert "セキュリティ" in system_prompt
        assert "パフォーマンス" in system_prompt
        assert "保守性" in system_prompt
        assert "アンチパターン" in system_prompt

    def test_default_prompts_detection_content(self):
        """検出プロンプト内容確認テスト"""
        settings = PromptManagerSettings(prompts_dir=Path(".antipattern/prompts"))
        manager = PromptManager(settings)
        detection_prompt = manager.DEFAULT_PROMPTS["detection"]

        # 必須変数の存在確認
        assert "{file_name}" in detection_prompt
        assert "{language}" in detection_prompt
        assert "{rules}" in detection_prompt
        assert "{content}" in detection_prompt

        # 重要な指示の存在確認
        assert "アンチパターンを検出" in detection_prompt
        assert "ルールに違反" in detection_prompt

    def test_default_prompts_compression_content(self):
        """圧縮プロンプト内容確認テスト"""
        settings = PromptManagerSettings(prompts_dir=Path(".antipattern/prompts"))
        manager = PromptManager(settings)
        compression_prompt = manager.DEFAULT_PROMPTS["compression"]

        assert "{rules}" in compression_prompt
        assert "圧縮" in compression_prompt
        assert "トークン数を削減" in compression_prompt
        assert "重複する説明を統合" in compression_prompt
        assert "本質的な検出条件は必ず保持" in compression_prompt


class TestPromptManagerLoadPrompt:
    """PromptManagerプロンプト読み込みテスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用PromptManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            prompts_dir = Path(temp_dir) / "prompts"
            prompts_dir.mkdir()
            settings = PromptManagerSettings(prompts_dir=prompts_dir)
            yield PromptManager(settings)

    def test_load_prompt_from_default(self, temp_manager):
        """デフォルトプロンプト読み込みテスト"""
        prompt = temp_manager.load_prompt("system")

        assert prompt == temp_manager.DEFAULT_PROMPTS["system"]
        assert "system" in temp_manager._cache

    def test_load_prompt_from_file(self, temp_manager):
        """ファイルからのプロンプト読み込みテスト"""
        # カスタムプロンプトファイル作成
        custom_content = "Custom system prompt content"
        system_file = temp_manager.prompts_dir / "system.md"
        system_file.write_text(custom_content, encoding="utf-8")

        prompt = temp_manager.load_prompt("system")

        assert prompt == custom_content
        assert "system" in temp_manager._cache
        assert temp_manager._cache["system"] == custom_content

    def test_load_prompt_with_variables(self, temp_manager):
        """変数展開付きプロンプト読み込みテスト"""
        variables = {
            "file_name": "test.py",
            "language": "python",
            "rules": "Test rules",
            "content": "print('hello')",
        }

        prompt = temp_manager.load_prompt("detection", variables)

        assert "test.py" in prompt
        assert "python" in prompt
        assert "Test rules" in prompt
        assert "print('hello')" in prompt

        # 変数プレースホルダーが置換されていることを確認
        assert "{file_name}" not in prompt
        assert "{language}" not in prompt
        assert "{rules}" not in prompt
        assert "{content}" not in prompt

    def test_load_prompt_partial_variables(self, temp_manager):
        """部分変数展開テスト"""
        variables = {
            "file_name": "test.py",
            "language": "python",
            # rulesとcontentは未指定
        }

        prompt = temp_manager.load_prompt("detection", variables)

        # 指定された変数は置換される
        assert "test.py" in prompt
        assert "python" in prompt

        # 未指定の変数はプレースホルダーのまま
        assert "{rules}" in prompt
        assert "{content}" in prompt

    def test_load_prompt_no_variables(self, temp_manager):
        """変数なしプロンプト読み込みテスト"""
        prompt = temp_manager.load_prompt("system", None)

        assert prompt == temp_manager.DEFAULT_PROMPTS["system"]

    def test_load_prompt_empty_variables(self, temp_manager):
        """空変数プロンプト読み込みテスト"""
        prompt = temp_manager.load_prompt("system", {})

        assert prompt == temp_manager.DEFAULT_PROMPTS["system"]

    def test_load_prompt_invalid_type(self, temp_manager):
        """不正プロンプトタイプテスト"""
        prompt = temp_manager.load_prompt("invalid_type")

        # デフォルトで空文字列を返す
        assert prompt == ""
        assert "invalid_type" in temp_manager._cache

    def test_load_prompt_caching_behavior(self, temp_manager):
        """プロンプトキャッシュ動作テスト"""
        # 初回読み込み
        prompt1 = temp_manager.load_prompt("system")

        # キャッシュ確認
        assert "system" in temp_manager._cache

        # 2回目読み込み（キャッシュから）
        prompt2 = temp_manager.load_prompt("system")

        assert prompt1 == prompt2
        assert id(prompt1) == id(prompt2)  # 同じオブジェクト

    def test_load_prompt_file_read_error(self, temp_manager):
        """ファイル読み込みエラーテスト"""
        # 破損したファイルをシミュレート
        system_file = temp_manager.prompts_dir / "system.md"
        system_file.touch()

        with patch("pathlib.Path.read_text", side_effect=IOError("Permission denied")):
            prompt = temp_manager.load_prompt("system")

            # エラー時はデフォルトプロンプトを使用
            assert prompt == temp_manager.DEFAULT_PROMPTS["system"]

    def test_load_prompt_custom_file_content(self, temp_manager):
        """カスタムファイル内容テスト"""
        custom_detection = """カスタム検出プロンプト

ファイル: {file_name}
特別なルール: {rules}

独自の分析を実行してください。"""

        detection_file = temp_manager.prompts_dir / "detection.md"
        detection_file.write_text(custom_detection, encoding="utf-8")

        variables = {"file_name": "custom.py", "rules": "Custom rules"}
        prompt = temp_manager.load_prompt("detection", variables)

        assert "カスタム検出プロンプト" in prompt
        assert "custom.py" in prompt
        assert "Custom rules" in prompt
        assert "独自の分析" in prompt


class TestPromptManagerDefaultPrompts:
    """PromptManagerデフォルトプロンプト処理テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用PromptManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            prompts_dir = Path(temp_dir) / "prompts"
            settings = PromptManagerSettings(prompts_dir=prompts_dir)
            yield PromptManager(settings)  # ディレクトリは作成しない

    def test_get_default_prompt_valid_types(self, temp_manager):
        """有効タイプのデフォルトプロンプト取得テスト"""
        for prompt_type in ["system", "detection", "compression"]:
            default_prompt = temp_manager._get_default_prompt(prompt_type)

            assert isinstance(default_prompt, str)
            assert len(default_prompt) > 0
            assert default_prompt == temp_manager.DEFAULT_PROMPTS[prompt_type]

    def test_get_default_prompt_invalid_type(self, temp_manager):
        """不正タイプのデフォルトプロンプト取得テスト"""
        default_prompt = temp_manager._get_default_prompt("nonexistent")

        assert default_prompt == ""

    def test_get_default_prompt_empty_string_type(self, temp_manager):
        """空文字列タイプのデフォルトプロンプト取得テスト"""
        default_prompt = temp_manager._get_default_prompt("")

        assert default_prompt == ""

    def test_get_default_prompt_none_type(self, temp_manager):
        """Noneタイプのデフォルトプロンプト取得テスト"""
        # Noneを渡すと空文字列が返される（dictのget動作）
        result = temp_manager._get_default_prompt(None)
        assert result == ""


class TestPromptManagerCreateDefaultPrompts:
    """PromptManagerデフォルトプロンプト作成テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用PromptManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            prompts_dir = Path(temp_dir) / "prompts"
            settings = PromptManagerSettings(prompts_dir=prompts_dir)
            yield PromptManager(settings)

    def test_create_default_prompts_new_directory(self, temp_manager):
        """新規ディレクトリへのデフォルトプロンプト作成テスト"""
        # ディレクトリが存在しないことを確認
        assert not temp_manager.prompts_dir.exists()

        temp_manager.create_default_prompts()

        # ディレクトリが作成されることを確認
        assert temp_manager.prompts_dir.exists()
        assert temp_manager.prompts_dir.is_dir()

        # 必須ファイルが作成されることを確認
        expected_files = ["system.md", "detection.md", "compression.md"]
        for filename in expected_files:
            file_path = temp_manager.prompts_dir / filename
            assert file_path.exists()
            assert file_path.is_file()

    def test_create_default_prompts_file_content(self, temp_manager):
        """作成されるファイル内容テスト"""
        temp_manager.create_default_prompts()

        prompt_files = {
            "system.md": "system",
            "detection.md": "detection",
            "compression.md": "compression",
        }

        for filename, prompt_type in prompt_files.items():
            file_path = temp_manager.prompts_dir / filename
            content = file_path.read_text(encoding="utf-8")
            expected_content = temp_manager.DEFAULT_PROMPTS[prompt_type]

            assert content == expected_content

    def test_create_default_prompts_existing_files_not_overwritten(self, temp_manager):
        """既存ファイル上書き防止テスト"""
        temp_manager.prompts_dir.mkdir(parents=True)

        # 既存ファイル作成
        existing_content = "Existing custom system prompt"
        system_file = temp_manager.prompts_dir / "system.md"
        system_file.write_text(existing_content, encoding="utf-8")

        temp_manager.create_default_prompts()

        # 既存ファイルが保持されることを確認
        assert system_file.read_text(encoding="utf-8") == existing_content

        # 他のファイルは作成されることを確認
        detection_file = temp_manager.prompts_dir / "detection.md"
        assert detection_file.exists()
        assert (
            detection_file.read_text(encoding="utf-8")
            == temp_manager.DEFAULT_PROMPTS["detection"]
        )

    @patch("pathlib.Path.write_text")
    def test_create_default_prompts_write_error(self, mock_write_text, temp_manager):
        """ファイル書き込みエラーテスト"""
        mock_write_text.side_effect = OSError("Permission denied")

        # エラーが発生しても例外を発生させずに続行
        temp_manager.create_default_prompts()

        # ディレクトリは作成される
        assert temp_manager.prompts_dir.exists()

    def test_create_default_prompts_encoding_handling(self, temp_manager):
        """エンコーディング処理テスト"""
        temp_manager.create_default_prompts()

        # 日本語文字が含まれるファイルのエンコーディング確認
        system_file = temp_manager.prompts_dir / "system.md"
        content = system_file.read_text(encoding="utf-8")

        # 日本語文字が正しく読み込まれることを確認
        assert "経験" in content
        assert "ソフトウェア" in content
        assert "エンジニア" in content


class TestPromptManagerListPrompts:
    """PromptManagerプロンプト一覧テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用PromptManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            prompts_dir = Path(temp_dir) / "prompts"
            settings = PromptManagerSettings(prompts_dir=prompts_dir)
            yield PromptManager(settings)

    def test_list_prompts_no_directory(self, temp_manager):
        """ディレクトリなしプロンプト一覧テスト"""
        prompts = temp_manager.list_prompts()

        # デフォルトプロンプトのみがリストされる
        assert "system (default)" in prompts
        assert "detection (default)" in prompts
        assert "compression (default)" in prompts
        assert len(prompts) == 3

    def test_list_prompts_with_files(self, temp_manager):
        """ファイルありプロンプト一覧テスト"""
        temp_manager.create_default_prompts()

        prompts = temp_manager.list_prompts()

        # ファイルベースのプロンプトがリストされる
        assert "system" in prompts
        assert "detection" in prompts
        assert "compression" in prompts

        # デフォルト表示がないことを確認
        assert "system (default)" not in prompts
        assert "detection (default)" not in prompts
        assert "compression (default)" not in prompts

        assert len(prompts) == 3

    def test_list_prompts_mixed_files_and_defaults(self, temp_manager):
        """ファイルとデフォルト混在プロンプト一覧テスト"""
        temp_manager.prompts_dir.mkdir()

        # systemファイルのみ作成
        system_file = temp_manager.prompts_dir / "system.md"
        system_file.write_text("Custom system", encoding="utf-8")

        prompts = temp_manager.list_prompts()

        # ファイルありとデフォルトが混在
        assert "system" in prompts  # ファイルから
        assert "detection (default)" in prompts  # デフォルト
        assert "compression (default)" in prompts  # デフォルト

        assert len(prompts) == 3

    def test_list_prompts_custom_files(self, temp_manager):
        """カスタムファイルプロンプト一覧テスト"""
        temp_manager.prompts_dir.mkdir()

        # カスタムプロンプトファイル作成
        custom_files = ["custom1.md", "custom2.md", "special.md"]
        for filename in custom_files:
            file_path = temp_manager.prompts_dir / filename
            file_path.write_text(f"Custom content for {filename}", encoding="utf-8")

        prompts = temp_manager.list_prompts()

        # カスタムファイルがリストに含まれる
        assert "custom1" in prompts
        assert "custom2" in prompts
        assert "special" in prompts

        # デフォルトも含まれる
        assert "system (default)" in prompts
        assert "detection (default)" in prompts
        assert "compression (default)" in prompts

        assert len(prompts) == 6

    def test_list_prompts_non_md_files_ignored(self, temp_manager):
        """.md以外のファイル無視テスト"""
        temp_manager.prompts_dir.mkdir()

        # 各種ファイル作成
        files_to_create = [
            "system.md",  # 正常
            "test.txt",  # 無視される
            "config.json",  # 無視される
            "readme",  # 無視される
            "custom.md",  # 正常
        ]

        for filename in files_to_create:
            file_path = temp_manager.prompts_dir / filename
            file_path.write_text(f"Content for {filename}", encoding="utf-8")

        prompts = temp_manager.list_prompts()

        # .mdファイルのみがリストされる
        assert "system" in prompts
        assert "custom" in prompts
        assert "test" not in prompts
        assert "config" not in prompts
        assert "readme" not in prompts


class TestPromptManagerCacheManagement:
    """PromptManagerキャッシュ管理テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用PromptManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            prompts_dir = Path(temp_dir) / "prompts"
            settings = PromptManagerSettings(prompts_dir=prompts_dir)
            yield PromptManager(settings)

    def test_clear_cache_empty(self, temp_manager):
        """空キャッシュクリアテスト"""
        # 初期状態ではキャッシュは空
        assert temp_manager._cache == {}

        temp_manager.clear_cache()

        assert temp_manager._cache == {}

    def test_clear_cache_with_content(self, temp_manager):
        """内容ありキャッシュクリアテスト"""
        # キャッシュにデータを設定
        temp_manager._cache["system"] = "cached system prompt"
        temp_manager._cache["detection"] = "cached detection prompt"

        assert len(temp_manager._cache) == 2

        temp_manager.clear_cache()

        assert temp_manager._cache == {}

    def test_cache_reload_after_clear(self, temp_manager):
        """キャッシュクリア後の再読み込みテスト"""
        # 初回読み込み
        prompt1 = temp_manager.load_prompt("system")
        assert "system" in temp_manager._cache

        # キャッシュクリア
        temp_manager.clear_cache()
        assert "system" not in temp_manager._cache

        # 再読み込み
        prompt2 = temp_manager.load_prompt("system")
        assert "system" in temp_manager._cache

        # 内容は同じ
        assert prompt1 == prompt2

    def test_cache_independence_between_prompt_types(self, temp_manager):
        """プロンプトタイプ間のキャッシュ独立性テスト"""
        # 異なるプロンプトタイプを読み込み
        _ = temp_manager.load_prompt("system")
        _ = temp_manager.load_prompt("detection")

        # 各タイプが独立してキャッシュされる
        assert "system" in temp_manager._cache
        assert "detection" in temp_manager._cache
        assert temp_manager._cache["system"] != temp_manager._cache["detection"]

        # 一方をクリアしても他方は影響されない
        temp_manager._cache.pop("system")
        assert "system" not in temp_manager._cache
        assert "detection" in temp_manager._cache


class TestPromptManagerIntegration:
    """PromptManager統合テスト"""

    @pytest.fixture
    def temp_manager(self):
        """テスト用PromptManagerフィクスチャ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            prompts_dir = Path(temp_dir) / "prompts"
            settings = PromptManagerSettings(prompts_dir=prompts_dir)
            yield PromptManager(settings)

    def test_full_workflow_integration(self, temp_manager):
        """完全ワークフロー統合テスト"""
        # 1. デフォルトプロンプト作成
        temp_manager.create_default_prompts()

        # 2. プロンプト一覧取得
        prompts = temp_manager.list_prompts()
        assert len(prompts) == 3
        assert "system" in prompts

        # 3. プロンプト読み込み
        variables = {"file_name": "test.py", "language": "python"}
        detection_prompt = temp_manager.load_prompt("detection", variables)
        assert "test.py" in detection_prompt
        assert "python" in detection_prompt

        # 4. キャッシュ確認
        assert "detection" in temp_manager._cache

        # 5. キャッシュクリアと再読み込み
        temp_manager.clear_cache()
        detection_prompt2 = temp_manager.load_prompt("detection", variables)
        assert detection_prompt == detection_prompt2

    def test_custom_and_default_prompts_coexistence(self, temp_manager):
        """カスタムとデフォルトプロンプト共存テスト"""
        temp_manager.prompts_dir.mkdir()

        # カスタムsystemプロンプト作成
        custom_system = "Custom system prompt for testing"
        system_file = temp_manager.prompts_dir / "system.md"
        system_file.write_text(custom_system, encoding="utf-8")

        # カスタムプロンプトとデフォルトの組み合わせ
        system_prompt = temp_manager.load_prompt("system")  # カスタム
        detection_prompt = temp_manager.load_prompt("detection")  # デフォルト

        assert system_prompt == custom_system
        assert detection_prompt == temp_manager.DEFAULT_PROMPTS["detection"]

        # プロンプト一覧での表示確認
        prompts = temp_manager.list_prompts()
        assert "system" in prompts  # カスタム（default表示なし）
        assert "detection (default)" in prompts  # デフォルト

    def test_error_recovery_scenarios(self, temp_manager):
        """エラー後の復旧シナリオテスト"""
        temp_manager.prompts_dir.mkdir()

        # 破損したファイル作成（読み込みでエラーが発生）
        system_file = temp_manager.prompts_dir / "system.md"
        system_file.touch()

        with patch("pathlib.Path.read_text", side_effect=IOError("File corrupted")):
            # エラー時にデフォルトにフォールバック
            prompt = temp_manager.load_prompt("system")
            assert prompt == temp_manager.DEFAULT_PROMPTS["system"]

        # ファイル修復後、キャッシュクリアで再読み込み可能
        fixed_content = "Fixed system prompt"
        system_file.write_text(fixed_content, encoding="utf-8")

        temp_manager.clear_cache()
        prompt2 = temp_manager.load_prompt("system")
        assert prompt2 == fixed_content

    def test_performance_caching_behavior(self, temp_manager):
        """パフォーマンスキャッシュ動作テスト"""
        temp_manager.prompts_dir.mkdir()

        # 大きなファイル作成（パフォーマンステスト用）
        large_content = "Large prompt content\n" * 1000
        system_file = temp_manager.prompts_dir / "system.md"
        system_file.write_text(large_content, encoding="utf-8")

        # 初回読み込み（ファイルI/Oあり）
        original_read_text = Path.read_text
        read_count = 0
        
        def counting_read_text(self, *args, **kwargs):
            nonlocal read_count
            read_count += 1
            return original_read_text(self, *args, **kwargs)
        
        with patch.object(Path, "read_text", counting_read_text):
            prompt1 = temp_manager.load_prompt("system")
            assert read_count == 1
            
            # 2回目読み込み（キャッシュから、ファイルI/Oなし）
            prompt2 = temp_manager.load_prompt("system")
            assert read_count == 1  # 読み込み回数は増えない

        # 内容は同じ
        assert prompt1 == prompt2
        assert prompt1 == large_content


class TestPromptManagerErrorHandling:
    """PromptManagerエラーハンドリングテスト"""

    def test_initialization_error_resilience(self):
        """初期化エラー耐性テスト"""
        # 不正なパスでも初期化が成功することを確認
        from antipattern_guard.utils.prompt_manager import PromptManagerSettings
        
        settings = PromptManagerSettings(prompts_dir=Path("/nonexistent/path"))
        manager = PromptManager(settings)

        assert manager.prompts_dir == Path("/nonexistent/path")
        assert manager._cache == {}

        # デフォルトプロンプトは使用可能
        prompt = manager.load_prompt("system")
        assert prompt == manager.DEFAULT_PROMPTS["system"]

    def test_load_prompt_error_handling(self):
        """プロンプト読み込みエラーハンドリングテスト"""
        from antipattern_guard.utils.prompt_manager import PromptManagerSettings
        
        with tempfile.TemporaryDirectory() as temp_dir:
            prompts_dir = Path(temp_dir) / "prompts"
            settings = PromptManagerSettings(prompts_dir=prompts_dir)
            manager = PromptManager(settings)

            # ディレクトリなしでもデフォルトにフォールバック
            prompt = manager.load_prompt("system")
            assert prompt == manager.DEFAULT_PROMPTS["system"]

    def test_create_default_prompts_error_tolerance(self):
        """デフォルトプロンプト作成エラー耐性テスト"""
        from antipattern_guard.utils.prompt_manager import PromptManagerSettings
        
        settings = PromptManagerSettings(prompts_dir=Path("/readonly/path"))
        manager = PromptManager(settings)

        # 書き込み不可能なパスでもエラーを発生させない
        try:
            manager.create_default_prompts()
        except Exception:
            pytest.fail("create_default_prompts should not raise exceptions")

    def test_variable_expansion_error_handling(self):
        """変数展開エラーハンドリングテスト"""
        settings = PromptManagerSettings(prompts_dir=Path("dummy"))
        manager = PromptManager(settings)

        # 不正な変数辞書でもエラーを発生させない
        invalid_variables = {
            123: "invalid_key",  # 不正なキー
            "valid_key": None,  # None値
        }

        try:
            prompt = manager.load_prompt("detection", invalid_variables)
            # エラーが発生しないことを確認
            assert isinstance(prompt, str)
        except Exception:
            pytest.fail("load_prompt should handle invalid variables gracefully")
