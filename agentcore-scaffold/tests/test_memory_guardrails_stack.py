"""Tests for MemoryGuardrailsStack."""

import aws_cdk as cdk
from aws_cdk.assertions import Template, Match

from config import load_config
from stacks.memory_guardrails_stack import MemoryGuardrailsStack


def _synth_template() -> Template:
    app = cdk.App()
    config = load_config("default")
    stack = MemoryGuardrailsStack(app, "TestMemoryGuardrails", config=config)
    return Template.from_stack(stack)


def test_snapshot():
    template = _synth_template()
    template_json = template.to_json()
    assert template_json is not None
    assert "Resources" in template_json


def test_memory_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::Memory", 1)


def test_memory_has_expiry():
    template = _synth_template()
    template.has_resource_properties("AWS::BedrockAgentCore::Memory", {
        "EventExpiryDuration": Match.any_value(),
    })


def test_guardrail_exists():
    template = _synth_template()
    template.resource_count_is("AWS::Bedrock::Guardrail", 1)


def test_guardrail_has_blocked_messaging():
    template = _synth_template()
    template.has_resource_properties("AWS::Bedrock::Guardrail", {
        "BlockedInputMessaging": Match.any_value(),
        "BlockedOutputsMessaging": Match.any_value(),
    })


def test_guardrail_version_exists():
    template = _synth_template()
    template.resource_count_is("AWS::Bedrock::GuardrailVersion", 1)


def test_memory_iam_role_has_confused_deputy():
    template = _synth_template()
    template.has_resource_properties("AWS::IAM::Role", {
        "AssumeRolePolicyDocument": Match.object_like({
            "Statement": Match.array_with([
                Match.object_like({
                    "Principal": {"Service": "bedrock-agentcore.amazonaws.com"},
                    "Condition": Match.object_like({
                        "StringEquals": Match.any_value(),
                        "ArnLike": Match.any_value(),
                    }),
                }),
            ]),
        }),
    })


def test_cfn_outputs_present():
    template = _synth_template()
    outputs = template.to_json().get("Outputs", {})
    expected_exports = ["MemoryId", "GuardrailId", "GuardrailVersion"]
    export_names = [
        v.get("Export", {}).get("Name", "")
        for v in outputs.values()
    ]
    for name in expected_exports:
        assert any(name in e for e in export_names), f"Missing export containing: {name}"
