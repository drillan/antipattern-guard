"""キャッシュ機能のテスト"""

import asyncio
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from src.antipattern_guard.core.cache import AnalysisCache
from src.antipattern_guard.core.models import (
    CacheConfig,
    CacheEntry,
    FileAnalysisResult,
)


class TestAnalysisCache:
    """AnalysisCacheクラスのテスト"""

    @pytest.fixture
    def temp_cache_dir(self):
        """テスト用の一時キャッシュディレクトリ"""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield Path(temp_dir)

    @pytest.fixture
    def cache_config(self, temp_cache_dir):
        """テスト用キャッシュ設定"""
        return CacheConfig(
            enabled=True,
            ttl=3600,  # 1時間
            directory=str(temp_cache_dir),
        )

    @pytest.fixture
    def cache(self, cache_config):
        """テスト用キャッシュインスタンス"""
        return AnalysisCache(cache_config)

    @pytest.fixture
    def sample_file(self, temp_cache_dir):
        """テスト用サンプルファイル"""
        sample_file = temp_cache_dir / "sample.py"
        sample_file.write_text(
            """
def test_function():
    return "Hello World"
        """.strip(),
            encoding="utf-8",
        )
        return sample_file

    @pytest.fixture
    def sample_result(self, sample_file):
        """テスト用分析結果"""
        return FileAnalysisResult(
            file_path=sample_file,
            violations=[],
            analysis_time=1.5,
            model_used="sonnet",
            cache_hit=False,
            file_size=50,
            line_count=3,
        )

    def test_cache_key_generation(self, cache, sample_file):
        """キャッシュキー生成のテスト"""
        rules_content = "# Test Rule\nDetect patterns"
        model = "sonnet"

        # 同じ入力に対して同じキーが生成される
        key1 = cache.generate_cache_key(sample_file, rules_content, model)
        key2 = cache.generate_cache_key(sample_file, rules_content, model)
        assert key1 == key2
        assert len(key1) == 64  # SHA256は64文字

        # ファイル内容が変わると異なるキーが生成される
        sample_file.write_text("# Different content", encoding="utf-8")
        key3 = cache.generate_cache_key(sample_file, rules_content, model)
        assert key1 != key3

    def test_cache_key_generation_different_inputs(self, cache, sample_file):
        """異なる入力でのキャッシュキー生成テスト"""
        rules1 = "# Rule 1"
        rules2 = "# Rule 2"
        model1 = "sonnet"
        model2 = "haiku"

        key1 = cache.generate_cache_key(sample_file, rules1, model1)
        key2 = cache.generate_cache_key(sample_file, rules2, model1)  # 異なるルール
        key3 = cache.generate_cache_key(sample_file, rules1, model2)  # 異なるモデル

        # すべて異なるキーが生成される
        assert key1 != key2
        assert key1 != key3
        assert key2 != key3

    @pytest.mark.asyncio
    async def test_cache_miss_no_file(self, cache):
        """キャッシュファイルが存在しない場合のミステスト"""
        cache_key = "nonexistent_key"
        result = await cache.get_cached_result(cache_key)
        assert result is None

    @pytest.mark.asyncio
    async def test_cache_save_and_hit(self, cache, sample_file, sample_result):
        """キャッシュ保存とヒットのテスト"""
        rules_content = "# Test Rule"
        cache_key = cache.generate_cache_key(sample_file, rules_content, "sonnet")

        # キャッシュに保存
        await cache.save_result(cache_key, sample_result, 100, 20)

        # キャッシュからヒット
        cached_result = await cache.get_cached_result(cache_key)
        assert cached_result is not None
        assert cached_result.cache_hit is True
        assert cached_result.file_path == sample_result.file_path
        assert cached_result.model_used == sample_result.model_used
        assert len(cached_result.violations) == len(sample_result.violations)

    @pytest.mark.asyncio
    async def test_cache_ttl_expiry(self, cache, sample_file, sample_result):
        """TTL期限切れのテスト"""
        # 期限切れのキャッシュ設定（1秒）
        cache.config.ttl = 1

        rules_content = "# Test Rule"
        cache_key = cache.generate_cache_key(sample_file, rules_content, "sonnet")

        # キャッシュに保存
        await cache.save_result(cache_key, sample_result, 100, 20)

        # 即座にアクセス（ヒットするはず）
        cached_result = await cache.get_cached_result(cache_key)
        assert cached_result is not None

        # 1.1秒待機
        await asyncio.sleep(1.1)

        # 期限切れでミス
        expired_result = await cache.get_cached_result(cache_key)
        assert expired_result is None

    @pytest.mark.asyncio
    async def test_cache_disabled(self, temp_cache_dir):
        """キャッシュ無効時のテスト"""
        # 無効なキャッシュ設定
        disabled_config = CacheConfig(enabled=False, directory=str(temp_cache_dir))
        cache = AnalysisCache(disabled_config)

        cache_key = "test_key"
        result = await cache.get_cached_result(cache_key)
        assert result is None

    @pytest.mark.asyncio
    async def test_cleanup_expired(self, cache, sample_file, sample_result):
        """期限切れキャッシュのクリーンアップテスト"""
        # TTLを1秒に設定
        cache.config.ttl = 1

        rules_content = "# Test Rule"
        cache_key = cache.generate_cache_key(sample_file, rules_content, "sonnet")

        # キャッシュに保存
        await cache.save_result(cache_key, sample_result, 100, 20)

        # 統計確認
        stats = cache.get_statistics()
        assert stats.total_entries == 1

        # 1.1秒待機
        await asyncio.sleep(1.1)

        # クリーンアップ実行
        deleted_count = await cache.cleanup_expired()
        assert deleted_count == 1

        # 統計確認
        stats = cache.get_statistics()
        assert stats.total_entries == 0

    def test_clear_all(self, cache, sample_file, sample_result):
        """全キャッシュクリアのテスト"""
        # キャッシュファイルを手動で作成
        cache_entry = CacheEntry(
            key="test_key",
            file_hash="file_hash",
            rules_hash="rules_hash",
            model="sonnet",
            result=sample_result.model_dump(),
            file_size=100,
            rules_size=20,
        )

        cache_file = cache.cache_dir / "test_key.json"
        cache_file.write_text(cache_entry.model_dump_json(indent=2), encoding="utf-8")

        # 統計確認
        stats = cache.get_statistics()
        assert stats.total_entries == 1

        # 全クリア
        deleted_count = cache.clear_all()
        assert deleted_count == 1

        # 統計確認
        stats = cache.get_statistics()
        assert stats.total_entries == 0

    def test_statistics(self, cache, sample_file, sample_result):
        """統計情報のテスト"""
        # 初期状態
        stats = cache.get_statistics()
        assert stats.total_entries == 0
        assert stats.total_size_bytes == 0
        assert stats.hit_rate == 0.0

        # キャッシュエントリを手動で作成
        cache_entry = CacheEntry(
            key="test_key",
            file_hash="file_hash",
            rules_hash="rules_hash",
            model="sonnet",
            result=sample_result.model_dump(),
            file_size=100,
            rules_size=20,
        )

        cache_file = cache.cache_dir / "test_key.json"
        cache_file.write_text(cache_entry.model_dump_json(indent=2), encoding="utf-8")

        # 統計確認
        stats = cache.get_statistics()
        assert stats.total_entries == 1
        assert stats.total_size_bytes > 0
        assert stats.oldest_entry is not None
        assert stats.newest_entry is not None

    @pytest.mark.asyncio
    async def test_corrupted_cache_file_handling(self, cache):
        """破損キャッシュファイルの処理テスト"""
        # 破損したJSONファイルを作成
        corrupted_file = cache.cache_dir / "corrupted_key.json"
        corrupted_file.write_text("invalid json content", encoding="utf-8")

        # キャッシュアクセス（破損ファイルは削除される）
        result = await cache.get_cached_result("corrupted_key")
        assert result is None
        assert not corrupted_file.exists()

    def test_cache_entry_model(self):
        """CacheEntryモデルのテスト"""
        now = datetime.now()
        entry = CacheEntry(
            key="test_key",
            file_hash="file_hash",
            rules_hash="rules_hash",
            model="sonnet",
            result={"violations": []},
            created_at=now,
            file_size=100,
            rules_size=20,
        )

        assert entry.key == "test_key"
        assert entry.model == "sonnet"
        assert entry.file_size == 100

        # JSON シリアライゼーション
        json_data = entry.model_dump_json()
        assert "test_key" in json_data
        assert "sonnet" in json_data
