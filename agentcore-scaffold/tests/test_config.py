"""Tests for the configuration loader."""

from config import load_config, is_stack_enabled, get_project_name, get_agentcore_name


def test_load_default_config():
    config = load_config("default")
    assert "project" in config
    assert "stacks" in config
    assert config["project"]["name"] == "my-agentcore-app"


def test_all_stacks_present():
    config = load_config()
    expected = [
        "foundation",
        "memory_guardrails",
        "agent_runtime",
        "gateway_policy_identity",
        "tools",
        "observability_evaluations",
    ]
    for stack in expected:
        assert stack in config["stacks"], f"Missing stack: {stack}"


def test_is_stack_enabled_true():
    config = load_config()
    assert is_stack_enabled(config, "foundation") is True


def test_is_stack_enabled_false_for_missing():
    config = load_config()
    assert is_stack_enabled(config, "nonexistent_stack") is False


def test_get_project_name():
    config = load_config()
    assert get_project_name(config) == "my-agentcore-app"


def test_get_agentcore_name_converts_hyphens():
    assert get_agentcore_name("my-agent-runtime") == "my_agent_runtime"


def test_get_agentcore_name_no_change():
    assert get_agentcore_name("my_agent") == "my_agent"


def test_memory_expiry_days_in_range():
    config = load_config()
    days = config["stacks"]["memory_guardrails"]["memory"]["event_expiry_days"]
    assert 3 <= days <= 365


def test_model_id_placeholder():
    config = load_config()
    assert config["stacks"]["agent_runtime"]["model_id"] == "CHANGE_ME"
