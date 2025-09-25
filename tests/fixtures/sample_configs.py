"""
テスト用サンプル設定データ
"""

from typing import Any

# 有効な設定サンプル
VALID_CONFIGS: dict[str, dict[str, Any]] = {
    "minimal": {
        "name": "test_project",
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
        },
    },
    "complete": {
        "name": "complete_project",
        "version": "1.0.0",
        "description": "完全な設定を持つプロジェクト",
        "prompts": {
            "template_path": ".antipattern/prompts",
            "language": "ja",
            "max_prompt_length": 5000,
            "system_prompt": "あなたはコード分析の専門家です。",
            "user_prompt_template": "以下のコードを分析してください: {code}",
        },
        "rules": {
            "enabled": True,
            "custom_rules_path": ".antipattern/rules",
            "severity_levels": ["error", "warning", "info"],
            "rule_timeout": 30,
            "parallel_execution": True,
        },
        "output": {
            "format": "json",
            "output_path": ".antipattern/reports",
            "verbose": False,
            "show_details": True,
            "save_to_file": True,
        },
        "cache": {
            "enabled": True,
            "cache_path": ".antipattern/.cache",
            "ttl": 3600,
            "max_size": 100,
            "cleanup_interval": 86400,
        },
        "models": {
            "provider": "anthropic",
            "model_name": "claude-3-opus",
            "temperature": 0.5,
            "max_tokens": 3000,
            "timeout": 60,
            "api_key": "test-api-key",
            "api_base": "https://api.anthropic.com",
        },
    },
    "japanese": {
        "name": "日本語プロジェクト",
        "version": "0.1.0",
        "description": "日本語設定のテスト",
        "prompts": {
            "language": "ja",
        },
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
        },
    },
}

# 無効な設定サンプル
INVALID_CONFIGS: dict[str, dict[str, Any]] = {
    "missing_name": {
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
        },
    },
    "missing_models": {
        "name": "test_project",
        "version": "0.0.1",
    },
    "invalid_type_name": {
        "name": 123,  # should be str
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
        },
    },
    "invalid_temperature": {
        "name": "test_project",
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
            "temperature": "high",  # should be float
        },
    },
    "invalid_severity_levels": {
        "name": "test_project",
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
        },
        "rules": {
            "severity_levels": "error,warning",  # should be list
        },
    },
    "negative_ttl": {
        "name": "test_project",
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
        },
        "cache": {
            "ttl": -100,  # should be positive
        },
    },
    "invalid_output_format": {
        "name": "test_project",
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
        },
        "output": {
            "format": "xml",  # not supported
        },
    },
}

# エッジケース設定サンプル
EDGE_CASE_CONFIGS: dict[str, dict[str, Any]] = {
    "empty_strings": {
        "name": "",  # empty string
        "version": "",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
        },
    },
    "very_long_name": {
        "name": "a" * 1000,  # very long string
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
        },
    },
    "zero_values": {
        "name": "test_project",
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
            "temperature": 0.0,
            "max_tokens": 0,
            "timeout": 0,
        },
    },
    "max_values": {
        "name": "test_project",
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
            "temperature": 2.0,
            "max_tokens": 1000000,
            "timeout": 86400,
        },
    },
    "unicode_characters": {
        "name": "テスト🚀プロジェクト",
        "version": "0.0.1",
        "description": "絵文字と特殊文字: ñ, ü, ß, 中文, العربية",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
        },
    },
}

# 環境変数テスト用設定
ENV_VAR_CONFIGS: dict[str, dict[str, Any]] = {
    "with_env_vars": {
        "name": "${PROJECT_NAME}",
        "version": "${PROJECT_VERSION}",
        "models": {
            "provider": "${MODEL_PROVIDER}",
            "model_name": "${MODEL_NAME}",
            "api_key": "${API_KEY}",
        },
    },
    "partial_env_vars": {
        "name": "static_name",
        "version": "0.0.1",
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
            "api_key": "${API_KEY}",
        },
    },
}


# パフォーマンステスト用大規模設定
def generate_large_config(
    num_rules: int = 100, num_templates: int = 50
) -> dict[str, Any]:
    """大規模設定データを生成"""
    return {
        "name": "performance_test_project",
        "version": "1.0.0",
        "description": "パフォーマンステスト用の大規模設定",
        "prompts": {
            "template_path": ".antipattern/prompts",
            "language": "ja",
            "custom_templates": {
                f"template_{i}": f"テンプレート{i}の内容..."
                for i in range(num_templates)
            },
        },
        "rules": {
            "enabled": True,
            "custom_rules_path": ".antipattern/rules",
            "severity_levels": ["error", "warning", "info"],
            "custom_rules": [
                {
                    "id": f"rule_{i}",
                    "name": f"ルール{i}",
                    "description": f"ルール{i}の説明",
                    "severity": ["error", "warning", "info"][i % 3],
                    "pattern": f"pattern_{i}",
                }
                for i in range(num_rules)
            ],
        },
        "models": {
            "provider": "openai",
            "model_name": "gpt-4",
            "temperature": 0.7,
            "max_tokens": 2000,
            "timeout": 60,
        },
    }
