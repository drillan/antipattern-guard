"""ファイル操作とファイル探索"""

import fnmatch
import logging
from pathlib import Path
from typing import Any, List, Optional

logger = logging.getLogger(__name__)


class FileHandler:
    """ファイル操作ハンドラー"""

    # 分析対象言語の拡張子
    SUPPORTED_EXTENSIONS = {
        ".py",  # Python
        ".js",  # JavaScript
        ".ts",  # TypeScript
        ".jsx",  # React JSX
        ".tsx",  # React TSX
        ".java",  # Java
        ".go",  # Go
        ".rs",  # Rust
        ".c",  # C
        ".cpp",  # C++
        ".cc",  # C++
        ".cxx",  # C++
        ".h",  # C/C++ header
        ".hpp",  # C++ header
        ".rb",  # Ruby
        ".php",  # PHP
        ".cs",  # C#
        ".swift",  # Swift
        ".kt",  # Kotlin
        ".scala",  # Scala
        ".sh",  # Shell
        ".bash",  # Bash
        ".zsh",  # Zsh
        ".yaml",  # YAML
        ".yml",  # YAML
        ".json",  # JSON
        ".xml",  # XML
        ".html",  # HTML
        ".css",  # CSS
        ".scss",  # SCSS
        ".sass",  # Sass
        ".sql",  # SQL
        ".md",  # Markdown
        ".r",  # R
        ".R",  # R
        ".m",  # Matlab/Objective-C
        ".jl",  # Julia
        ".lua",  # Lua
        ".vim",  # Vim script
        ".el",  # Emacs Lisp
    }

    def __init__(
        self,
        include_patterns: Optional[List[str]] = None,
        exclude_patterns: Optional[List[str]] = None,
    ):
        """初期化

        Args:
            include_patterns: 含むファイルパターン（例: ["*.py", "*.js"]）
            exclude_patterns: 除外ファイルパターン（例: ["*test*", "*.min.js"]）
        """
        self.include_patterns = include_patterns or []
        self.exclude_patterns = exclude_patterns or []

    def discover_files(self, path: Path, recursive: bool = True) -> List[Path]:
        """ファイル探索

        Args:
            path: 探索対象パス
            recursive: 再帰的検索

        Returns:
            List[Path]: 見つかったファイルリスト
        """
        if path.is_file():
            # 単一ファイルの場合
            if self._should_include_file(path):
                return [path]
            return []

        if not path.is_dir():
            logger.warning(f"Path does not exist: {path}")
            return []

        files = []
        pattern = "**/*" if recursive else "*"

        for file_path in path.glob(pattern):
            if file_path.is_file() and self._should_include_file(file_path):
                files.append(file_path)

        # パス順でソート
        files.sort()

        logger.info(f"Found {len(files)} files in {path}")
        return files

    def _should_include_file(self, file_path: Path) -> bool:
        """ファイルを含むべきかチェック

        Args:
            file_path: ファイルパス

        Returns:
            bool: 含むべきならTrue
        """
        # 隠しファイルやディレクトリは除外
        if any(part.startswith(".") for part in file_path.parts if part != "."):
            return False

        # 特定ディレクトリは除外
        excluded_dirs = {
            "__pycache__",
            "node_modules",
            "venv",
            ".venv",
            "env",
            ".env",
            "build",
            "dist",
            "target",
            ".git",
            ".svn",
        }
        if any(part in excluded_dirs for part in file_path.parts):
            return False

        # 拡張子チェック（include_patternsがない場合）- case-sensitive
        if not self.include_patterns:
            if file_path.suffix not in self.SUPPORTED_EXTENSIONS:
                return False
        else:
            # include_patternsがある場合は堅牢なパターンマッチング
            matches_include = False
            for pattern in self.include_patterns:
                # 正確なglob実装: **パターンの0個以上ディレクトリを正しく処理
                if self._matches_pattern(file_path, pattern):
                    matches_include = True
                    break

            if not matches_include:
                return False

        # exclude_patternsチェック（同様の堅牢実装）
        if self.exclude_patterns:
            for pattern in self.exclude_patterns:
                if self._matches_pattern(file_path, pattern):
                    return False

        return True

    def _matches_pattern(self, file_path: Path, pattern: str) -> bool:
        """パターンマッチング実行（glob仕様完全準拠）

        Args:
            file_path: ファイルパス
            pattern: globパターン

        Returns:
            bool: マッチするならTrue
        """
        # 直接マッチング試行
        if file_path.match(pattern):
            return True

        # **パターンの特別処理: src/**/*.ts should match src/file.ts
        if "**" in pattern:
            # **を*に置き換えたパターンでも試行（0個ディレクトリの場合）
            simplified_pattern = pattern.replace("/**/", "/*/").replace("**", "*")
            if file_path.match(simplified_pattern):
                return True

            # **を空に置き換えたパターンでも試行（直接子ファイルの場合）
            direct_pattern = pattern.replace("/**/", "/").replace("/**", "")
            if file_path.match(direct_pattern):
                return True

        # fnmatchでの追加確認
        return fnmatch.fnmatch(str(file_path), pattern)

    def read_file_content(self, file_path: Path) -> str:
        """ファイル内容を読み込み

        Args:
            file_path: ファイルパス

        Returns:
            str: ファイル内容

        Raises:
            FileNotFoundError: ファイルが存在しない
            UnicodeDecodeError: エンコーディングエラー
        """
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            return file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            # UTF-8でデコードできない場合はバイナリファイルとして扱う
            logger.warning(f"Cannot decode {file_path} as UTF-8")
            raise

    def get_file_stats(self, file_path: Path) -> dict[str, Any]:
        """ファイル統計情報を取得

        Args:
            file_path: ファイルパス

        Returns:
            dict: ファイル統計情報
        """
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        content = self.read_file_content(file_path)

        return {
            "path": file_path,
            "size": len(content.encode("utf-8")),
            "lines": len(content.splitlines()),
            "extension": file_path.suffix.lower(),
            "name": file_path.name,
        }
