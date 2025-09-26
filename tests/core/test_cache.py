"""キャッシュ機能のテスト"""

import asyncio
import json
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from src.antipattern_guard.core.cache import AnalysisCache
from src.antipattern_guard.core.models import (
    CacheConfig,
    CacheEntry,
    CacheStatistics,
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

    def test_cache_statistics_serialization_roundtrip(self):
        """CacheStatistics シリアライズ/デシリアライズのラウンドトリップテスト"""
        now = datetime.now()
        original_stats = CacheStatistics(
            total_entries=10,
            total_size_bytes=1024,
            hit_count=5,
            miss_count=3,
            expired_count=2,
            oldest_entry=now,
            newest_entry=now,
            last_cleanup=now,
        )

        # シリアライズ
        serialized = original_stats.model_dump_json()
        assert isinstance(serialized, str)

        # JSON内容確認（None値が空文字列になっていることを確認）
        json_data = json.loads(serialized)
        assert json_data["total_entries"] == 10
        assert (
            json_data["oldest_entry"] != ""
        )  # 日時が設定されているので空文字列ではない

        # デシリアライズ
        deserialized_stats = CacheStatistics.model_validate_json(serialized)

        # ラウンドトリップが成功することを確認
        assert deserialized_stats.total_entries == original_stats.total_entries
        assert deserialized_stats.total_size_bytes == original_stats.total_size_bytes
        assert deserialized_stats.hit_count == original_stats.hit_count
        assert deserialized_stats.miss_count == original_stats.miss_count
        assert deserialized_stats.expired_count == original_stats.expired_count
        # datetime比較は秒精度で実行（マイクロ秒の違いを無視）
        assert deserialized_stats.oldest_entry.replace(
            microsecond=0
        ) == original_stats.oldest_entry.replace(microsecond=0)
        assert deserialized_stats.newest_entry.replace(
            microsecond=0
        ) == original_stats.newest_entry.replace(microsecond=0)
        assert deserialized_stats.last_cleanup.replace(
            microsecond=0
        ) == original_stats.last_cleanup.replace(microsecond=0)

    def test_cache_statistics_empty_string_validation(self):
        """CacheStatistics の空文字列→None変換バリデーションテスト"""
        # 空文字列を含むJSONデータ（問題となっていた形式）
        problematic_json = {
            "total_entries": 0,
            "total_size_bytes": 0,
            "hit_count": 0,
            "miss_count": 59,
            "expired_count": 1,
            "oldest_entry": "",  # 問題の空文字列
            "newest_entry": "",  # 問題の空文字列
            "last_cleanup": "",  # 問題の空文字列
        }

        # 修正されたバリデーターにより、これが成功するはず
        stats = CacheStatistics.model_validate(problematic_json)

        # 空文字列がNoneに変換されていることを確認
        assert stats.oldest_entry is None
        assert stats.newest_entry is None
        assert stats.last_cleanup is None

        # 他のフィールドは正常に変換されている
        assert stats.total_entries == 0
        assert stats.miss_count == 59
        assert stats.expired_count == 1

    def test_cache_statistics_none_values_serialization(self):
        """None値のシリアライゼーションテスト"""
        stats_with_none = CacheStatistics(
            total_entries=5,
            total_size_bytes=512,
            hit_count=2,
            miss_count=3,
            expired_count=0,
            oldest_entry=None,  # None値を明示的に設定
            newest_entry=None,  # None値を明示的に設定
            last_cleanup=None,  # None値を明示的に設定
        )

        # シリアライズ
        serialized = stats_with_none.model_dump_json()
        json_data = json.loads(serialized)

        # None値が空文字列に変換されていることを確認
        assert json_data["oldest_entry"] == ""
        assert json_data["newest_entry"] == ""
        assert json_data["last_cleanup"] == ""

        # デシリアライズして元に戻ることを確認
        reconstructed_stats = CacheStatistics.model_validate(json_data)
        assert reconstructed_stats.oldest_entry is None
        assert reconstructed_stats.newest_entry is None
        assert reconstructed_stats.last_cleanup is None

    def test_cache_statistics_recovery_from_corrupted_file(self, cache):
        """破損した統計ファイルからの回復テスト"""
        # 破損した統計ファイルを作成（ValidationError を引き起こす内容）
        corrupted_stats_content = {
            "total_entries": 0,
            "total_size_bytes": 0,
            "hit_count": 0,
            "miss_count": 59,
            "expired_count": 1,
            "oldest_entry": "",  # 空文字列で問題を発生させる
            "newest_entry": "",
            "last_cleanup": "",
        }

        # field_validator修正前の動作をシミュレートするため、
        # 一時的にvalidationを無効化したデータを作成
        cache.stats_file.write_text(
            json.dumps(corrupted_stats_content), encoding="utf-8"
        )

        # 統計情報の読み込み（修正済みvalidatorにより正常に処理されるはず）
        loaded_stats = cache._load_statistics()

        # 正常にロードされることを確認
        assert loaded_stats is not None
        assert loaded_stats.oldest_entry is None
        assert loaded_stats.newest_entry is None
        assert loaded_stats.last_cleanup is None
        assert loaded_stats.miss_count == 59

    def test_cache_recovery_from_json_parsing_error(self, cache):
        """JSON解析エラーからの回復テスト"""
        # 不正なJSONファイルを作成（実際のstats_fileパスを使用）
        cache.stats_file.write_text("invalid json content { broken", encoding="utf-8")

        # 回復処理が動作することを確認
        recovered_stats = cache._load_statistics()

        # 初期状態の統計情報が返されることを確認
        assert recovered_stats.total_entries == 0
        assert recovered_stats.total_size_bytes == 0
        assert recovered_stats.hit_count == 0
        assert recovered_stats.miss_count == 0
        assert recovered_stats.expired_count == 0
        assert recovered_stats.oldest_entry is None
        assert recovered_stats.newest_entry is None
        assert recovered_stats.last_cleanup is None

        # 破損ファイルがバックアップされていることを確認
        backup_files = list(cache.stats_file.parent.glob("stats.corrupted_*.json"))
        assert len(backup_files) >= 1

        # 新しい統計ファイルが作成されていることを確認
        assert cache.stats_file.exists()

        # 新しいファイルが正常なJSONであることを確認
        new_content = json.loads(cache.stats_file.read_text(encoding="utf-8"))
        assert "total_entries" in new_content
        assert new_content["total_entries"] == 0

    def test_cache_recovery_preserves_operation(
        self, cache, sample_file, sample_result
    ):
        """統計ファイル回復後もキャッシュ操作が正常に継続することを確認"""
        # 破損した統計ファイルを作成
        cache.stats_file.write_text("{ invalid json", encoding="utf-8")

        # キャッシュ操作を実行（内部的に統計ファイル回復が発生）
        rules_content = "# Test Rule"
        _ = cache.generate_cache_key(sample_file, rules_content, "sonnet")

        # 統計情報取得（回復処理がトリガーされる）
        initial_stats = cache.get_statistics()
        assert initial_stats.total_entries == 0

        # 通常のキャッシュ操作が正常に動作することを確認
        # (実際の保存は非同期なので、統計更新メソッドを直接テスト)
        cache._stats.hit_count += 1
        cache._save_statistics()

        # 統計情報が正常に保存・読み込みされることを確認
        reloaded_stats = cache._load_statistics()
        assert reloaded_stats.hit_count == 1
