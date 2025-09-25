"""カスタム例外定義（Fail Fast原則遵守）"""


class AntipatternGuardError(Exception):
    """antipattern-guard基底例外クラス"""

    pass


class ConfigurationError(AntipatternGuardError):
    """設定関連エラー"""

    pass


class DirectoryCreationError(AntipatternGuardError):
    """ディレクトリ作成エラー"""

    pass


class GitignoreUpdateError(AntipatternGuardError):
    """.gitignore更新エラー"""

    pass


class InitializationError(AntipatternGuardError):
    """初期化プロセスエラー"""

    pass


class ValidationError(AntipatternGuardError):
    """バリデーションエラー"""

    pass


class FileWriteError(AntipatternGuardError):
    """ファイル書き込みエラー"""

    pass
