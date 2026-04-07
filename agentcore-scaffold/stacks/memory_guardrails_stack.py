"""MemoryGuardrailsStack — AgentCore Memory and Bedrock Guardrails."""

import aws_cdk as cdk
from aws_cdk import (
    aws_bedrock as bedrock,
    aws_bedrockagentcore as bedrockagentcore,
    aws_iam as iam,
    RemovalPolicy,
)
from constructs import Construct

from config import get_project_name, get_agentcore_name


class MemoryGuardrailsStack(cdk.Stack):
    """CfnMemory, CfnGuardrail + CfnGuardrailVersion, Memory IAM role."""

    def __init__(self, scope: Construct, id: str, *, config: dict, **kwargs) -> None:
        super().__init__(scope, id, **kwargs)

        project_name = get_project_name(config)
        mg_cfg = config.get("stacks", {}).get("memory_guardrails", {})
        memory_cfg = mg_cfg.get("memory", {})
        guardrail_cfg = mg_cfg.get("guardrail", {})

        # ---- Memory Execution IAM Role (minimal, scoped) ----
        self._memory_role = iam.CfnRole(
            self, "MemoryExecutionRole",
            role_name=f"{project_name}-memory-execution-role",
            assume_role_policy_document={
                "Version": "2012-10-17",
                "Statement": [{
                    "Sid": "AssumeRolePolicy",
                    "Effect": "Allow",
                    "Principal": {"Service": "bedrock-agentcore.amazonaws.com"},
                    "Action": "sts:AssumeRole",
                    "Condition": {
                        "StringEquals": {"aws:SourceAccount": cdk.Aws.ACCOUNT_ID},
                        "ArnLike": {
                            "aws:SourceArn": f"arn:aws:bedrock-agentcore:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:*"
                        },
                    },
                }],
            },
            policies=[
                iam.CfnRole.PolicyProperty(
                    policy_name="MemoryPermissions",
                    policy_document={
                        "Version": "2012-10-17",
                        "Statement": [
                            {
                                "Sid": "MemoryAccess",
                                "Effect": "Allow",
                                "Action": ["bedrock-agentcore:*"],
                                "Resource": f"arn:aws:bedrock-agentcore:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:memory/*",
                            },
                            {
                                "Sid": "BedrockModelForMemory",
                                "Effect": "Allow",
                                "Action": [
                                    "bedrock:InvokeModel",
                                    "bedrock:InvokeModelWithResponseStream",
                                ],
                                "Resource": [
                                    "arn:aws:bedrock:*::foundation-model/*",
                                    f"arn:aws:bedrock:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:*",
                                ],
                            },
                        ],
                    },
                ),
            ],
        )

        # ---- CfnMemory ----
        memory_strategies = []
        for strategy in memory_cfg.get("strategies", []):
            stype = strategy.get("type", "SEMANTIC").upper()
            if stype == "SEMANTIC":
                memory_strategies.append(
                    bedrockagentcore.CfnMemory.MemoryStrategyProperty(
                        semantic_memory_strategy=bedrockagentcore.CfnMemory.SemanticMemoryStrategyProperty(
                            name="semantic",
                            namespaces=["default"],
                        ),
                    )
                )

        self._memory = bedrockagentcore.CfnMemory(
            self, "Memory",
            name=get_agentcore_name(f"{project_name}_memory"),
            event_expiry_duration=memory_cfg.get("event_expiry_days", 30),
            memory_execution_role_arn=self._memory_role.attr_arn,
            memory_strategies=memory_strategies if memory_strategies else None,
        )
        self._memory.apply_removal_policy(RemovalPolicy.DESTROY)

        # ---- CfnGuardrail (AWS::Bedrock::Guardrail) ----
        content_filters = []
        for f in guardrail_cfg.get("content_filters", []):
            content_filters.append(
                bedrock.CfnGuardrail.ContentFilterConfigProperty(
                    type=f["type"],
                    input_strength=f["input_strength"],
                    output_strength=f["output_strength"],
                )
            )

        self._guardrail = bedrock.CfnGuardrail(
            self, "Guardrail",
            name=f"{project_name}-guardrail",
            blocked_input_messaging="Sorry, your request was blocked by content filters.",
            blocked_outputs_messaging="Sorry, the response was blocked by content filters.",
            content_policy_config=bedrock.CfnGuardrail.ContentPolicyConfigProperty(
                filters_config=content_filters,
            ) if content_filters else None,
        )
        self._guardrail.apply_removal_policy(RemovalPolicy.DESTROY)

        # ---- CfnGuardrailVersion ----
        self._guardrail_version = bedrock.CfnGuardrailVersion(
            self, "GuardrailVersion",
            guardrail_identifier=self._guardrail.attr_guardrail_id,
            description="Initial version",
        )

        # ---- CfnOutput Exports ----
        cdk.CfnOutput(self, "MemoryIdOutput",
            value=self._memory.attr_memory_id,
            export_name=f"{project_name}-MemoryId",
        )
        cdk.CfnOutput(self, "GuardrailIdOutput",
            value=self._guardrail.attr_guardrail_id,
            export_name=f"{project_name}-GuardrailId",
        )
        cdk.CfnOutput(self, "GuardrailVersionOutput",
            value=self._guardrail_version.attr_version,
            export_name=f"{project_name}-GuardrailVersion",
        )
