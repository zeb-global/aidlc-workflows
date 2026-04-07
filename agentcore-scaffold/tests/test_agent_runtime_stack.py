"""Tests for AgentRuntimeStack."""

import aws_cdk as cdk
from aws_cdk.assertions import Template, Match

from config import load_config
from stacks.agent_runtime_stack import AgentRuntimeStack


def _synth_template() -> Template:
    app = cdk.App()
    config = load_config("default")
    stack = AgentRuntimeStack(app, "TestAgentRuntime", config=config)
    return Template.from_stack(stack)


def test_snapshot():
    template = _synth_template()
    assert template.to_json() is not None
    assert "Resources" in template.to_json()


def test_ecr_repo_exists():
    template = _synth_template()
    template.resource_count_is("AWS::ECR::Repository", 1)


def test_codebuild_project_arm64():
    template = _synth_template()
    template.has_resource_properties("AWS::CodeBuild::Project", {
        "Environment": Match.object_like({
            "Type": "ARM_CONTAINER",
        }),
    })


def test_lambda_waiter_exists():
    template = _synth_template()
    template.has_resource_properties("AWS::Lambda::Function", {
        "Timeout": 900,
    })


def test_runtime_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::Runtime", 1)


def test_runtime_endpoint_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::RuntimeEndpoint", 1)


def test_cfn_outputs_present():
    template = _synth_template()
    outputs = template.to_json().get("Outputs", {})
    expected_exports = ["RuntimeArn", "RuntimeId"]
    export_names = [
        v.get("Export", {}).get("Name", "")
        for v in outputs.values()
    ]
    for name in expected_exports:
        assert any(name in e for e in export_names), f"Missing export: {name}"
