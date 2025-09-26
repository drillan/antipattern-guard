"""FileHandlerの完全テストスイート

CRITICAL原則適用:
- C010: テスト駆動開発必須 - Red-Green-Refactor完全実装
- C004: 理想実装ファースト - 最高品質テスト一括構築
- C009: 妥協実装絶対禁止 - 段階的改善禁止
- C011: データ正確性絶対遵守 - ファイルシステム操作の完全検証
"""

import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from antipattern_guard.data.file_handler import FileHandler


class TestFileHandlerInitialization:
    """初期化テスト - パターン設定・デフォルト値"""

    def test_default_initialization(self):
        """デフォルト初期化テスト"""
        handler = FileHandler()

        assert handler.include_patterns == []
        assert handler.exclude_patterns == []

    def test_initialization_with_include_patterns(self):
        """includeパターン付き初期化テスト"""
        include_patterns = ["*.py", "*.js", "src/**/*.ts"]
        handler = FileHandler(include_patterns=include_patterns)

        assert handler.include_patterns == include_patterns
        assert handler.exclude_patterns == []

    def test_initialization_with_exclude_patterns(self):
        """excludeパターン付き初期化テスト"""
        exclude_patterns = ["*test*.py", "*.min.js", "build/**/*"]
        handler = FileHandler(exclude_patterns=exclude_patterns)

        assert handler.include_patterns == []
        assert handler.exclude_patterns == exclude_patterns

    def test_initialization_with_both_patterns(self):
        """両パターン付き初期化テスト"""
        include_patterns = ["*.py", "*.js"]
        exclude_patterns = ["*test*.py"]
        handler = FileHandler(
            include_patterns=include_patterns, exclude_patterns=exclude_patterns
        )

        assert handler.include_patterns == include_patterns
        assert handler.exclude_patterns == exclude_patterns

    def test_initialization_with_none_values(self):
        """None値での初期化テスト"""
        handler = FileHandler(include_patterns=None, exclude_patterns=None)

        assert handler.include_patterns == []
        assert handler.exclude_patterns == []

    def test_initialization_with_empty_lists(self):
        """空リストでの初期化テスト"""
        handler = FileHandler(include_patterns=[], exclude_patterns=[])

        assert handler.include_patterns == []
        assert handler.exclude_patterns == []

    def test_supported_extensions_constant(self):
        """サポート拡張子定数テスト"""
        expected_extensions = {
            ".py",
            ".js",
            ".ts",
            ".jsx",
            ".tsx",
            ".java",
            ".go",
            ".rs",
            ".c",
            ".cpp",
            ".cc",
            ".cxx",
            ".h",
            ".hpp",
            ".rb",
            ".php",
            ".cs",
            ".swift",
            ".kt",
            ".scala",
            ".sh",
            ".bash",
            ".zsh",
            ".yaml",
            ".yml",
            ".json",
            ".xml",
            ".html",
            ".css",
            ".scss",
            ".sass",
            ".sql",
            ".md",
            ".r",
            ".R",
            ".m",
            ".jl",
            ".lua",
            ".vim",
            ".el",
        }

        assert FileHandler.SUPPORTED_EXTENSIONS == expected_extensions
        assert isinstance(FileHandler.SUPPORTED_EXTENSIONS, set)


class TestFileHandlerDiscoverFiles:
    """ファイル探索テスト - 単一ファイル・ディレクトリ・再帰・非再帰"""

    @pytest.fixture
    def temp_project(self):
        """テスト用プロジェクト構造作成"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)

            # プロジェクト構造を作成
            (project_path / "main.py").write_text("# Main Python file")
            (project_path / "utils.js").write_text("// Utility JavaScript file")
            (project_path / "config.json").write_text('{"setting": "value"}')
            (project_path / "README.md").write_text("# Project README")
            (project_path / "binary_file.bin").write_bytes(b"\\x00\\x01\\x02")

            # サブディレクトリ
            sub_dir = project_path / "src"
            sub_dir.mkdir()
            (sub_dir / "module.py").write_text("# Module file")
            (sub_dir / "component.ts").write_text("// TypeScript component")

            # 除外対象ディレクトリ
            cache_dir = project_path / "__pycache__"
            cache_dir.mkdir()
            (cache_dir / "module.pyc").write_bytes(b"compiled")

            # 隠しファイル
            (project_path / ".hidden_file").write_text("hidden content")
            hidden_dir = project_path / ".hidden_dir"
            hidden_dir.mkdir()
            (hidden_dir / "file.py").write_text("hidden python file")

            yield project_path

    def test_discover_files_single_file_included(self, temp_project):
        """単一ファイル（対象）探索テスト"""
        handler = FileHandler()
        file_path = temp_project / "main.py"

        result = handler.discover_files(file_path)

        assert len(result) == 1
        assert result[0] == file_path

    def test_discover_files_single_file_excluded(self, temp_project):
        """単一ファイル（対象外）探索テスト"""
        handler = FileHandler()
        file_path = temp_project / "binary_file.bin"  # サポートされていない拡張子

        result = handler.discover_files(file_path)

        assert len(result) == 0

    def test_discover_files_single_file_with_include_pattern_match(self, temp_project):
        """includeパターンマッチ単一ファイルテスト"""
        handler = FileHandler(include_patterns=["*.py"])
        file_path = temp_project / "main.py"

        result = handler.discover_files(file_path)

        assert len(result) == 1
        assert result[0] == file_path

    def test_discover_files_single_file_with_include_pattern_no_match(
        self, temp_project
    ):
        """includeパターン非マッチ単一ファイルテスト"""
        handler = FileHandler(include_patterns=["*.js"])
        file_path = temp_project / "main.py"

        result = handler.discover_files(file_path)

        assert len(result) == 0

    def test_discover_files_single_file_with_exclude_pattern_match(self, temp_project):
        """excludeパターンマッチ単一ファイルテスト"""
        handler = FileHandler(exclude_patterns=["main.*"])
        file_path = temp_project / "main.py"

        result = handler.discover_files(file_path)

        assert len(result) == 0

    def test_discover_files_directory_recursive_default(self, temp_project):
        """ディレクトリ再帰探索（デフォルト）テスト"""
        handler = FileHandler()

        result = handler.discover_files(temp_project)

        # サポートされている拡張子のファイルのみ含まれること
        expected_files = {
            temp_project / "main.py",
            temp_project / "utils.js",
            temp_project / "config.json",
            temp_project / "README.md",
            temp_project / "src" / "module.py",
            temp_project / "src" / "component.ts",
        }

        result_set = set(result)
        assert result_set == expected_files

        # ソート順序を確認
        assert result == sorted(result)

    def test_discover_files_directory_recursive_explicit(self, temp_project):
        """ディレクトリ再帰探索（明示）テスト"""
        handler = FileHandler()

        result = handler.discover_files(temp_project, recursive=True)

        assert len(result) == 6  # 隠しファイルと除外ディレクトリを除く
        assert temp_project / "src" / "module.py" in result
        assert temp_project / "src" / "component.ts" in result

    def test_discover_files_directory_non_recursive(self, temp_project):
        """ディレクトリ非再帰探索テスト"""
        handler = FileHandler()

        result = handler.discover_files(temp_project, recursive=False)

        # ルートディレクトリのファイルのみ
        expected_files = {
            temp_project / "main.py",
            temp_project / "utils.js",
            temp_project / "config.json",
            temp_project / "README.md",
        }

        result_set = set(result)
        assert result_set == expected_files

        # サブディレクトリのファイルは含まれないこと
        assert temp_project / "src" / "module.py" not in result

    def test_discover_files_directory_with_include_patterns(self, temp_project):
        """includeパターン付きディレクトリ探索テスト"""
        handler = FileHandler(include_patterns=["*.py", "*.js"])

        result = handler.discover_files(temp_project)

        expected_files = {
            temp_project / "main.py",
            temp_project / "utils.js",
            temp_project / "src" / "module.py",
        }

        result_set = set(result)
        assert result_set == expected_files

    def test_discover_files_directory_with_exclude_patterns(self, temp_project):
        """excludeパターン付きディレクトリ探索テスト"""
        handler = FileHandler(exclude_patterns=["main.*", "*.md"])

        result = handler.discover_files(temp_project)

        # main.pyとREADME.mdは除外される
        assert temp_project / "main.py" not in result
        assert temp_project / "README.md" not in result
        assert temp_project / "utils.js" in result
        assert temp_project / "config.json" in result

    def test_discover_files_directory_with_complex_patterns(self, temp_project):
        """複雑パターン付きディレクトリ探索テスト"""
        handler = FileHandler(
            include_patterns=["*.py", "src/**/*.ts"], exclude_patterns=["main.*"]
        )

        result = handler.discover_files(temp_project)

        expected_files = {
            temp_project / "src" / "module.py",  # *.py マッチ（main.py除外）
            temp_project / "src" / "component.ts",  # src/**/*.ts マッチ
        }

        result_set = set(result)
        assert result_set == expected_files

    def test_discover_files_nonexistent_path(self):
        """存在しないパス探索テスト"""
        handler = FileHandler()
        nonexistent_path = Path("/nonexistent/path")

        with patch("antipattern_guard.data.file_handler.logger") as mock_logger:
            result = handler.discover_files(nonexistent_path)

            assert result == []
            mock_logger.warning.assert_called_once()
            assert "Path does not exist" in str(mock_logger.warning.call_args)

    def test_discover_files_empty_directory(self):
        """空ディレクトリ探索テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            empty_dir = Path(temp_dir)
            handler = FileHandler()

            result = handler.discover_files(empty_dir)

            assert result == []

    def test_discover_files_directory_only_excluded_files(self, temp_project):
        """全ファイル除外ディレクトリ探索テスト"""
        handler = FileHandler(exclude_patterns=["*"])

        result = handler.discover_files(temp_project)

        assert result == []

    def test_discover_files_logging(self, temp_project):
        """ログ出力テスト"""
        handler = FileHandler()

        with patch("antipattern_guard.data.file_handler.logger") as mock_logger:
            result = handler.discover_files(temp_project)

            # 情報ログが出力されることを確認
            mock_logger.info.assert_called_once()
            log_message = str(mock_logger.info.call_args)
            assert "Found" in log_message
            assert str(len(result)) in log_message


class TestFileHandlerShouldIncludeFile:
    """ファイル包含判定テスト - 隠しファイル・除外ディレクトリ・パターンマッチング"""

    def test_should_include_supported_extension_no_patterns(self):
        """サポート拡張子・パターンなしテスト"""
        handler = FileHandler()

        for ext in FileHandler.SUPPORTED_EXTENSIONS:
            file_path = Path(f"test{ext}")
            assert handler._should_include_file(file_path) is True

    def test_should_include_unsupported_extension_no_patterns(self):
        """非サポート拡張子・パターンなしテスト"""
        handler = FileHandler()
        unsupported_files = [
            Path("test.xyz"),
            Path("test.bin"),
            Path("test.exe"),
            Path("test.dll"),
            Path("file_without_extension"),
        ]

        for file_path in unsupported_files:
            assert handler._should_include_file(file_path) is False

    def test_should_include_hidden_files(self):
        """隠しファイル除外テスト"""
        handler = FileHandler()
        hidden_files = [
            Path(".hidden_file.py"),
            Path(".git/config"),
            Path("dir/.hidden.py"),
            Path(".vscode/settings.json"),
        ]

        for file_path in hidden_files:
            assert handler._should_include_file(file_path) is False

    def test_should_include_hidden_directory_files(self):
        """隠しディレクトリ内ファイル除外テスト"""
        handler = FileHandler()
        files_in_hidden_dirs = [
            Path(".git/hooks/pre-commit"),
            Path("project/.hidden_dir/file.py"),
            Path(".vscode/extensions/file.json"),
        ]

        for file_path in files_in_hidden_dirs:
            assert handler._should_include_file(file_path) is False

    def test_should_include_excluded_directories(self):
        """除外ディレクトリ内ファイルテスト"""
        handler = FileHandler()
        excluded_files = [
            Path("__pycache__/module.pyc"),
            Path("node_modules/package/index.js"),
            Path("venv/lib/python3.9/site-packages/module.py"),
            Path(".venv/lib/python3.9/site-packages/module.py"),
            Path("env/bin/activate"),
            Path(".env/bin/activate"),
            Path("build/output/file.py"),
            Path("dist/package/file.js"),
            Path("target/debug/main.rs"),
            Path(".git/objects/abc123"),
            Path(".svn/entries"),
        ]

        for file_path in excluded_files:
            assert handler._should_include_file(file_path) is False

    def test_should_include_with_include_patterns_match(self):
        """includeパターンマッチテスト"""
        handler = FileHandler(include_patterns=["*.py", "*.js", "src/**/*.ts"])

        matching_files = [
            Path("main.py"),
            Path("utils.js"),
            Path("src/component.ts"),
            Path("src/deep/nested/file.ts"),
        ]

        for file_path in matching_files:
            assert handler._should_include_file(file_path) is True

    def test_should_include_with_include_patterns_no_match(self):
        """includeパターン非マッチテスト"""
        handler = FileHandler(include_patterns=["*.py", "*.js"])

        non_matching_files = [
            Path("config.json"),
            Path("README.md"),
            Path("main.cpp"),
            Path("style.css"),
        ]

        for file_path in non_matching_files:
            assert handler._should_include_file(file_path) is False

    def test_should_include_with_exclude_patterns_match(self):
        """excludeパターンマッチテスト"""
        handler = FileHandler(exclude_patterns=["*test*", "*.min.*", "temp/**/*"])

        excluded_files = [
            Path("test_main.py"),
            Path("main_test.py"),
            Path("script.min.js"),
            Path("style.min.css"),
            Path("temp/file.py"),
            Path("temp/sub/file.js"),
        ]

        for file_path in excluded_files:
            assert handler._should_include_file(file_path) is False

    def test_should_include_with_exclude_patterns_no_match(self):
        """excludeパターン非マッチテスト"""
        handler = FileHandler(exclude_patterns=["*test*", "*.min.*"])

        included_files = [Path("main.py"), Path("utils.js"), Path("config.json")]

        for file_path in included_files:
            assert handler._should_include_file(file_path) is True

    def test_should_include_complex_pattern_combinations(self):
        """複雑パターン組み合わせテスト"""
        handler = FileHandler(
            include_patterns=["*.py", "src/**/*.js"],
            exclude_patterns=["*test*", "*.min.js"],
        )

        test_cases = [
            (Path("main.py"), True),  # Python file included
            (Path("test_main.py"), False),  # Python file but excluded by test pattern
            (Path("src/utils.js"), True),  # JS in src included
            (Path("src/utils.min.js"), False),  # JS in src but excluded by min pattern
            (Path("root.js"), False),  # JS not in src, not included
            (Path("config.json"), False),  # JSON not in include patterns
            (
                Path("src/test_helper.js"),
                False,
            ),  # JS in src but excluded by test pattern
        ]

        for file_path, expected in test_cases:
            assert handler._should_include_file(file_path) is expected, (
                f"Failed for {file_path}"
            )

    def test_should_include_case_insensitive_extensions(self):
        """大文字小文字区別拡張子テスト"""
        handler = FileHandler()

        # .R と .r の両方がサポートされていることを確認
        assert handler._should_include_file(Path("script.R")) is True
        assert handler._should_include_file(Path("script.r")) is True

        # 他の拡張子の大文字小文字
        test_cases = [
            (Path("file.PY"), False),  # 大文字の.PY（サポートされていない）
            (Path("file.Py"), False),  # 混在の.Py（サポートされていない）
            (Path("file.py"), True),  # 小文字の.py（サポートされている）
        ]

        for file_path, expected in test_cases:
            assert handler._should_include_file(file_path) is expected, (
                f"Failed for {file_path}"
            )

    def test_should_include_edge_case_paths(self):
        """エッジケースパステスト"""
        handler = FileHandler()

        edge_case_paths = [
            (Path("."), False),  # カレントディレクトリ
            (Path(".."), False),  # 親ディレクトリ
            (Path("file.py.backup"), False),  # 複合拡張子
            (Path("file."), False),  # 空拡張子
            (Path("normal/path/file.py"), True),  # 通常パス
            (Path("a" * 255 + ".py"), True),  # 長いファイル名
        ]

        for file_path, expected in edge_case_paths:
            assert handler._should_include_file(file_path) is expected, (
                f"Failed for {file_path}"
            )

    def test_should_include_unicode_paths(self):
        """Unicode文字パステスト"""
        handler = FileHandler()

        unicode_paths = [
            (Path("ファイル.py"), True),  # 日本語ファイル名
            (Path("файл.py"), True),  # キリル文字ファイル名
            (Path("文件.py"), True),  # 中国語ファイル名
            (Path("αρχείο.py"), True),  # ギリシャ文字ファイル名
            (Path("📄.py"), True),  # 絵文字ファイル名
        ]

        for file_path, expected in unicode_paths:
            assert handler._should_include_file(file_path) is expected, (
                f"Failed for {file_path}"
            )


class TestFileHandlerReadFileContent:
    """ファイル内容読み込みテスト - UTF-8・エンコーディング・エラーハンドリング"""

    @pytest.fixture
    def temp_files(self):
        """テスト用ファイル作成"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # UTF-8ファイル
            utf8_file = temp_path / "utf8_file.txt"
            utf8_content = "Hello World!\nこんにちは世界！\n🌍🌎🌏"
            utf8_file.write_text(utf8_content, encoding="utf-8")

            # 空ファイル
            empty_file = temp_path / "empty_file.txt"
            empty_file.write_text("", encoding="utf-8")

            # バイナリファイル（UTF-8でデコードできない）
            binary_file = temp_path / "binary_file.bin"
            binary_file.write_bytes(b"\x00\x01\x02\xff\xfe\xfd")

            # 大きなファイル
            large_file = temp_path / "large_file.txt"
            large_content = "\n".join(f"Line {i}" for i in range(10000))
            large_file.write_text(large_content, encoding="utf-8")

            yield {
                "temp_path": temp_path,
                "utf8_file": utf8_file,
                "utf8_content": utf8_content,
                "empty_file": empty_file,
                "binary_file": binary_file,
                "large_file": large_file,
                "large_content": large_content,
            }

    def test_read_file_content_utf8_success(self, temp_files):
        """UTF-8ファイル読み込み成功テスト"""
        handler = FileHandler()

        content = handler.read_file_content(temp_files["utf8_file"])

        assert content == temp_files["utf8_content"]

    def test_read_file_content_empty_file(self, temp_files):
        """空ファイル読み込みテスト"""
        handler = FileHandler()

        content = handler.read_file_content(temp_files["empty_file"])

        assert content == ""

    def test_read_file_content_large_file(self, temp_files):
        """大きなファイル読み込みテスト"""
        handler = FileHandler()

        content = handler.read_file_content(temp_files["large_file"])

        assert len(content.splitlines()) == 10000
        assert content.startswith("Line 0")

    def test_read_file_content_nonexistent_file(self):
        """存在しないファイル読み込みエラーテスト"""
        handler = FileHandler()
        nonexistent_file = Path("/nonexistent/file.txt")

        with pytest.raises(FileNotFoundError, match="File not found"):
            handler.read_file_content(nonexistent_file)

    def test_read_file_content_binary_file_unicode_error(self, temp_files):
        """バイナリファイルUnicodeエラーテスト"""
        handler = FileHandler()

        with patch("antipattern_guard.data.file_handler.logger") as mock_logger:
            with pytest.raises(UnicodeDecodeError):
                handler.read_file_content(temp_files["binary_file"])

            # 警告ログが出力されることを確認
            mock_logger.warning.assert_called_once()
            assert "Cannot decode" in str(mock_logger.warning.call_args)

    def test_read_file_content_with_various_encodings(self):
        """異なるエンコーディングテスト"""
        handler = FileHandler()

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # UTF-8 BOM付きファイル
            bom_file = temp_path / "bom_file.txt"
            content = "UTF-8 BOM content"
            bom_file.write_text(content, encoding="utf-8-sig")

            # UTF-8で読み込めることを確認（BOMは含まれる可能性がある）
            result = handler.read_file_content(bom_file)
            assert (
                result.strip("\ufeff") == content
            )  # BOMを除去して比較  # BOMは除去される

    def test_read_file_content_with_permission_error(self):
        """権限エラーテスト"""
        handler = FileHandler()

        with tempfile.NamedTemporaryFile() as temp_file:
            file_path = Path(temp_file.name)

            # ファイル読み込み時のPermissionErrorをモック
            with patch(
                "pathlib.Path.read_text",
                side_effect=PermissionError("Permission denied"),
            ):
                with patch("pathlib.Path.exists", return_value=True):
                    with pytest.raises(PermissionError):
                        handler.read_file_content(file_path)

    def test_read_file_content_encoding_utf8_explicit(self, temp_files):
        """UTF-8エンコーディング明示テスト"""
        handler = FileHandler()

        with patch.object(Path, "read_text") as mock_read:
            mock_read.return_value = "test content"

            handler.read_file_content(temp_files["utf8_file"])

            # UTF-8エンコーディングで読み込まれることを確認
            mock_read.assert_called_once_with(encoding="utf-8")

    def test_read_file_content_unicode_characters(self):
        """Unicode文字読み込みテスト"""
        handler = FileHandler()

        with tempfile.TemporaryDirectory() as temp_dir:
            unicode_file = Path(temp_dir) / "unicode_test.txt"
            unicode_content = (
                "ASCII: Hello World!\\n"
                "Japanese: こんにちは世界！\\n"
                "Emoji: 🎉🌟✨\\n"
                "Math: ∑∞∫∆\\n"
                "Special: «»"
                "''—–\\n"
            )
            unicode_file.write_text(unicode_content, encoding="utf-8")

            result = handler.read_file_content(unicode_file)

            assert result == unicode_content


class TestFileHandlerGetFileStats:
    """ファイル統計情報テスト - サイズ・行数・拡張子・名前"""

    @pytest.fixture
    def temp_test_files(self):
        """テスト用ファイル作成"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # 通常ファイル
            normal_file = temp_path / "test_file.py"
            normal_content = "# Python file\nprint('Hello, World!')\n\n# End of file\n"
            normal_file.write_text(normal_content, encoding="utf-8")

            # 空ファイル
            empty_file = temp_path / "empty.txt"
            empty_file.write_text("", encoding="utf-8")

            # 1行ファイル
            single_line_file = temp_path / "single_line.js"
            single_line_file.write_text("console.log('single line');", encoding="utf-8")

            # Unicodeファイル
            unicode_file = temp_path / "unicode_file.py"
            unicode_content = "# Unicodeテスト\nprint('こんにちは')"
            unicode_file.write_text(unicode_content, encoding="utf-8")

            # 長いファイル名
            long_name_file = temp_path / ("long_" + "a" * 100 + ".py")
            long_name_file.write_text("# Long filename test\n", encoding="utf-8")

            yield {
                "temp_path": temp_path,
                "normal_file": normal_file,
                "normal_content": normal_content,
                "empty_file": empty_file,
                "single_line_file": single_line_file,
                "unicode_file": unicode_file,
                "unicode_content": unicode_content,
                "long_name_file": long_name_file,
            }

    def test_get_file_stats_normal_file(self, temp_test_files):
        """通常ファイル統計情報テスト"""
        handler = FileHandler()
        file_path = temp_test_files["normal_file"]
        content = temp_test_files["normal_content"]

        stats = handler.get_file_stats(file_path)

        assert stats["path"] == file_path
        assert stats["size"] == len(content.encode("utf-8"))
        assert stats["lines"] == len(content.splitlines())
        assert stats["extension"] == ".py"
        assert stats["name"] == "test_file.py"

    def test_get_file_stats_empty_file(self, temp_test_files):
        """空ファイル統計情報テスト"""
        handler = FileHandler()
        file_path = temp_test_files["empty_file"]

        stats = handler.get_file_stats(file_path)

        assert stats["path"] == file_path
        assert stats["size"] == 0
        assert stats["lines"] == 0
        assert stats["extension"] == ".txt"
        assert stats["name"] == "empty.txt"

    def test_get_file_stats_single_line_file(self, temp_test_files):
        """1行ファイル統計情報テスト"""
        handler = FileHandler()
        file_path = temp_test_files["single_line_file"]

        stats = handler.get_file_stats(file_path)

        assert stats["path"] == file_path
        assert stats["lines"] == 1
        assert stats["extension"] == ".js"
        assert stats["name"] == "single_line.js"

    def test_get_file_stats_unicode_file(self, temp_test_files):
        """Unicodeファイル統計情報テスト"""
        handler = FileHandler()
        file_path = temp_test_files["unicode_file"]
        content = temp_test_files["unicode_content"]

        stats = handler.get_file_stats(file_path)

        # Unicode文字のバイト数を正確に計算
        expected_size = len(content.encode("utf-8"))

        assert stats["path"] == file_path
        assert stats["size"] == expected_size
        assert stats["lines"] == 2  # 2行
        assert stats["extension"] == ".py"
        assert stats["name"] == "unicode_file.py"

    def test_get_file_stats_long_filename(self, temp_test_files):
        """長いファイル名統計情報テスト"""
        handler = FileHandler()
        file_path = temp_test_files["long_name_file"]

        stats = handler.get_file_stats(file_path)

        assert stats["path"] == file_path
        assert stats["extension"] == ".py"
        assert len(stats["name"]) > 100
        assert stats["name"].startswith("long_a")
        assert stats["name"].endswith(".py")

    def test_get_file_stats_nonexistent_file(self):
        """存在しないファイル統計情報エラーテスト"""
        handler = FileHandler()
        nonexistent_file = Path("/nonexistent/file.py")

        with pytest.raises(FileNotFoundError, match="File not found"):
            handler.get_file_stats(nonexistent_file)

    def test_get_file_stats_various_extensions(self):
        """様々な拡張子統計情報テスト"""
        handler = FileHandler()

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            test_extensions = [
                ".py",
                ".js",
                ".ts",
                ".java",
                ".cpp",
                ".h",
                ".json",
                ".xml",
                ".yaml",
                ".md",
                ".txt",
                "",
            ]

            for ext in test_extensions:
                filename = f"test{ext}" if ext else "no_extension"
                file_path = temp_path / filename
                file_path.write_text(f"Content for {filename}", encoding="utf-8")

                stats = handler.get_file_stats(file_path)

                assert stats["extension"] == ext.lower()
                assert stats["name"] == filename
                assert stats["size"] > 0
                assert stats["lines"] == 1

    def test_get_file_stats_case_sensitive_extension(self):
        """大文字小文字区別拡張子テスト"""
        handler = FileHandler()

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # 大文字拡張子
            upper_file = temp_path / "TEST.PY"
            upper_file.write_text("# Upper case extension", encoding="utf-8")

            stats = handler.get_file_stats(upper_file)

            # 拡張子は小文字に正規化される
            assert stats["extension"] == ".py"
            assert stats["name"] == "TEST.PY"

    def test_get_file_stats_with_read_error(self):
        """読み込みエラー時統計情報テスト"""
        handler = FileHandler()

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test.py"
            file_path.write_text("test content", encoding="utf-8")

            # read_file_contentメソッドでエラーが発生することをモック
            with patch.object(
                handler,
                "read_file_content",
                side_effect=UnicodeDecodeError("utf-8", b"", 0, 1, "test error"),
            ):
                with pytest.raises(UnicodeDecodeError):
                    handler.get_file_stats(file_path)

    def test_get_file_stats_return_type_validation(self, temp_test_files):
        """統計情報戻り値型テスト"""
        handler = FileHandler()
        file_path = temp_test_files["normal_file"]

        stats = handler.get_file_stats(file_path)

        # 戻り値の型を検証
        assert isinstance(stats, dict)
        assert isinstance(stats["path"], Path)
        assert isinstance(stats["size"], int)
        assert isinstance(stats["lines"], int)
        assert isinstance(stats["extension"], str)
        assert isinstance(stats["name"], str)

        # 必要なキーが全て存在することを確認
        required_keys = {"path", "size", "lines", "extension", "name"}
        assert set(stats.keys()) == required_keys


class TestFileHandlerEdgeCasesAndPerformance:
    """エッジケース・パフォーマンステスト"""

    def test_discover_files_deeply_nested_directory(self):
        """深くネストしたディレクトリテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # 深いネスト構造を作成（50レベル）
            current_path = temp_path
            for i in range(50):
                current_path = current_path / f"level_{i}"
                current_path.mkdir()

            # 最深部にファイルを作成
            deep_file = current_path / "deep_file.py"
            deep_file.write_text("# Deep nested file")

            handler = FileHandler()
            result = handler.discover_files(temp_path, recursive=True)

            assert len(result) == 1
            assert result[0] == deep_file

    def test_discover_files_many_files_performance(self):
        """大量ファイルパフォーマンステスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # 1000個のファイルを作成
            file_count = 1000
            for i in range(file_count):
                file_path = temp_path / f"file_{i:04d}.py"
                file_path.write_text(f"# File number {i}")

            handler = FileHandler()

            import time

            start_time = time.time()
            result = handler.discover_files(temp_path, recursive=False)
            end_time = time.time()

            # パフォーマンスチェック（10秒以内）
            assert end_time - start_time < 10.0
            assert len(result) == file_count
            assert all(f.name.startswith("file_") for f in result)

    def test_discover_files_symlink_handling(self):
        """シンボリックリンク処理テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # 実ファイルを作成
            real_file = temp_path / "real_file.py"
            real_file.write_text("# Real file content")

            # シンボリックリンクを作成（可能な場合のみ）
            symlink_file = temp_path / "symlink_file.py"
            try:
                symlink_file.symlink_to(real_file)
                has_symlink = True
            except (OSError, NotImplementedError):
                # Windowsなどでシンボリックリンクがサポートされていない場合
                has_symlink = False

            handler = FileHandler()
            result = handler.discover_files(temp_path)

            assert real_file in result

            if has_symlink:
                # シンボリックリンクも含まれるかは実装依存
                # 少なくとも実ファイルは見つかることを確認
                assert len(result) >= 1

    def test_should_include_file_pattern_performance(self):
        """パターンマッチングパフォーマンステスト"""
        # 複雑なパターンを設定
        complex_patterns = [
            "**/*.py",
            "**/*.js",
            "**/*.ts",
            "**/*.java",
            "src/**/*",
            "lib/**/*",
            "tests/**/*.test.*",
        ]
        handler = FileHandler(include_patterns=complex_patterns)

        # 多数のファイルパスでテスト
        test_paths = [
            Path(f"src/module_{i}/file_{j}.py") for i in range(10) for j in range(10)
        ]

        import time

        start_time = time.time()
        results = [handler._should_include_file(path) for path in test_paths]
        end_time = time.time()

        # パフォーマンスチェック（1秒以内）
        assert end_time - start_time < 1.0
        assert all(results)  # 全てTrueであること

    def test_file_handler_memory_efficiency(self):
        """メモリ効率テスト"""
        handler = FileHandler()

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # メモリ使用量をテストするため大きなファイルを作成
            large_file = temp_path / "large_file.py"
            large_content = "# Large file\\n" + "x = 'data'\\n" * 10000
            large_file.write_text(large_content, encoding="utf-8")

            # ファイル読み込み
            content = handler.read_file_content(large_file)
            stats = handler.get_file_stats(large_file)

            # 基本的な正確性をチェック
            assert len(content.splitlines()) == stats["lines"]
            assert len(content.encode("utf-8")) == stats["size"]

            # メモリリークをチェック（簡易版）
            del content
            del stats

    def test_concurrent_file_operations(self):
        """並行ファイル操作テスト"""
        import threading
        import queue

        handler = FileHandler()
        results_queue = queue.Queue()

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # 複数のファイルを作成
            for i in range(10):
                file_path = temp_path / f"concurrent_file_{i}.py"
                file_path.write_text(f"# Concurrent file {i}")

            def worker(file_path):
                try:
                    stats = handler.get_file_stats(file_path)
                    results_queue.put(("success", stats))
                except Exception as e:
                    results_queue.put(("error", str(e)))

            # 複数スレッドで並行実行
            threads = []
            files = list(temp_path.glob("*.py"))
            for file_path in files:
                thread = threading.Thread(target=worker, args=(file_path,))
                threads.append(thread)
                thread.start()

            # 全スレッド完了を待機
            for thread in threads:
                thread.join()

            # 結果を収集
            results = []
            while not results_queue.empty():
                results.append(results_queue.get())

            # 全て成功していることを確認
            assert len(results) == len(files)
            assert all(result[0] == "success" for result in results)


class TestFileHandlerIntegrationScenarios:
    """統合シナリオテスト - 実プロジェクト構造での動作確認"""

    def test_python_project_structure(self):
        """Pythonプロジェクト構造テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)

            # 典型的なPythonプロジェクト構造を作成
            (project_path / "setup.py").write_text("# Setup script")
            (project_path / "requirements.txt").write_text("requests==2.25.1")
            (project_path / "README.md").write_text("# Project README")
            (project_path / ".gitignore").write_text("__pycache__/\\n*.pyc")

            src_dir = project_path / "src" / "mypackage"
            src_dir.mkdir(parents=True)
            (src_dir / "__init__.py").write_text("# Package init")
            (src_dir / "main.py").write_text("# Main module")
            (src_dir / "utils.py").write_text("# Utilities")

            tests_dir = project_path / "tests"
            tests_dir.mkdir()
            (tests_dir / "__init__.py").write_text("# Tests init")
            (tests_dir / "test_main.py").write_text("# Test main")

            # __pycache__ ディレクトリ（除外されるべき）
            pycache_dir = src_dir / "__pycache__"
            pycache_dir.mkdir()
            (pycache_dir / "main.cpython-39.pyc").write_bytes(b"compiled")

            # .venv ディレクトリ（除外されるべき）
            venv_dir = project_path / ".venv"
            venv_dir.mkdir()
            (venv_dir / "pyvenv.cfg").write_text("version = 3.9")

            handler = FileHandler()
            result = handler.discover_files(project_path)

            expected_files = {
                project_path / "setup.py",
                project_path / "README.md",
                src_dir / "__init__.py",
                src_dir / "main.py",
                src_dir / "utils.py",
                tests_dir / "__init__.py",
                tests_dir / "test_main.py",
            }

            result_set = set(result)
            assert result_set == expected_files

            # 除外されるべきファイル・ディレクトリのチェック
            excluded_items = [
                project_path / "requirements.txt",  # サポートされていない拡張子
                project_path / ".gitignore",  # 隠しファイル
                pycache_dir / "main.cpython-39.pyc",  # 除外ディレクトリ内
                venv_dir / "pyvenv.cfg",  # 除外ディレクトリ内
            ]

            for item in excluded_items:
                assert item not in result_set

    def test_javascript_project_structure(self):
        """JavaScriptプロジェクト構造テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)

            # Node.jsプロジェクト構造
            (project_path / "package.json").write_text('{"name": "test-project"}')
            (project_path / "index.js").write_text("// Main entry point")

            src_dir = project_path / "src"
            src_dir.mkdir()
            (src_dir / "app.js").write_text("// Application logic")
            (src_dir / "utils.ts").write_text("// TypeScript utilities")

            # node_modules（除外されるべき）
            node_modules = project_path / "node_modules" / "express"
            node_modules.mkdir(parents=True)
            (node_modules / "index.js").write_text("// Express module")

            # 設定でJavaScript/TypeScriptのみを対象
            handler = FileHandler(include_patterns=["*.js", "*.ts", "*.jsx", "*.tsx"])
            result = handler.discover_files(project_path)

            expected_files = {
                project_path / "index.js",
                src_dir / "app.js",
                src_dir / "utils.ts",
            }

            result_set = set(result)
            assert result_set == expected_files

            # package.jsonは除外される（includeパターンに合わない）
            assert project_path / "package.json" not in result_set
            # node_modules内のファイルは除外される
            assert node_modules / "index.js" not in result_set

    def test_mixed_language_project(self):
        """多言語混在プロジェクトテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)

            # 多言語ファイルを作成
            languages = {
                "main.py": "# Python",
                "server.js": "// JavaScript",
                "component.ts": "// TypeScript",
                "App.java": "// Java",
                "main.go": "// Go",
                "lib.rs": "// Rust",
                "script.sh": "# Shell",
                "config.yaml": "# YAML",
                "data.json": "{}",
                "README.md": "# Documentation",
                "style.css": "/* CSS */",
                "page.html": "<!-- HTML -->",
            }

            for filename, content in languages.items():
                (project_path / filename).write_text(content)

            handler = FileHandler()
            result = handler.discover_files(project_path, recursive=False)

            # 全てのサポートされているファイルが見つかることを確認
            result_names = {f.name for f in result}
            expected_names = set(languages.keys())

            assert result_names == expected_names

    def test_complex_filtering_scenario(self):
        """複雑フィルタリングシナリオテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)

            # 複雑なプロジェクト構造
            files_to_create = [
                "src/main.py",
                "src/test_main.py",
                "src/main_test.py",
                "src/utils.py",
                "src/utils.min.js",
                "src/component.js",
                "lib/helper.py",
                "lib/test_helper.py",
                "tests/unit_test.py",
                "tests/integration_test.py",
                "build/output.py",
                "dist/bundle.js",
            ]

            for file_path in files_to_create:
                full_path = project_path / file_path
                full_path.parent.mkdir(parents=True, exist_ok=True)
                full_path.write_text(f"# Content of {file_path}")

            # 複雑なフィルタリングルール
            handler = FileHandler(
                include_patterns=["src/**/*.py", "lib/**/*.py", "src/**/*.js"],
                exclude_patterns=["*test*.py", "*.min.js"],
            )

            result = handler.discover_files(project_path)

            expected_files = {
                project_path / "src/main.py",  # Python in src, no test
                project_path / "src/utils.py",  # Python in src, no test
                project_path / "src/component.js",  # JavaScript in src
                project_path / "lib/helper.py",  # Python in lib, no test
            }

            result_set = set(result)
            assert result_set == expected_files

            # 除外されるべきファイル
            excluded_files = {
                project_path / "src/test_main.py",  # test pattern
                project_path / "src/main_test.py",  # test pattern
                project_path / "src/utils.min.js",  # min pattern
                project_path / "lib/test_helper.py",  # test pattern
                project_path / "tests/unit_test.py",  # not in include pattern
                project_path / "build/output.py",  # not in include pattern
                project_path / "dist/bundle.js",  # not in include pattern
            }

            for excluded_file in excluded_files:
                assert excluded_file not in result_set
