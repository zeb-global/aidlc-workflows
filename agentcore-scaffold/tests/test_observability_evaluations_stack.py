"""Tests for ObservabilityEvaluationsStack."""

import aws_cdk as cdk
from aws_cdk.assertions import Template

from config import load_config
from stacks.observability_evaluations_stack import ObservabilityEvaluationsStack


def _synth_template() -> Template:
    app = cdk.App()
    config = load_config("default")
    stack = ObservabilityEvaluationsStack(app, "TestObservability", config=config)
    return Template.from_stack(stack)


def test_snapshot():
    template = _synth_template()
    assert template.to_json() is not None


def test_log_group_exists():
    template = _synth_template()
    template.resource_count_is("AWS::Logs::LogGroup", 1)


def test_delivery_sources_exist():
    template = _synth_template()
    template.resource_count_is("AWS::Logs::DeliverySource", 2)


def test_delivery_destinations_exist():
    template = _synth_template()
    template.resource_count_is("AWS::Logs::DeliveryDestination", 2)


def test_deliveries_exist():
    template = _synth_template()
    template.resource_count_is("AWS::Logs::Delivery", 2)


def test_evaluation_role_exists():
    template = _synth_template()
    # 1 IAM role for evaluation
    template.resource_count_is("AWS::IAM::Role", 1)


def test_evaluator_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::Evaluator", 1)


def test_online_evaluation_config_exists():
    template = _synth_template()
    template.resource_count_is("AWS::BedrockAgentCore::OnlineEvaluationConfig", 1)


def test_cfn_outputs_present():
    template = _synth_template()
    outputs = template.to_json().get("Outputs", {})
    expected = ["EvaluatorId", "OnlineEvaluationConfigId"]
    export_names = [v.get("Export", {}).get("Name", "") for v in outputs.values()]
    for name in expected:
        assert any(name in e for e in export_names), f"Missing export: {name}"
