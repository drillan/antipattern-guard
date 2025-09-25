"""antipattern-guard core package."""

from .exceptions import (
    AntipatternGuardError,
    ConfigurationError,
    DirectoryCreationError,
    GitignoreUpdateError,
    InitializationError,
)

__all__ = [
    "AntipatternGuardError",
    "ConfigurationError",
    "DirectoryCreationError",
    "GitignoreUpdateError",
    "InitializationError",
]
