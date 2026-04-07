"""Tests for ToolsStack."""

import aws_cdk as cdk
from aws_cdk.assertions import Template

from config import load_config
from stacks.tools_stack import ToolsStack


def _synth_template() -> Template:
    app = cdk.App()
    config = load_config("default")
    stack = ToolsStack(app, "TestTools", config=config)
    return Template.from_stack(stack)


def test_snapshot():
    template = _synth_template()
    assert template.to_json() is not None


def test_browser_custom_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::BrowserCustom", 1)


def test_browser_profile_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::BrowserProfile", 1)


def test_code_interpreter_custom_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::CodeInterpreterCustom", 1)


def test_cfn_outputs_present():
    template = _synth_template()
    outputs = template.to_json().get("Outputs", {})
    expected = ["BrowserId", "BrowserProfileId", "CodeInterpreterId"]
    export_names = [v.get("Export", {}).get("Name", "") for v in outputs.values()]
    for name in expected:
        assert any(name in e for e in export_names), f"Missing export: {name}"
