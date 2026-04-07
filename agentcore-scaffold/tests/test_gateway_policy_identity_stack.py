"""Tests for GatewayPolicyIdentityStack."""

import aws_cdk as cdk
from aws_cdk.assertions import Template, Match

from config import load_config
from stacks.gateway_policy_identity_stack import GatewayPolicyIdentityStack


def _synth_template() -> Template:
    app = cdk.App()
    config = load_config("default")
    stack = GatewayPolicyIdentityStack(app, "TestGateway", config=config)
    return Template.from_stack(stack)


def test_snapshot():
    template = _synth_template()
    assert template.to_json() is not None


def test_gateway_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::Gateway", 1)


def test_policy_engine_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::PolicyEngine", 1)


def test_policy_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::Policy", 1)


def test_workload_identity_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::WorkloadIdentity", 1)


def test_oauth2_provider_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::OAuth2CredentialProvider", 1)


def test_apikey_provider_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::ApiKeyCredentialProvider", 1)


def test_cfn_outputs_present():
    template = _synth_template()
    outputs = template.to_json().get("Outputs", {})
    expected = ["GatewayId", "PolicyEngineId"]
    export_names = [v.get("Export", {}).get("Name", "") for v in outputs.values()]
    for name in expected:
        assert any(name in e for e in export_names), f"Missing export: {name}"
