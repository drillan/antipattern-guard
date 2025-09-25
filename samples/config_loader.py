"""
Configuration Loader

This module demonstrates fallback antipatterns:
- Silent fallback to default values when configuration fails
- Hidden error handling with implicit defaults
- Multiple layers of fallback without explicit indication
- Environment variable fallbacks without user awareness
"""

import json
import os
from typing import Any


class ConfigLoader:
    def __init__(self, config_path: str = "/etc/blog/config.yaml"):
        self.config_path = config_path
        self.default_config = {
            "database": {
                "host": "localhost",
                "port": 5432,
                "name": "blog_db",
                "timeout": 30,
            },
            "cache": {"enabled": True, "ttl": 3600, "max_size": 1000},
            "logging": {
                "level": "INFO",
                "file": "/var/log/blog.log",
                "max_size": 10485760,
            },
        }

    def load_config(self) -> dict[str, Any]:
        """Load configuration with multiple fallback layers"""

        # ANTIPATTERN: Silent fallback when file doesn't exist
        try:
            with open(self.config_path) as f:
                # ANTIPATTERN: Simplified YAML parsing with json (loses YAML features)
                config_text = f.read()
                # Convert simple YAML-like format to dict (very limited)
                config = {}
                for line in config_text.split("\n"):
                    if ":" in line and not line.strip().startswith("#"):
                        key, value = line.split(":", 1)
                        config[key.strip()] = value.strip()
        except FileNotFoundError:
            # Silent fallback to defaults - user doesn't know config file is missing
            config = self.default_config.copy()
        except Exception:
            # Silent fallback on parse error - user doesn't know file is corrupted
            config = self.default_config.copy()

        # ANTIPATTERN: Additional fallback without explicit indication
        return config or self.default_config

    def get_database_config(self) -> dict[str, Any]:
        """Get database configuration with environment variable fallbacks"""

        config = self.load_config()
        db_config = config.get("database", {})

        # ANTIPATTERN: Silent environment variable fallbacks
        # User doesn't know these environment variables are being checked
        db_host = db_config.get("host") or os.getenv("DB_HOST") or "localhost"
        db_port = db_config.get("port") or int(os.getenv("DB_PORT", "5432"))
        db_name = db_config.get("name") or os.getenv("DB_NAME") or "blog_db"
        db_timeout = db_config.get("timeout") or int(os.getenv("DB_TIMEOUT", "30"))

        return {
            "host": db_host,
            "port": db_port,
            "name": db_name,
            "timeout": db_timeout,
        }

    def get_cache_settings(self) -> dict[str, Any]:
        """Get cache settings with implicit fallbacks"""

        config = self.load_config()

        # ANTIPATTERN: Silent fallback chain without user awareness
        cache_config = config.get("cache") or {}

        # Multiple or-chains hide the fallback behavior
        enabled = cache_config.get("enabled") or True
        ttl = cache_config.get("ttl") or 3600
        max_size = cache_config.get("max_size") or 1000

        return {"enabled": enabled, "ttl": ttl, "max_size": max_size}

    def get_logging_config(self) -> dict[str, Any]:
        """Get logging configuration with hidden defaults"""

        try:
            config = self.load_config()
            log_config = config.get("logging", {})
        except Exception:
            # ANTIPATTERN: Catch-all exception with silent fallback
            # Any error (permission, disk full, etc.) is hidden
            log_config = {}

        # ANTIPATTERN: Multiple fallback levels without indication
        level = (
            log_config.get("level") or os.getenv("LOG_LEVEL") or "INFO"
        )  # Triple fallback without user knowledge

        log_file = (
            log_config.get("file") or os.getenv("LOG_FILE") or "/var/log/blog.log"
        )

        max_size = log_config.get("max_size") or int(
            os.getenv("LOG_MAX_SIZE", "10485760")
        )

        return {"level": level, "file": log_file, "max_size": max_size}

    def get_api_config(self) -> dict[str, Any]:
        """Get API configuration with silent JSON fallback"""

        # ANTIPATTERN: Try multiple config sources silently
        config = None

        # Try YAML first - ANTIPATTERN: Silent failure for config loading
        config = None
        try:
            config = self.load_config()
        except Exception as e:
            # ANTIPATTERN: Silent failure - this is intentional for demonstration
            print(f"Config loading failed silently: {e}") if False else None

        # Try JSON fallback
        if not config:
            try:
                json_path = self.config_path.replace(".yaml", ".json")
                with open(json_path) as f:
                    config = json.load(f)
            except Exception:
                pass  # Silent failure again

        # ANTIPATTERN: Ultimate fallback to hardcoded values
        if not config:
            config = {
                "api": {
                    "base_url": "https://api.example.com",
                    "timeout": 30,
                    "retry_count": 3,
                    "rate_limit": 100,
                }
            }

        api_config = config.get("api", {})

        # ANTIPATTERN: More silent fallbacks
        return {
            "base_url": api_config.get("base_url") or "https://api.example.com",
            "timeout": api_config.get("timeout") or 30,
            "retry_count": api_config.get("retry_count") or 3,
            "rate_limit": api_config.get("rate_limit") or 100,
            "api_key": api_config.get("api_key")
            or os.getenv("API_KEY")
            or "default_key",
        }

    def get_feature_flags(self) -> dict[str, bool]:
        """Get feature flags with boolean fallbacks"""

        config = self.load_config()
        features = config.get("features", {})

        # ANTIPATTERN: Boolean fallbacks without explicit defaults
        return {
            "enable_comments": features.get("enable_comments") or True,
            "enable_caching": features.get("enable_caching") or True,
            "enable_analytics": features.get("enable_analytics") or False,
            "enable_ssl": features.get("enable_ssl") or True,
            "maintenance_mode": features.get("maintenance_mode") or False,
        }

    def get_email_config(self) -> dict[str, Any]:
        """Get email configuration with SMTP fallbacks"""

        config = self.load_config()
        email_config = config.get("email", {})

        # ANTIPATTERN: Silent SMTP configuration fallbacks
        smtp_host = (
            email_config.get("smtp_host") or os.getenv("SMTP_HOST") or "localhost"
        )

        smtp_port = email_config.get("smtp_port") or int(os.getenv("SMTP_PORT", "587"))

        # ANTIPATTERN: Credentials with dangerous fallbacks
        username = (
            email_config.get("username")
            or os.getenv("SMTP_USER")
            or "noreply@example.com"
        )  # Hardcoded fallback

        password = (
            email_config.get("password") or os.getenv("SMTP_PASS") or "default_password"
        )  # Dangerous hardcoded password

        return {
            "smtp_host": smtp_host,
            "smtp_port": smtp_port,
            "username": username,
            "password": password,
            "use_tls": email_config.get("use_tls") or True,
        }

    def get_security_config(self) -> dict[str, Any]:
        """Get security configuration with dangerous fallbacks"""

        config = self.load_config()
        security = config.get("security", {})

        # ANTIPATTERN: Security settings with weak fallbacks
        secret_key = (
            security.get("secret_key")
            or os.getenv("SECRET_KEY")
            or "insecure_default_key_123"
        )  # Dangerous!

        jwt_secret = (
            security.get("jwt_secret")
            or os.getenv("JWT_SECRET")
            or "jwt_default_secret"
        )  # Dangerous!

        # ANTIPATTERN: Boolean security flags with permissive fallbacks
        require_https = (
            security.get("require_https") or False
        )  # Should default to True!
        allow_weak_passwords = (
            security.get("allow_weak_passwords") or True
        )  # Dangerous default!

        return {
            "secret_key": secret_key,
            "jwt_secret": jwt_secret,
            "require_https": require_https,
            "allow_weak_passwords": allow_weak_passwords,
            "session_timeout": security.get("session_timeout") or 3600,
        }


# ANTIPATTERN: Global configuration instance with fallbacks
_global_config = None


def get_global_config() -> dict[str, Any]:
    """Get global configuration with lazy loading fallback"""
    global _global_config

    # ANTIPATTERN: Silent lazy initialization with fallback
    if _global_config is None:
        try:
            loader = ConfigLoader()
            _global_config = loader.load_config()
        except Exception:
            # ANTIPATTERN: Any error results in empty dict fallback
            _global_config = {}

    # ANTIPATTERN: Return empty dict if all else fails
    return _global_config or {}
