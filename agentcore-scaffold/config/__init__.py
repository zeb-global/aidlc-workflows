"""Configuration loader for AgentCore scaffold."""

import copy
from pathlib import Path
from typing import Any

import yaml


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge override into base. Override values win."""
    result = copy.deepcopy(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def load_config(env: str = "default") -> dict[str, Any]:
    """Load YAML config, merging env-specific overrides onto default.

    Args:
        env: Environment name. Loads config/{env}.yaml and merges onto
             config/default.yaml. If env is "default", no merge needed.

    Returns:
        Merged configuration dictionary.
    """
    config_dir = Path(__file__).parent
    default_path = config_dir / "default.yaml"

    with open(default_path) as f:
        config = yaml.safe_load(f)

    if env != "default":
        env_path = config_dir / f"{env}.yaml"
        if env_path.exists():
            with open(env_path) as f:
                env_config = yaml.safe_load(f) or {}
            config = _deep_merge(config, env_config)

    return config


def is_stack_enabled(config: dict, stack_name: str) -> bool:
    """Check if a stack is enabled in the config.

    Args:
        config: Loaded configuration dictionary.
        stack_name: Key under config["stacks"] (e.g., "foundation").

    Returns:
        True if the stack is enabled, False otherwise.
    """
    return config.get("stacks", {}).get(stack_name, {}).get("enabled", False)


def get_project_name(config: dict) -> str:
    """Get the project name used for stack name prefixes and export names."""
    return config.get("project", {}).get("name", "agentcore")


def get_agentcore_name(name: str) -> str:
    """Convert a name to AgentCore-compatible format.

    AgentCore resource names must match ^[a-zA-Z][a-zA-Z0-9_]{0,47}$.
    Replaces hyphens with underscores.
    """
    return name.replace("-", "_")
