"""
Legacy Authentication System

This module demonstrates legacy code maintenance antipatterns:
- Multiple implementations of the same functionality (old vs new)
- Deprecated methods that are still available and used
- Backward compatibility layers that should have been removed
- Inconsistent interfaces between legacy and modern code
- Mixed usage patterns causing confusion
"""

import base64
import hashlib
import hmac
import secrets
import time
from typing import Any


# ANTIPATTERN: Legacy authentication manager that should be deprecated
class AuthManager:
    """Legacy authentication manager - DEPRECATED, use AuthManagerV2"""

    def __init__(self):
        # ANTIPATTERN: Old hardcoded configuration
        self.secret_key = "legacy_secret_2020"  # Old secret
        self.token_lifetime = 3600  # 1 hour in seconds
        self.hash_algorithm = "md5"  # Insecure algorithm

    def authenticate_user_old(self, username: str, password: str) -> str | None:
        """Legacy authentication method - DEPRECATED"""

        # ANTIPATTERN: Old insecure password hashing
        password_hash = hashlib.md5(password.encode()).hexdigest()

        # Simulate old database lookup
        if (
            username == "admin"
            and password_hash == hashlib.md5(b"password").hexdigest()
        ):
            # ANTIPATTERN: Old token generation
            payload = f"{username}:{int(time.time())}"
            token = base64.b64encode(payload.encode()).decode()
            return token

        return None

    def validate_token_old(self, token: str) -> str | None:
        """Legacy token validation - DEPRECATED"""
        try:
            # ANTIPATTERN: Old insecure token validation
            payload = base64.b64decode(token.encode()).decode()
            username, timestamp = payload.split(":")

            if time.time() - float(timestamp) < self.token_lifetime:
                return username
        except Exception:
            pass

        return None

    def create_session_old(self, username: str) -> dict[str, Any]:
        """Legacy session creation - DEPRECATED"""
        return {
            "username": username,
            "created": time.time(),
            "method": "legacy",
            "secure": False,  # Legacy sessions are not secure
        }


# ANTIPATTERN: New authentication manager, but old one still exists
class AuthManagerV2:
    """Modern authentication manager - should be the only one"""

    def __init__(self):
        # ANTIPATTERN: Still hardcoded, but better values
        self.secret_key = "modern_secret_2023_much_longer_and_secure"
        self.token_lifetime = 7200  # 2 hours
        self.hash_algorithm = "sha256"

    def authenticate_user(self, username: str, password: str) -> str | None:
        """Modern authentication method"""

        # Better password hashing
        salt = "modern_salt_2023"
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()

        # Simulate database lookup
        if (
            username == "admin"
            and password_hash
            == hashlib.sha256(("password" + salt).encode()).hexdigest()
        ):
            # Better token generation
            payload = f"{username}:{int(time.time())}:{secrets.token_hex(16)}"
            signature = hmac.new(
                self.secret_key.encode(), payload.encode(), hashlib.sha256
            ).hexdigest()
            token = base64.b64encode(f"{payload}:{signature}".encode()).decode()
            return token

        return None

    def validate_token(self, token: str) -> str | None:
        """Modern token validation"""
        try:
            decoded = base64.b64decode(token.encode()).decode()
            parts = decoded.rsplit(":", 1)
            payload, signature = parts[0], parts[1]

            # Verify signature
            expected_signature = hmac.new(
                self.secret_key.encode(), payload.encode(), hashlib.sha256
            ).hexdigest()

            if not hmac.compare_digest(signature, expected_signature):
                return None

            username, timestamp, _nonce = payload.split(":")

            if time.time() - float(timestamp) < self.token_lifetime:
                return username
        except Exception:
            pass

        return None

    def create_session(self, username: str) -> dict[str, Any]:
        """Modern session creation"""
        return {
            "username": username,
            "created": time.time(),
            "method": "modern",
            "secure": True,
            "session_id": secrets.token_urlsafe(32),
        }


# ANTIPATTERN: Hybrid manager that tries to support both legacy and modern
class HybridAuthManager:
    """Manages both legacy and modern authentication - SHOULD NOT EXIST"""

    def __init__(self):
        # ANTIPATTERN: Maintains both legacy and modern systems
        self.legacy_auth = AuthManager()
        self.modern_auth = AuthManagerV2()
        self.prefer_modern = True  # Configuration flag

    def authenticate_user_hybrid(
        self, username: str, password: str, use_legacy: bool = False
    ) -> str | None:
        """Hybrid authentication supporting both old and new methods"""

        if use_legacy:
            # ANTIPATTERN: Still allows legacy authentication
            return self.legacy_auth.authenticate_user_old(username, password)
        else:
            # Try modern first
            result = self.modern_auth.authenticate_user(username, password)

            if result is None and not self.prefer_modern:
                # ANTIPATTERN: Fallback to legacy if modern fails
                return self.legacy_auth.authenticate_user_old(username, password)

            return result

    def validate_token_hybrid(self, token: str) -> str | None:
        """Validate token using both legacy and modern methods"""

        # ANTIPATTERN: Try both validation methods
        # First try modern
        result = self.modern_auth.validate_token(token)
        if result:
            return result

        # ANTIPATTERN: Fallback to legacy validation
        return self.legacy_auth.validate_token_old(token)

    def create_session_hybrid(
        self, username: str, legacy_mode: bool = False
    ) -> dict[str, Any]:
        """Create session using legacy or modern method"""

        if legacy_mode:
            # ANTIPATTERN: Still creates legacy sessions
            session = self.legacy_auth.create_session_old(username)
            session["hybrid_manager"] = True
            return session
        else:
            session = self.modern_auth.create_session(username)
            session["hybrid_manager"] = True
            return session


# ANTIPATTERN: Utility functions for backward compatibility
def authenticate_user_legacy_compat(username: str, password: str) -> str | None:
    """Legacy compatibility function - DEPRECATED but still used"""
    # ANTIPATTERN: Wrapper around old authentication
    auth = AuthManager()
    return auth.authenticate_user_old(username, password)


def authenticate_user_v2_compat(username: str, password: str) -> str | None:
    """V2 compatibility function"""
    # ANTIPATTERN: Wrapper around new authentication
    auth = AuthManagerV2()
    return auth.authenticate_user(username, password)


# ANTIPATTERN: Global instances of different auth managers
legacy_auth_instance = AuthManager()  # Should be removed
modern_auth_instance = AuthManagerV2()  # Should be the only one
hybrid_auth_instance = HybridAuthManager()  # Should not exist


# ANTIPATTERN: Functions that expose different authentication methods
def get_auth_manager(
    version: str = "auto",
) -> AuthManager | AuthManagerV2 | HybridAuthManager:
    """Get authentication manager by version - CONFUSING INTERFACE"""

    if version == "legacy" or version == "v1":
        return legacy_auth_instance
    elif version == "modern" or version == "v2":
        return modern_auth_instance
    elif version == "hybrid":
        return hybrid_auth_instance
    else:
        # ANTIPATTERN: Default behavior is unclear
        return hybrid_auth_instance  # Should be modern_auth_instance


# ANTIPATTERN: Deprecated functions that are still available
def login_user_old_style(username: str, password: str) -> bool:
    """Old style login function - DEPRECATED since 2022"""
    token = authenticate_user_legacy_compat(username, password)
    return token is not None


def login_user_new_style(username: str, password: str) -> dict[str, Any] | None:
    """New style login function"""
    auth = get_auth_manager("modern")
    token = auth.authenticate_user(username, password)

    if token:
        session = auth.create_session(username)
        session["token"] = token
        return session

    return None


# ANTIPATTERN: Mixed interface that supports both old and new patterns
class UnifiedAuthInterface:
    """Unified interface that tries to support all authentication methods"""

    @staticmethod
    def login(
        username: str, password: str, method: str = "auto"
    ) -> str | dict[str, Any] | bool | None:
        """Login method with inconsistent return types"""

        if method == "legacy":
            # ANTIPATTERN: Returns string token
            return authenticate_user_legacy_compat(username, password)
        elif method == "modern":
            # ANTIPATTERN: Returns dictionary
            return login_user_new_style(username, password)
        elif method == "old_bool":
            # ANTIPATTERN: Returns boolean
            return login_user_old_style(username, password)
        else:
            # ANTIPATTERN: Auto-detection with unpredictable behavior
            # Try modern first
            result = login_user_new_style(username, password)
            if result:
                return result

            # Fallback to legacy
            return authenticate_user_legacy_compat(username, password)

    @staticmethod
    def validate(token_or_session: str | dict[str, Any]) -> str | None:
        """Validate token or session with mixed input types"""

        if isinstance(token_or_session, str):
            # ANTIPATTERN: Try both validation methods for string tokens
            auth = get_auth_manager("hybrid")
            return auth.validate_token_hybrid(token_or_session)
        elif isinstance(token_or_session, dict):
            # ANTIPATTERN: Extract token from session dict
            if "token" in token_or_session:
                return UnifiedAuthInterface.validate(token_or_session["token"])
            elif "username" in token_or_session:
                # ANTIPATTERN: Trust session without validation
                return token_or_session["username"]

        return None


# ANTIPATTERN: Global state for backward compatibility
_legacy_mode_enabled = True  # Should be False
_modern_mode_enabled = True  # Should be True
_hybrid_mode_enabled = True  # Should be False
_default_auth_method = "hybrid"  # Should be "modern"


def enable_legacy_auth(enabled: bool = True) -> None:
    """Enable or disable legacy authentication - SHOULD NOT EXIST"""
    global _legacy_mode_enabled
    _legacy_mode_enabled = enabled


def is_legacy_auth_enabled() -> bool:
    """Check if legacy authentication is enabled - SHOULD NOT EXIST"""
    return _legacy_mode_enabled


# ANTIPATTERN: Convenience functions that hide which system is being used
def quick_login(username: str, password: str) -> bool:
    """Quick login function with hidden implementation"""
    # ANTIPATTERN: User doesn't know which auth system is used
    if _legacy_mode_enabled and not _modern_mode_enabled:
        return login_user_old_style(username, password)
    elif _modern_mode_enabled and not _legacy_mode_enabled:
        result = login_user_new_style(username, password)
        return result is not None
    else:
        # ANTIPATTERN: Hybrid mode with unclear behavior
        auth = UnifiedAuthInterface()
        result = auth.login(username, password, "auto")
        return result is not None
