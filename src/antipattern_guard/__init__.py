"""Antipattern Guard - AI時代のアンチパターン検出システム"""

import importlib.metadata
from pathlib import Path

try:
    __version__ = importlib.metadata.version("antipattern-guard")
except importlib.metadata.PackageNotFoundError:
    # 開発環境でパッケージが未インストールの場合、pyproject.tomlから直接取得
    # これは一次データソースからの取得であり、フォールバックではない
    try:
        import tomllib

        pyproject_path = Path(__file__).parent.parent.parent / "pyproject.toml"
        with open(pyproject_path, "rb") as f:
            pyproject_data = tomllib.load(f)
        __version__ = pyproject_data["project"]["version"]
    except (FileNotFoundError, KeyError, ImportError) as e:
        raise RuntimeError(
            f"バージョン情報の取得に失敗しました: {e}. "
            "開発環境ではpyproject.tomlが必要です。"
        )

__author__ = "antipattern-guard team"

__all__ = ["__version__", "__author__"]
