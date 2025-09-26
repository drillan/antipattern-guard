"""分析結果キャッシュシステム

SHA256ベースでファイル+ルール+モデルの組み合わせをキャッシュし、
同一条件での分析を高速化する。
"""

import hashlib
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

from ..core.exceptions import AnalysisError
from ..core.models import (
    CacheConfig,
    CacheEntry,
    CacheStatistics,
    FileAnalysisResult,
)

logger = logging.getLogger(__name__)


class AnalysisCache:
    """分析結果キャッシュ管理

    SHA256ハッシュベースでファイル内容、ルール内容、使用モデルの組み合わせに対する
    分析結果をキャッシュし、同一条件での分析を高速化する。

    キャッシュヒット時は0.01秒程度、フル分析は30-60秒のため劇的な高速化を実現。
    """

    def __init__(self, config: CacheConfig):
        """初期化

        Args:
            config: キャッシュ設定
        """
        self.config = config
        self.cache_dir = Path(config.directory) / "analysis"
        self.stats_file = self.cache_dir.parent / "stats.json"

        # キャッシュディレクトリを作成
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # 統計情報の初期化
        self._stats = self._load_statistics()

    def generate_cache_key(
        self, file_path: Path, rules_content: str, model: str
    ) -> str:
        """キャッシュキー生成

        ファイル内容、ルール内容、モデル名の組み合わせからSHA256ハッシュを生成。
        1バイトでも変更があれば全く異なるキーとなり、確実にキャッシュミスとなる。

        Args:
            file_path: 分析対象ファイル
            rules_content: ルール内容
            model: 使用モデル

        Returns:
            str: SHA256ハッシュキー（64文字）

        Raises:
            AnalysisError: ファイル読み込みエラー
        """
        try:
            # ファイル内容のハッシュ
            file_content = file_path.read_text(encoding="utf-8")
            file_hash = hashlib.sha256(file_content.encode("utf-8")).hexdigest()

            # ルール内容のハッシュ
            rules_hash = hashlib.sha256(rules_content.encode("utf-8")).hexdigest()

            # モデル名のハッシュ
            model_hash = hashlib.sha256(model.encode("utf-8")).hexdigest()

            # 組み合わせキー生成
            combined = f"{file_hash}:{rules_hash}:{model_hash}"
            cache_key = hashlib.sha256(combined.encode("utf-8")).hexdigest()

            logger.debug(f"Generated cache key: {cache_key}")
            return cache_key

        except Exception as e:
            logger.error(f"Failed to generate cache key for {file_path}: {e}")
            raise AnalysisError(f"Cache key generation failed: {e}") from e

    async def get_cached_result(self, cache_key: str) -> Optional[FileAnalysisResult]:
        """キャッシュから分析結果を取得

        TTL期限内のキャッシュエントリが存在する場合、分析結果を復元して返す。
        期限切れの場合はファイルを削除してNoneを返す。

        Args:
            cache_key: キャッシュキー

        Returns:
            Optional[FileAnalysisResult]: キャッシュヒット時は分析結果、ミス時はNone
        """
        if not self.config.enabled:
            return None

        cache_file = self.cache_dir / f"{cache_key}.json"

        if not cache_file.exists():
            logger.debug(f"Cache miss: {cache_key} (file not found)")
            self._stats.miss_count += 1
            self._save_statistics()
            return None

        try:
            # キャッシュファイル読み込み
            cache_data = json.loads(cache_file.read_text(encoding="utf-8"))
            cache_entry = CacheEntry.model_validate(cache_data)

            # TTL確認
            age = datetime.now() - cache_entry.created_at
            if age.total_seconds() > self.config.ttl:
                logger.debug(
                    f"Cache expired: {cache_key} (age: {age.total_seconds()}s)"
                )
                cache_file.unlink()  # 期限切れファイルを削除
                self._stats.expired_count += 1
                self._stats.miss_count += 1
                self._save_statistics()
                return None

            # アクセス時刻を更新
            cache_entry.accessed_at = datetime.now()
            cache_file.write_text(
                cache_entry.model_dump_json(indent=2), encoding="utf-8"
            )

            # 分析結果を復元
            result = FileAnalysisResult.model_validate(cache_entry.result)
            result.cache_hit = True  # キャッシュヒットフラグを設定

            logger.info(f"Cache hit: {cache_key}")
            self._stats.hit_count += 1
            self._save_statistics()

            return result

        except Exception as e:
            logger.warning(f"Failed to load cache entry {cache_key}: {e}")
            # 破損したキャッシュファイルを削除
            try:
                cache_file.unlink()
            except OSError:
                pass
            self._stats.miss_count += 1
            self._save_statistics()
            # 破損したキャッシュファイルの場合はNoneを返す（キャッシュミスとして扱う）
            return None

    async def save_result(
        self,
        cache_key: str,
        result: FileAnalysisResult,
        file_size: int,
        rules_size: int,
    ) -> None:
        """分析結果をキャッシュに保存

        Args:
            cache_key: キャッシュキー
            result: 分析結果
            file_size: ファイルサイズ（バイト）
            rules_size: ルールサイズ（バイト）
        """
        if not self.config.enabled:
            return

        try:
            # キャッシュエントリ作成
            cache_entry = CacheEntry(
                key=cache_key,
                file_hash=cache_key[:16],  # 最初の16文字をfile_hashとして保存
                rules_hash=cache_key[16:32],  # 次の16文字をrules_hashとして保存
                model=result.model_used,
                result=result.model_dump(),
                file_size=file_size,
                rules_size=rules_size,
            )

            # ファイルに保存
            cache_file = self.cache_dir / f"{cache_key}.json"
            cache_file.write_text(
                cache_entry.model_dump_json(indent=2), encoding="utf-8"
            )

            logger.info(f"Cached result: {cache_key}")

        except Exception as e:
            # キャッシュ保存失敗は分析処理を停止しない（透過的なエラー処理）
            logger.warning(f"Failed to cache result {cache_key}: {e}")

    async def cleanup_expired(self) -> int:
        """期限切れキャッシュファイルを削除

        Returns:
            int: 削除したファイル数
        """
        if not self.cache_dir.exists():
            return 0

        deleted_count = 0
        cutoff_time = datetime.now() - timedelta(seconds=self.config.ttl)

        try:
            for cache_file in self.cache_dir.glob("*.json"):
                try:
                    cache_data = json.loads(cache_file.read_text(encoding="utf-8"))
                    cache_entry = CacheEntry.model_validate(cache_data)

                    if cache_entry.created_at < cutoff_time:
                        cache_file.unlink()
                        deleted_count += 1
                        logger.debug(f"Deleted expired cache: {cache_file.name}")

                except Exception as e:
                    # 破損ファイルも削除
                    logger.debug(f"Deleted corrupted cache file {cache_file.name}: {e}")
                    cache_file.unlink()
                    deleted_count += 1

            # 統計更新
            self._stats.expired_count += deleted_count
            self._stats.last_cleanup = datetime.now()
            self._save_statistics()

            if deleted_count > 0:
                logger.info(f"Cleaned up {deleted_count} expired cache entries")

        except Exception as e:
            logger.error(f"Cache cleanup failed: {e}")

        return deleted_count

    def clear_all(self) -> int:
        """全キャッシュファイルを削除

        Returns:
            int: 削除したファイル数
        """
        if not self.cache_dir.exists():
            return 0

        deleted_count = 0

        try:
            for cache_file in self.cache_dir.glob("*.json"):
                cache_file.unlink()
                deleted_count += 1

            # 統計リセット
            self._stats = CacheStatistics(
                total_entries=0,
                total_size_bytes=0,
                oldest_entry=None,
                newest_entry=None,
                last_cleanup=datetime.now(),
            )
            self._save_statistics()

            logger.info(f"Cleared all cache entries: {deleted_count} files")

        except Exception as e:
            logger.error(f"Failed to clear cache: {e}")

        return deleted_count

    def get_statistics(self) -> CacheStatistics:
        """キャッシュ統計情報を取得

        Returns:
            CacheStatistics: 現在の統計情報
        """
        # リアルタイムで統計を更新
        try:
            total_entries = 0
            total_size = 0
            oldest_entry = None
            newest_entry = None

            if self.cache_dir.exists():
                for cache_file in self.cache_dir.glob("*.json"):
                    try:
                        file_size = cache_file.stat().st_size
                        total_size += file_size
                        total_entries += 1

                        cache_data = json.loads(cache_file.read_text(encoding="utf-8"))
                        cache_entry = CacheEntry.model_validate(cache_data)

                        if (
                            oldest_entry is None
                            or cache_entry.created_at < oldest_entry
                        ):
                            oldest_entry = cache_entry.created_at
                        if (
                            newest_entry is None
                            or cache_entry.created_at > newest_entry
                        ):
                            newest_entry = cache_entry.created_at

                    except Exception:
                        # 破損ファイルはスキップ
                        continue

            # 統計を更新
            self._stats.total_entries = total_entries
            self._stats.total_size_bytes = total_size
            self._stats.oldest_entry = oldest_entry
            self._stats.newest_entry = newest_entry

        except Exception as e:
            logger.error(f"Failed to update statistics: {e}")

        return self._stats

    def _load_statistics(self) -> CacheStatistics:
        """統計ファイルから統計情報を読み込み（堅牢なエラーハンドリング付き）

        Returns:
            CacheStatistics: 統計情報
        """
        if not self.stats_file.exists():
            # 統計ファイルが存在しない場合は初期値を返す
            return CacheStatistics(
                total_entries=0,
                total_size_bytes=0,
                hit_count=0,
                miss_count=0,
                expired_count=0,
                oldest_entry=None,
                newest_entry=None,
                last_cleanup=None,
            )

        try:
            stats_data = json.loads(self.stats_file.read_text(encoding="utf-8"))
            return CacheStatistics.model_validate(stats_data)
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            # JSONファイル破損の場合は詳細ログと自動回復
            logger.warning(
                f"破損した統計ファイルを検出しました: {self.stats_file}. "
                f"エラー詳細: {e}. 初期状態で再生成します。"
            )
            return self._recover_from_corrupted_stats(f"JSON parsing error: {e}")
        except ValidationError as e:
            # Pydanticバリデーション失敗（今回のケース）の場合も自動回復
            logger.warning(
                f"統計ファイルのバリデーションに失敗しました: {self.stats_file}. "
                f"エラー詳細: {e}. 初期状態で再生成します。"
            )
            return self._recover_from_corrupted_stats(f"Validation error: {e}")
        except Exception as e:
            # 予期しないエラーの場合は従来通りAnalysisErrorで停止
            raise AnalysisError(
                f"キャッシュ統計ファイルの読み込みに失敗しました: {self.stats_file}. "
                f"エラー詳細: {e}"
            )

    def _recover_from_corrupted_stats(self, error_detail: str) -> CacheStatistics:
        """破損した統計ファイルからの回復処理

        破損したファイルをバックアップし、初期状態で再生成する

        Args:
            error_detail: エラーの詳細情報

        Returns:
            CacheStatistics: 初期状態の統計情報
        """
        try:
            # 破損ファイルをバックアップ
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = self.stats_file.with_suffix(f".corrupted_{timestamp}.json")

            if self.stats_file.exists():
                self.stats_file.rename(backup_path)
                logger.info(
                    f"破損した統計ファイルをバックアップしました: {backup_path}"
                )

            # 初期統計情報を作成
            initial_stats = CacheStatistics(
                total_entries=0,
                total_size_bytes=0,
                hit_count=0,
                miss_count=0,
                expired_count=0,
                oldest_entry=None,
                newest_entry=None,
                last_cleanup=None,
            )

            # 統計情報を更新して新しいファイルを保存
            self._stats = initial_stats
            self._save_statistics()

            logger.info(f"統計ファイルを初期状態で再生成しました: {self.stats_file}")
            return initial_stats

        except Exception as recovery_error:
            logger.error(
                f"統計ファイル回復処理中にエラーが発生しました: {recovery_error}. "
                f"初期統計情報を返します。"
            )
            # 回復処理が失敗しても、初期統計情報を返してシステムを継続
            return CacheStatistics(
                total_entries=0,
                total_size_bytes=0,
                hit_count=0,
                miss_count=0,
                expired_count=0,
                oldest_entry=None,
                newest_entry=None,
                last_cleanup=None,
            )

    def _save_statistics(self) -> None:
        """統計情報をファイルに保存"""
        try:
            self.stats_file.write_text(
                self._stats.model_dump_json(indent=2), encoding="utf-8"
            )
        except Exception as e:
            logger.error(f"Failed to save cache statistics: {e}")
