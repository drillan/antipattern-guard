"""カスタム例外定義（Fail Fast原則遵守）"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from antipattern_guard.core.models import AnalysisResult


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


# Analysis関連エラー
class AnalysisError(AntipatternGuardError):
    """分析エラーの基底クラス"""

    pass


class ClaudeAnalysisError(AnalysisError):
    """Claude分析関連エラー"""

    pass


class CriticalFieldMissing(AnalysisError):
    """必須フィールドが存在しない"""

    pass


class CriticalFieldInvalid(AnalysisError):
    """必須フィールドが無効"""

    pass


class LLMResponseError(AnalysisError):
    """LLM応答の解析エラー"""

    def __init__(self, message: str, rule_id: str, raw_response: str = ""):
        super().__init__(message)
        self.rule_id = rule_id
        self.raw_response = raw_response[:500]  # 先頭500文字のみ保存


class PartialAnalysisError(AnalysisError):
    """部分結果を含む分析エラー"""

    def __init__(self, message: str, partial_result: "AnalysisResult"):
        super().__init__(message)
        self.partial_result = partial_result
