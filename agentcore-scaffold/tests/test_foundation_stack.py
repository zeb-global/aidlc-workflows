"""Tests for FoundationStack."""

import aws_cdk as cdk
from aws_cdk.assertions import Template, Match

from config import load_config
from stacks.foundation_stack import FoundationStack


def _synth_template() -> Template:
    app = cdk.App()
    config = load_config("default")
    stack = FoundationStack(app, "TestFoundation", config=config)
    return Template.from_stack(stack)


def test_snapshot(snapshot_json=None):
    """Synthesize and capture template JSON for snapshot comparison."""
    template = _synth_template()
    template_json = template.to_json()
    # Snapshot: save to tests/test_foundation_stack.snapshot.json on first run
    # For now, just verify it synthesizes without error
    assert template_json is not None
    assert "Resources" in template_json


def test_cognito_user_pool_exists():
    template = _synth_template()
    template.resource_count_is("AWS::Cognito::UserPool", 1)


def test_cognito_clients_exist():
    template = _synth_template()
    template.resource_count_is("AWS::Cognito::UserPoolClient", 2)


def test_dynamodb_tables_exist():
    template = _synth_template()
    template.resource_count_is("AWS::DynamoDB::Table", 3)


def test_dynamodb_pay_per_request():
    template = _synth_template()
    template.has_resource_properties("AWS::DynamoDB::Table", {
        "BillingMode": "PAY_PER_REQUEST",
    })


def test_s3_bucket_exists_with_versioning():
    template = _synth_template()
    template.has_resource_properties("AWS::S3::Bucket", {
        "VersioningConfiguration": {"Status": "Enabled"},
    })


def test_s3_bucket_blocks_public_access():
    template = _synth_template()
    template.has_resource_properties("AWS::S3::Bucket", {
        "PublicAccessBlockConfiguration": {
            "BlockPublicAcls": True,
            "BlockPublicPolicy": True,
            "IgnorePublicAcls": True,
            "RestrictPublicBuckets": True,
        },
    })


def test_iam_execution_role_exists():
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


def test_iam_role_has_managed_policy():
    template = _synth_template()
    template.has_resource_properties("AWS::IAM::Role", {
        "ManagedPolicyArns": Match.array_with([
            "arn:aws:iam::aws:policy/BedrockAgentCoreFullAccess",
        ]),
    })


def test_cfn_outputs_present():
    template = _synth_template()
    outputs = template.to_json().get("Outputs", {})
    expected_exports = [
        "UserPoolId", "UserPoolClientId", "M2MClientId",
        "ExecutionRoleArn", "ConfigTableName", "MetadataTableName",
        "UsageTableName", "ArtifactsBucketArn",
    ]
    export_names = [
        v.get("Export", {}).get("Name", "")
        for v in outputs.values()
    ]
    for name in expected_exports:
        assert any(name in e for e in export_names), f"Missing export containing: {name}"
