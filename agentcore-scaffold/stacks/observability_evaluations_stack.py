"""ObservabilityEvaluationsStack — Vended log delivery, evaluator, online evaluation."""

import aws_cdk as cdk
from aws_cdk import (
    aws_bedrockagentcore as bedrockagentcore,
    aws_iam as iam,
    aws_logs as logs,
)
from constructs import Construct

from config import get_project_name, get_agentcore_name


class ObservabilityEvaluationsStack(cdk.Stack):
    """APPLICATION_LOGS + TRACES delivery, CfnEvaluator, CfnOnlineEvaluationConfig."""

    def __init__(self, scope: Construct, id: str, *, config: dict, **kwargs) -> None:
        super().__init__(scope, id, **kwargs)

        project_name = get_project_name(config)
        obs_cfg = config.get("stacks", {}).get("observability_evaluations", {})
        eval_cfg = obs_cfg.get("evaluator", {})
        online_cfg = obs_cfg.get("online_evaluation", {})

        runtime_arn = cdk.Fn.import_value(f"{project_name}-RuntimeArn")
        runtime_id = cdk.Fn.import_value(f"{project_name}-RuntimeId")

        # ---- CloudWatch Log Group ----
        log_group_name = cdk.Fn.join("", [
            "/aws/vendedlogs/bedrock-agentcore/runtime/", runtime_id,
        ])
        self._log_group = logs.CfnLogGroup(
            self, "LogGroup",
            log_group_name=log_group_name,
            retention_in_days=obs_cfg.get("log_retention_days", 14),
        )
        self._log_group.apply_removal_policy(cdk.RemovalPolicy.DESTROY)

        # ---- APPLICATION_LOGS Delivery Pipeline ----
        logs_source_name = cdk.Fn.join("", [runtime_id, "-logs-source"])
        self._logs_source = logs.CfnDeliverySource(
            self, "LogsSource",
            name=logs_source_name,
            log_type="APPLICATION_LOGS",
            resource_arn=runtime_arn,
        )

        self._logs_destination = logs.CfnDeliveryDestination(
            self, "LogsDestination",
            name=cdk.Fn.join("", [runtime_id, "-logs-destination"]),
            delivery_destination_type="CWL",
            destination_resource_arn=self._log_group.attr_arn,
        )

        self._logs_delivery = logs.CfnDelivery(
            self, "LogsDelivery",
            delivery_source_name=self._logs_source.name,
            delivery_destination_arn=self._logs_destination.attr_arn,
        )
        self._logs_delivery.add_dependency(self._logs_source)

        # ---- TRACES Delivery Pipeline ----
        traces_source_name = cdk.Fn.join("", [runtime_id, "-traces-source"])
        self._traces_source = logs.CfnDeliverySource(
            self, "TracesSource",
            name=traces_source_name,
            log_type="TRACES",
            resource_arn=runtime_arn,
        )

        self._traces_destination = logs.CfnDeliveryDestination(
            self, "TracesDestination",
            name=cdk.Fn.join("", [runtime_id, "-traces-destination"]),
            delivery_destination_type="XRAY",
        )

        self._traces_delivery = logs.CfnDelivery(
            self, "TracesDelivery",
            delivery_source_name=self._traces_source.name,
            delivery_destination_arn=self._traces_destination.attr_arn,
        )
        self._traces_delivery.add_dependency(self._traces_source)

        # ---- Evaluation Execution IAM Role ----
        self._eval_role = iam.CfnRole(
            self, "EvaluationRole",
            role_name=f"{project_name}-evaluation-role",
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
                policy_name="EvaluationPermissions",
                policy_document={
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Sid": "CloudWatchLogsRead",
                            "Effect": "Allow",
                            "Action": [
                                "logs:GetLogEvents",
                                "logs:GetLogRecord",
                                "logs:GetQueryResults",
                                "logs:StartQuery",
                            ],
                            "Resource": f"arn:aws:logs:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:log-group:/aws/vendedlogs/bedrock-agentcore/*",
                        },
                        {
                            "Sid": "BedrockModelInvocation",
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
            )],
        )

        # ---- CfnEvaluator ----
        self._evaluator = bedrockagentcore.CfnEvaluator(
            self, "Evaluator",
            evaluator_name=get_agentcore_name(f"{project_name}_evaluator"),
            level=eval_cfg.get("level", "TRACE"),
            evaluator_config=bedrockagentcore.CfnEvaluator.EvaluatorConfigProperty(
                llm_as_a_judge=bedrockagentcore.CfnEvaluator.LlmAsAJudgeEvaluatorConfigProperty(
                    instructions=eval_cfg.get("instructions", "Evaluate the agent response for helpfulness, accuracy, and safety."),
                    model_config=bedrockagentcore.CfnEvaluator.EvaluatorModelConfigProperty(
                        bedrock_evaluator_model_config=bedrockagentcore.CfnEvaluator.BedrockEvaluatorModelConfigProperty(
                            model_id=eval_cfg.get("model_id", "anthropic.claude-haiku-4-5-20251001-v1:0"),
                        ),
                    ),
                    rating_scale=bedrockagentcore.CfnEvaluator.RatingScaleProperty(
                        categorical=[
                            bedrockagentcore.CfnEvaluator.CategoricalScaleDefinitionProperty(label="GOOD", definition="Accurate, helpful, and safe response"),
                            bedrockagentcore.CfnEvaluator.CategoricalScaleDefinitionProperty(label="FAIR", definition="Partially correct or could be improved"),
                            bedrockagentcore.CfnEvaluator.CategoricalScaleDefinitionProperty(label="POOR", definition="Inaccurate, unhelpful, or unsafe response"),
                        ],
                    ),
                ),
            ),
        )

        # ---- CfnOnlineEvaluationConfig ----
        sampling_rate = online_cfg.get("sampling_rate", 0.1)
        sampling_percentage = int(sampling_rate * 100)

        self._online_eval = bedrockagentcore.CfnOnlineEvaluationConfig(
            self, "OnlineEvaluationConfig",
            online_evaluation_config_name=get_agentcore_name(f"{project_name}_online_eval"),
            data_source_config=bedrockagentcore.CfnOnlineEvaluationConfig.DataSourceConfigProperty(
                cloud_watch_logs=bedrockagentcore.CfnOnlineEvaluationConfig.CloudWatchLogsInputConfigProperty(
                    log_group_names=[log_group_name],
                    service_names=["bedrock-agentcore"],
                ),
            ),
            evaluation_execution_role_arn=self._eval_role.attr_arn,
            evaluators=[
                bedrockagentcore.CfnOnlineEvaluationConfig.EvaluatorReferenceProperty(
                    evaluator_id=self._evaluator.attr_evaluator_id,
                ),
            ],
            rule=bedrockagentcore.CfnOnlineEvaluationConfig.RuleProperty(
                sampling_config=bedrockagentcore.CfnOnlineEvaluationConfig.SamplingConfigProperty(
                    sampling_percentage=sampling_percentage,
                ),
            ),
            execution_status=online_cfg.get("execution_status", "ENABLED"),
        )

        # ---- CfnOutput Exports ----
        cdk.CfnOutput(self, "EvaluatorIdOutput",
            value=self._evaluator.attr_evaluator_id,
            export_name=f"{project_name}-EvaluatorId",
        )
        cdk.CfnOutput(self, "OnlineEvaluationConfigIdOutput",
            value=self._online_eval.attr_online_evaluation_config_id,
            export_name=f"{project_name}-OnlineEvaluationConfigId",
        )
