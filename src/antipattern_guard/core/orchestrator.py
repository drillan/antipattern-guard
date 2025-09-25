"""分析プロセスの統合管理"""

import asyncio
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any, List, Optional

from ..core.cache import AnalysisCache
from ..core.exceptions import AnalysisError
from ..core.models import AnalysisResult, CacheConfig, FileAnalysisResult
from ..data.file_handler import FileHandler
from ..integration.claude_cli import ClaudeInterface

logger = logging.getLogger(__name__)


class AnalysisOrchestrator:
    """分析プロセスの統合管理

    単一ファイル/ディレクトリの分析を管理し、並列処理を制御
    """

    def __init__(self, config: Optional[dict[str, Any]] = None):
        """初期化

        Args:
            config: 設定辞書
        """
        self.config = config or {}
        self.file_handler = FileHandler(
            include_patterns=self.config.get("include_patterns"),
            exclude_patterns=self.config.get("exclude_patterns"),
        )

        # キャッシュ設定
        cache_config = self.config.get("cache")
        if cache_config and isinstance(cache_config, dict):
            cache_config_obj = CacheConfig(**cache_config)
            self.cache = (
                AnalysisCache(cache_config_obj) if cache_config_obj.enabled else None
            )
        else:
            # デフォルトキャッシュ設定
            default_cache = CacheConfig()
            self.cache = AnalysisCache(default_cache) if default_cache.enabled else None

    def analyze_file(
        self,
        file_path: Path,
        rules: List[Path],
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        timeout: float = 60.0,
    ) -> AnalysisResult:
        """単一ファイル分析（同期インターフェース）

        Args:
            file_path: 分析対象ファイル
            rules: ルールファイルリスト
            model: 使用するClaudeモデル
            system_prompt: システムプロンプト
            timeout: タイムアウト時間（秒）

        Returns:
            AnalysisResult: 分析結果

        Raises:
            AnalysisError: 分析エラー
        """
        return asyncio.run(
            self._analyze_file_async(file_path, rules, model, system_prompt, timeout)
        )

    def analyze_directory(
        self,
        dir_path: Path,
        rules: List[Path],
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        timeout: float = 60.0,
        max_workers: Optional[int] = None,
        recursive: bool = True,
    ) -> AnalysisResult:
        """ディレクトリ分析（同期インターフェース）

        Args:
            dir_path: 分析対象ディレクトリ
            rules: ルールファイルリスト
            model: 使用するClaudeモデル
            system_prompt: システムプロンプト
            timeout: タイムアウト時間（秒）
            max_workers: 最大並列数（Noneの場合はCPU数に応じて自動決定）
            recursive: 再帰的検索

        Returns:
            AnalysisResult: 分析結果

        Raises:
            AnalysisError: 分析エラー
        """
        return asyncio.run(
            self._analyze_directory_async(
                dir_path, rules, model, system_prompt, timeout, max_workers, recursive
            )
        )

    async def _analyze_file_async(
        self,
        file_path: Path,
        rules: List[Path],
        model: Optional[str],
        system_prompt: Optional[str],
        timeout: float,
    ) -> AnalysisResult:
        """単一ファイル分析（非同期）

        Args:
            file_path: 分析対象ファイル
            rules: ルールファイルリスト
            model: 使用するClaudeモデル
            system_prompt: システムプロンプト
            timeout: タイムアウト時間（秒）

        Returns:
            AnalysisResult: 分析結果
        """
        start_time = asyncio.get_event_loop().time()

        # ファイル存在チェック
        if not file_path.exists():
            raise AnalysisError(f"File not found: {file_path}")

        # ルール読み込み・結合
        rules_content = self._load_and_combine_rules(rules)

        # Claude インターフェース作成（キャッシュ付き）
        claude = ClaudeInterface(
            model=model, system_prompt=system_prompt, cache=self.cache
        )

        # 分析実行
        try:
            file_result = await claude.analyze_file(file_path, rules_content, timeout)
        except Exception as e:
            logger.error(f"Failed to analyze {file_path}: {e}")
            raise AnalysisError(f"Analysis failed for {file_path}: {e}")

        total_time = asyncio.get_event_loop().time() - start_time

        return AnalysisResult(
            files=[file_result],
            total_time=total_time,
            total_violations=len(file_result.violations),
            timestamp=datetime.now(),
            interruption_info=None,
        )

    async def _analyze_directory_async(
        self,
        dir_path: Path,
        rules: List[Path],
        model: Optional[str],
        system_prompt: Optional[str],
        timeout: float,
        max_workers: Optional[int],
        recursive: bool,
    ) -> AnalysisResult:
        """ディレクトリ分析（非同期）

        Args:
            dir_path: 分析対象ディレクトリ
            rules: ルールファイルリスト
            model: 使用するClaudeモデル
            system_prompt: システムプロンプト
            timeout: タイムアウト時間（秒）
            max_workers: 最大並列数
            recursive: 再帰的検索

        Returns:
            AnalysisResult: 分析結果
        """
        start_time = asyncio.get_event_loop().time()

        # ファイル検出
        target_files = self.file_handler.discover_files(dir_path, recursive=recursive)

        if not target_files:
            raise AnalysisError(f"No analyzable files found in {dir_path}")

        logger.info(f"Found {len(target_files)} files to analyze")

        # ルール読み込み・結合
        rules_content = self._load_and_combine_rules(rules)

        # Claude インターフェース作成（キャッシュ付き）
        claude = ClaudeInterface(
            model=model, system_prompt=system_prompt, cache=self.cache
        )

        # 並列数決定（最大4並列、CPU数に応じて調整）
        if max_workers is None:
            max_workers = min(os.cpu_count() or 1, 4)

        completed_files = []
        failed_files = []

        try:
            # セマフォで並列数制御
            semaphore = asyncio.Semaphore(max_workers)

            async def analyze_with_semaphore(
                file_path: Path,
            ) -> Optional[FileAnalysisResult]:
                """セマフォ付きファイル分析"""
                async with semaphore:
                    try:
                        logger.info(f"Analyzing {file_path}...")
                        result = await claude.analyze_file(
                            file_path, rules_content, timeout
                        )
                        logger.info(
                            f"Completed {file_path}: {len(result.violations)} violations"
                        )
                        return result
                    except Exception as e:
                        logger.error(f"Failed to analyze {file_path}: {e}")
                        failed_files.append((file_path, str(e)))
                        return None

            # 並列分析実行
            tasks = [analyze_with_semaphore(f) for f in target_files]
            results = await asyncio.gather(*tasks, return_exceptions=False)

            # 成功した結果のみ収集
            completed_files = [r for r in results if r is not None]

            # 全ファイル失敗チェック
            if not completed_files:
                error_details = "\\n".join(
                    f"  • {path}: {error}" for path, error in failed_files
                )
                raise AnalysisError(
                    f"All file analyses failed:\\n{error_details}\\n\\n"
                    f"Troubleshooting:\\n"
                    f"  • Try different model: --model sonnet or --model opus\\n"
                    f"  • Check file permissions\\n"
                    f"  • Verify rule files are valid"
                )

            # 部分失敗の場合は警告を出す
            if failed_files:
                logger.warning(f"{len(failed_files)} files failed analysis")
                for path, error in failed_files:
                    logger.warning(f"  • {path}: {error}")

        except KeyboardInterrupt:
            # Ctrl+C中断時の処理
            logger.info("Analysis interrupted by user")

            if completed_files:
                total_time = asyncio.get_event_loop().time() - start_time
                return AnalysisResult(
                    files=completed_files,
                    total_time=total_time,
                    total_violations=sum(len(f.violations) for f in completed_files),
                    timestamp=datetime.now(),
                    interruption_info={
                        "completed_files": len(completed_files),
                        "total_files": len(target_files),
                        "remaining_files": [
                            str(f)
                            for f in target_files
                            if not any(cf.file_path == f for cf in completed_files)
                        ],
                        "error": "User interrupted (Ctrl+C)",
                        "status": "user_interrupted",
                    },
                )
            else:
                raise

        total_time = asyncio.get_event_loop().time() - start_time
        total_violations = sum(len(f.violations) for f in completed_files)

        logger.info(
            f"Analysis completed: {len(completed_files)}/{len(target_files)} files, {total_violations} violations"
        )

        # 部分結果がある場合は中断情報を含める
        interruption_info = None
        if failed_files:
            interruption_info = {
                "completed_files": len(completed_files),
                "total_files": len(target_files),
                "failed_files": [(str(p), e) for p, e in failed_files],
                "status": "partial_failure",
            }

        return AnalysisResult(
            files=completed_files,
            total_time=total_time,
            total_violations=total_violations,
            timestamp=datetime.now(),
            interruption_info=interruption_info,
        )

    def _load_and_combine_rules(self, rule_files: List[Path]) -> str:
        """ルールファイル読み込み・結合

        Args:
            rule_files: ルールファイルリスト

        Returns:
            str: 結合されたルール内容

        Raises:
            AnalysisError: ルールファイル読み込みエラー
        """
        if not rule_files:
            raise AnalysisError("No rule files provided")

        combined_rules = []

        for rule_file in rule_files:
            if not rule_file.exists():
                raise AnalysisError(f"Rule file not found: {rule_file}")

            try:
                content = rule_file.read_text(encoding="utf-8")
                # ルール名をセクションヘッダーとして追加
                combined_rules.append(f"## {rule_file.stem}\\n{content}")
            except Exception as e:
                logger.error(f"Failed to load rule file {rule_file}: {e}")
                raise AnalysisError(f"Failed to load rule file {rule_file}: {e}")

        return "\\n\\n".join(combined_rules)
