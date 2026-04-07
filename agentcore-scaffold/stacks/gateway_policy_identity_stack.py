"""GatewayPolicyIdentityStack — Gateway, Policy, Identity resources."""

import aws_cdk as cdk
from aws_cdk import (
    aws_bedrockagentcore as bedrockagentcore,
    aws_iam as iam,
)
from constructs import Construct

from config import get_project_name, get_agentcore_name


class GatewayPolicyIdentityStack(cdk.Stack):
    """CfnGateway, CfnPolicyEngine, CfnPolicy, CfnWorkloadIdentity, credential providers."""

    def __init__(self, scope: Construct, id: str, *, config: dict, **kwargs) -> None:
        super().__init__(scope, id, **kwargs)

        project_name = get_project_name(config)
        gpi_cfg = config.get("stacks", {}).get("gateway_policy_identity", {})
        gw_cfg = gpi_cfg.get("gateway", {})
        policy_cfg = gpi_cfg.get("policy", {})
        oauth2_cfg = gpi_cfg.get("oauth2", {})

        # ---- Gateway Execution IAM Role ----
        self._gw_role = iam.CfnRole(
            self, "GatewayRole",
            role_name=f"{project_name}-gateway-role",
            assume_role_policy_document={
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow",
                    "Principal": {"Service": "bedrock-agentcore.amazonaws.com"},
                    "Action": "sts:AssumeRole",
                    "Condition": {
                        "StringEquals": {"aws:SourceAccount": cdk.Aws.ACCOUNT_ID},
                        "ArnLike": {"aws:SourceArn": f"arn:aws:bedrock-agentcore:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:*"},
                    },
                }],
            },
            policies=[iam.CfnRole.PolicyProperty(
                policy_name="GatewayPermissions",
                policy_document={
                    "Version": "2012-10-17",
                    "Statement": [{
                        "Effect": "Allow",
                        "Action": ["bedrock-agentcore:*"],
                        "Resource": f"arn:aws:bedrock-agentcore:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:gateway/*",
                    }],
                },
            )],
        )

        # ---- CfnGateway ----
        # ---- CfnPolicyEngine (created before Gateway so we can reference it) ----
        self._policy_engine = bedrockagentcore.CfnPolicyEngine(
            self, "PolicyEngine",
            name=get_agentcore_name(f"{project_name}_policy_engine"),
        )

        # ---- CfnGateway (with PolicyEngine wired) ----
        self._gateway = bedrockagentcore.CfnGateway(
            self, "Gateway",
            name=get_agentcore_name(f"{project_name}_gateway"),
            authorizer_type=gw_cfg.get("authorizer_type", "CUSTOM_JWT"),
            protocol_type="MCP",
            role_arn=self._gw_role.attr_arn,
            policy_engine_configuration=bedrockagentcore.CfnGateway.GatewayPolicyEngineConfigurationProperty(
                arn=self._policy_engine.attr_policy_engine_arn,
                mode="ENFORCE",
            ),
        )

        # ---- CfnPolicy (Cedar) ----
        cedar_rules = policy_cfg.get("cedar_rules", 'permit(principal, action, resource);')
        self._policy = bedrockagentcore.CfnPolicy(
            self, "Policy",
            policy_engine_id=self._policy_engine.attr_policy_engine_id,
            name=get_agentcore_name(f"{project_name}_policy"),
            definition=bedrockagentcore.CfnPolicy.PolicyDefinitionProperty(
                cedar=bedrockagentcore.CfnPolicy.CedarPolicyProperty(
                    statement=cedar_rules,
                ),
            ),
        )

        # ---- CfnWorkloadIdentity ----
        self._workload_identity = bedrockagentcore.CfnWorkloadIdentity(
            self, "WorkloadIdentity",
            name=get_agentcore_name(f"{project_name}_workload_identity"),
        )

        # ---- CfnOAuth2CredentialProvider (via CfnResource — not yet in CDK L1) ----
        self._oauth2_provider = cdk.CfnResource(
            self, "OAuth2Provider",
            type="AWS::BedrockAgentCore::OAuth2CredentialProvider",
            properties={
                "Name": get_agentcore_name(f"{project_name}_oauth2_provider"),
                "CredentialProviderVendor": oauth2_cfg.get("vendor", "GOOGLE"),
            },
        )

        # ---- CfnApiKeyCredentialProvider (via CfnResource — not yet in CDK L1) ----
        self._apikey_provider = cdk.CfnResource(
            self, "ApiKeyProvider",
            type="AWS::BedrockAgentCore::ApiKeyCredentialProvider",
            properties={
                "Name": get_agentcore_name(f"{project_name}_apikey_provider"),
            },
        )

        # ---- CfnOutput Exports ----
        cdk.CfnOutput(self, "GatewayIdOutput",
            value=self._gateway.ref,
            export_name=f"{project_name}-GatewayId",
        )
        cdk.CfnOutput(self, "PolicyEngineIdOutput",
            value=self._policy_engine.attr_policy_engine_id,
            export_name=f"{project_name}-PolicyEngineId",
        )
