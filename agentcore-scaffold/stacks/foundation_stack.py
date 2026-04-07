"""FoundationStack — base infrastructure shared by all other stacks."""

import aws_cdk as cdk
from aws_cdk import (
    aws_cognito as cognito,
    aws_dynamodb as dynamodb,
    aws_iam as iam,
    aws_s3 as s3,
    RemovalPolicy,
)
from constructs import Construct

from config import get_project_name


class FoundationStack(cdk.Stack):
    """Cognito, DynamoDB, S3, and Runtime execution IAM role."""

    def __init__(self, scope: Construct, id: str, *, config: dict, **kwargs) -> None:
        super().__init__(scope, id, **kwargs)

        project_name = get_project_name(config)
        foundation_cfg = config.get("stacks", {}).get("foundation", {})
        cognito_cfg = foundation_cfg.get("cognito", {})
        dynamo_cfg = foundation_cfg.get("dynamodb", {})
        s3_cfg = foundation_cfg.get("s3", {})

        # ---- Cognito User Pool ----
        self._user_pool = cognito.CfnUserPool(
            self, "UserPool",
            user_pool_name=f"{project_name}-user-pool",
            username_attributes=["email"],
            auto_verified_attributes=["email"],
            mfa_configuration="OFF",
            admin_create_user_config=cognito.CfnUserPool.AdminCreateUserConfigProperty(
                allow_admin_create_user_only=not cognito_cfg.get("self_signup", True),
            ),
            policies=cognito.CfnUserPool.PoliciesProperty(
                password_policy=cognito.CfnUserPool.PasswordPolicyProperty(
                    minimum_length=cognito_cfg.get("password_min_length", 8),
                    require_lowercase=True,
                    require_uppercase=True,
                    require_numbers=True,
                    require_symbols=True,
                ),
            ),
        )
        self._user_pool.apply_removal_policy(RemovalPolicy.DESTROY)

        # Web App Client (SRP auth for end users)
        self._web_client = cognito.CfnUserPoolClient(
            self, "WebClient",
            user_pool_id=self._user_pool.ref,
            client_name=f"{project_name}-web-client",
            explicit_auth_flows=[
                "ALLOW_USER_SRP_AUTH",
                "ALLOW_USER_PASSWORD_AUTH",
                "ALLOW_REFRESH_TOKEN_AUTH",
            ],
            generate_secret=False,
        )

        # M2M Client (client credentials for service-to-service)
        self._m2m_client = cognito.CfnUserPoolClient(
            self, "M2MClient",
            user_pool_id=self._user_pool.ref,
            client_name=f"{project_name}-m2m-client",
            explicit_auth_flows=[
                "ALLOW_USER_PASSWORD_AUTH",
                "ALLOW_REFRESH_TOKEN_AUTH",
            ],
            generate_secret=True,
            allowed_o_auth_flows=["client_credentials"],
            allowed_o_auth_flows_user_pool_client=True,
            allowed_o_auth_scopes=["openid"],
        )

        # ---- DynamoDB Tables ----
        removal = RemovalPolicy.DESTROY if dynamo_cfg.get("removal_policy") == "DESTROY" else RemovalPolicy.RETAIN

        self._config_table = dynamodb.CfnTable(
            self, "ConfigTable",
            table_name=f"{project_name}-agent-config",
            billing_mode="PAY_PER_REQUEST",
            attribute_definitions=[
                dynamodb.CfnTable.AttributeDefinitionProperty(
                    attribute_name="agent_id", attribute_type="S",
                ),
            ],
            key_schema=[
                dynamodb.CfnTable.KeySchemaProperty(
                    attribute_name="agent_id", key_type="HASH",
                ),
            ],
        )
        self._config_table.apply_removal_policy(removal)

        self._metadata_table = dynamodb.CfnTable(
            self, "MetadataTable",
            table_name=f"{project_name}-agent-metadata",
            billing_mode="PAY_PER_REQUEST",
            attribute_definitions=[
                dynamodb.CfnTable.AttributeDefinitionProperty(
                    attribute_name="agent_id", attribute_type="S",
                ),
                dynamodb.CfnTable.AttributeDefinitionProperty(
                    attribute_name="timestamp", attribute_type="S",
                ),
            ],
            key_schema=[
                dynamodb.CfnTable.KeySchemaProperty(
                    attribute_name="agent_id", key_type="HASH",
                ),
                dynamodb.CfnTable.KeySchemaProperty(
                    attribute_name="timestamp", key_type="RANGE",
                ),
            ],
        )
        self._metadata_table.apply_removal_policy(removal)

        self._usage_table = dynamodb.CfnTable(
            self, "UsageTable",
            table_name=f"{project_name}-agent-usage",
            billing_mode="PAY_PER_REQUEST",
            attribute_definitions=[
                dynamodb.CfnTable.AttributeDefinitionProperty(
                    attribute_name="session_id", attribute_type="S",
                ),
                dynamodb.CfnTable.AttributeDefinitionProperty(
                    attribute_name="timestamp", attribute_type="S",
                ),
            ],
            key_schema=[
                dynamodb.CfnTable.KeySchemaProperty(
                    attribute_name="session_id", key_type="HASH",
                ),
                dynamodb.CfnTable.KeySchemaProperty(
                    attribute_name="timestamp", key_type="RANGE",
                ),
            ],
        )
        self._usage_table.apply_removal_policy(removal)

        # ---- S3 Artifacts Bucket (L2 for auto_delete_objects) ----
        s3_removal = RemovalPolicy.DESTROY if s3_cfg.get("removal_policy") == "DESTROY" else RemovalPolicy.RETAIN
        self._artifacts_bucket = s3.Bucket(
            self, "ArtifactsBucket",
            bucket_name=f"{project_name}-artifacts-{cdk.Aws.ACCOUNT_ID}",
            versioned=True,
            encryption=s3.BucketEncryption.S3_MANAGED,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=s3_removal,
            auto_delete_objects=s3_cfg.get("auto_delete_objects", True) if s3_removal == RemovalPolicy.DESTROY else False,
        )

        # ---- IAM Runtime Execution Role ----
        self._execution_role = iam.CfnRole(
            self, "ExecutionRole",
            role_name=f"{project_name}-runtime-execution-role",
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
            managed_policy_arns=[
                "arn:aws:iam::aws:policy/BedrockAgentCoreFullAccess",
            ],
            policies=[
                iam.CfnRole.PolicyProperty(
                    policy_name="RuntimePermissions",
                    policy_document={
                        "Version": "2012-10-17",
                        "Statement": [
                            {
                                "Sid": "ECRImageAccess",
                                "Effect": "Allow",
                                "Action": [
                                    "ecr:BatchGetImage",
                                    "ecr:GetDownloadUrlForLayer",
                                ],
                                "Resource": f"arn:aws:ecr:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:repository/*",
                            },
                            {
                                "Sid": "ECRTokenAccess",
                                "Effect": "Allow",
                                "Action": ["ecr:GetAuthorizationToken"],
                                "Resource": "*",
                            },
                            {
                                "Sid": "CloudWatchLogsCreate",
                                "Effect": "Allow",
                                "Action": ["logs:DescribeLogStreams", "logs:CreateLogGroup"],
                                "Resource": f"arn:aws:logs:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:log-group:/aws/bedrock-agentcore/runtimes/*",
                            },
                            {
                                "Sid": "CloudWatchLogsDescribe",
                                "Effect": "Allow",
                                "Action": ["logs:DescribeLogGroups"],
                                "Resource": f"arn:aws:logs:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:log-group:*",
                            },
                            {
                                "Sid": "CloudWatchLogsPut",
                                "Effect": "Allow",
                                "Action": ["logs:CreateLogStream", "logs:PutLogEvents"],
                                "Resource": f"arn:aws:logs:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:log-group:/aws/bedrock-agentcore/runtimes/*:log-stream:*",
                            },
                            {
                                "Sid": "XRayTracing",
                                "Effect": "Allow",
                                "Action": [
                                    "xray:PutTraceSegments",
                                    "xray:PutTelemetryRecords",
                                    "xray:GetSamplingRules",
                                    "xray:GetSamplingTargets",
                                ],
                                "Resource": "*",
                            },
                            {
                                "Sid": "CloudWatchMetrics",
                                "Effect": "Allow",
                                "Action": ["cloudwatch:PutMetricData"],
                                "Resource": "*",
                                "Condition": {
                                    "StringEquals": {"cloudwatch:namespace": "bedrock-agentcore"},
                                },
                            },
                            {
                                "Sid": "GetAgentAccessToken",
                                "Effect": "Allow",
                                "Action": [
                                    "bedrock-agentcore:GetWorkloadAccessToken",
                                    "bedrock-agentcore:GetWorkloadAccessTokenForJWT",
                                    "bedrock-agentcore:GetWorkloadAccessTokenForUserId",
                                ],
                                "Resource": [
                                    f"arn:aws:bedrock-agentcore:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:workload-identity-directory/default",
                                    f"arn:aws:bedrock-agentcore:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:workload-identity-directory/default/workload-identity/*",
                                ],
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
                ),
            ],
        )

        # ---- CfnOutput Exports ----
        cdk.CfnOutput(self, "UserPoolIdOutput",
            value=self._user_pool.ref,
            export_name=f"{project_name}-UserPoolId",
        )
        cdk.CfnOutput(self, "UserPoolClientIdOutput",
            value=self._web_client.ref,
            export_name=f"{project_name}-UserPoolClientId",
        )
        cdk.CfnOutput(self, "M2MClientIdOutput",
            value=self._m2m_client.ref,
            export_name=f"{project_name}-M2MClientId",
        )
        cdk.CfnOutput(self, "ExecutionRoleArnOutput",
            value=self._execution_role.attr_arn,
            export_name=f"{project_name}-ExecutionRoleArn",
        )
        cdk.CfnOutput(self, "ConfigTableNameOutput",
            value=self._config_table.ref,
            export_name=f"{project_name}-ConfigTableName",
        )
        cdk.CfnOutput(self, "MetadataTableNameOutput",
            value=self._metadata_table.ref,
            export_name=f"{project_name}-MetadataTableName",
        )
        cdk.CfnOutput(self, "UsageTableNameOutput",
            value=self._usage_table.ref,
            export_name=f"{project_name}-UsageTableName",
        )
        cdk.CfnOutput(self, "ArtifactsBucketArnOutput",
            value=self._artifacts_bucket.bucket_arn,
            export_name=f"{project_name}-ArtifactsBucketArn",
        )
        cdk.CfnOutput(self, "ArtifactsBucketNameOutput",
            value=self._artifacts_bucket.bucket_name,
            export_name=f"{project_name}-ArtifactsBucketName",
        )
