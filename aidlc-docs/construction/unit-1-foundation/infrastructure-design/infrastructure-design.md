# Infrastructure Design — Unit 1: Foundation

## Overview
FoundationStack provisions base infrastructure shared by all other stacks: authentication (Cognito), storage (DynamoDB, S3), and the Runtime execution IAM role. All resource identifiers are exported via CfnOutput for cross-stack consumption.

## Cognito User Pool

| Aspect | Configuration |
|---|---|
| Sign-in attribute | Email only |
| Self-signup | Enabled (configurable) |
| Email verification | Required |
| Password policy | Min 8 chars, requires uppercase, lowercase, numbers, symbols |
| MFA | OFF (scaffold default, configurable) |
| Removal policy | DESTROY |

### App Clients

| Client | Auth Flows (ExplicitAuthFlows) | OAuth Config | Purpose |
|---|---|---|---|
| Web App Client | ALLOW_USER_SRP_AUTH, ALLOW_USER_PASSWORD_AUTH, ALLOW_REFRESH_TOKEN_AUTH | — | End-user authentication |
| M2M Client | ALLOW_USER_PASSWORD_AUTH, ALLOW_REFRESH_TOKEN_AUTH | AllowedOAuthFlows: ["client_credentials"], GenerateSecret: true, AllowedOAuthFlowsUserPoolClient: true | Service-to-service auth |

### CDK Implementation
```python
# L1: CfnUserPool + CfnUserPoolClient (x2)
user_pool = cognito.CfnUserPool(self, "UserPool", ...)
web_client = cognito.CfnUserPoolClient(self, "WebClient", ...)
m2m_client = cognito.CfnUserPoolClient(self, "M2MClient", ...)
```

## DynamoDB Tables

### agent-config
| Attribute | Type | Role |
|---|---|---|
| agent_id | S | Partition key |

Stores agent configuration (model ID, system prompt, tool config). One item per agent.

### agent-metadata
| Attribute | Type | Role |
|---|---|---|
| agent_id | S | Partition key |
| timestamp | S | Sort key (ISO 8601) |

Stores agent metadata events (deployments, config changes). Time-series per agent.

### agent-usage
| Attribute | Type | Role |
|---|---|---|
| session_id | S | Partition key |
| timestamp | S | Sort key (ISO 8601) |

Stores usage tracking records. Populated by Firehose Lambda transform (Unit 6). Time-series per session.

### Common Table Settings
- Billing: PAY_PER_REQUEST (on-demand)
- Removal policy: DESTROY (configurable)
- Point-in-time recovery: Disabled (scaffold default)
- Table name prefix: `{project_name}-` for uniqueness

### CDK Implementation
```python
# L1: CfnTable (x3)
config_table = dynamodb.CfnTable(self, "ConfigTable", ...)
metadata_table = dynamodb.CfnTable(self, "MetadataTable", ...)
usage_table = dynamodb.CfnTable(self, "UsageTable", ...)
```

## S3 Artifacts Bucket

| Aspect | Configuration |
|---|---|
| Bucket name | `{project_name}-artifacts-{account_id}` |
| Versioning | Enabled |
| Encryption | SSE-S3 (AES256) |
| Public access | All blocked |
| Removal policy | DESTROY |
| Auto-delete objects | True (for clean teardown) |

### CDK Implementation
```python
# L1: CfnBucket
artifacts_bucket = s3.CfnBucket(self, "ArtifactsBucket", ...)
```

Note: auto_delete_objects requires an L2 construct or custom resource. For L1, we use a DeletionPolicy of Delete and accept that non-empty buckets will block stack deletion. Alternatively, use the L2 `Bucket` construct just for this resource.

**Decision**: Use L2 `s3.Bucket` for the artifacts bucket only (auto_delete_objects support). All other resources remain L1.

## IAM Runtime Execution Role

### Trust Policy
```json
{
  "Effect": "Allow",
  "Principal": { "Service": "bedrock-agentcore.amazonaws.com" },
  "Action": "sts:AssumeRole",
  "Condition": {
    "StringEquals": { "aws:SourceAccount": "{account_id}" },
    "ArnLike": { "aws:SourceArn": "arn:aws:bedrock-agentcore:{region}:{account_id}:*" }
  }
}
```

### Managed Policy
- `arn:aws:iam::aws:policy/BedrockAgentCoreFullAccess`

### Inline Policies (scoped per official AWS docs)

The official docs split permissions into scoped statements. Our implementation follows this pattern:

| Sid | Actions | Resource | Purpose |
|---|---|---|---|
| ECRImageAccess | ecr:BatchGetImage, ecr:GetDownloadUrlForLayer | `arn:aws:ecr:{region}:{account}:repository/*` | Pull container images |
| ECRTokenAccess | ecr:GetAuthorizationToken | * | ECR auth |
| CloudWatchLogsCreate | logs:DescribeLogStreams, logs:CreateLogGroup | `arn:aws:logs:{region}:{account}:log-group:/aws/bedrock-agentcore/runtimes/*` | Create log groups |
| CloudWatchLogsDescribe | logs:DescribeLogGroups | `arn:aws:logs:{region}:{account}:log-group:*` | Describe log groups |
| CloudWatchLogsPut | logs:CreateLogStream, logs:PutLogEvents | `arn:aws:logs:{region}:{account}:log-group:/aws/bedrock-agentcore/runtimes/*:log-stream:*` | Write log events |
| XRayTracing | xray:PutTraceSegments, xray:PutTelemetryRecords, xray:GetSamplingRules, xray:GetSamplingTargets | * | Distributed tracing |
| CloudWatchMetrics | cloudwatch:PutMetricData | * (condition: namespace=bedrock-agentcore) | Runtime metrics |
| GetAgentAccessToken | bedrock-agentcore:GetWorkloadAccessToken, GetWorkloadAccessTokenForJWT, GetWorkloadAccessTokenForUserId | `arn:aws:bedrock-agentcore:{region}:{account}:workload-identity-directory/default`, `...default/workload-identity/*` | AgentCore Identity |
| BedrockModelInvocation | bedrock:InvokeModel, bedrock:InvokeModelWithResponseStream | `arn:aws:bedrock:*::foundation-model/*`, `arn:aws:bedrock:{region}:{account}:*` | Model access |

Note: IAM policy resource ARNs use `{region}` and `{account}` placeholders — resolved at synth time via `cdk.Aws.REGION` and `cdk.Aws.ACCOUNT_ID`. ECR uses `repository/*` (matches official docs) since the specific repo is created in Unit 3.

## CfnOutput Exports

| Export Name | Value | Consumed By |
|---|---|---|
| `{project_name}-UserPoolId` | User Pool ID | Unit 3 (Runtime auth) |
| `{project_name}-UserPoolClientId` | Web client ID | Unit 3 (Runtime auth) |
| `{project_name}-M2MClientId` | M2M client ID | Available for service auth |
| `{project_name}-ExecutionRoleArn` | Runtime execution role ARN | Units 3, 4, 5 |
| `{project_name}-ConfigTableName` | Config table name | Available for agent code |
| `{project_name}-MetadataTableName` | Metadata table name | Available for agent code |
| `{project_name}-UsageTableName` | Usage table name | Unit 6 (Firehose transform) |
| `{project_name}-ArtifactsBucketArn` | Artifacts bucket ARN | Available for agent code |

## Stack Constructor Signature
```python
class FoundationStack(cdk.Stack):
    def __init__(self, scope, id, *, config: dict, **kwargs):
        super().__init__(scope, id, **kwargs)
        # Resource creation follows
```

## Validation Criteria
- `cdk synth FoundationStack` succeeds
- Snapshot test passes
- All 8 CfnOutputs present in synthesized template
- Confused deputy conditions present on IAM role trust policy
- DynamoDB tables use PAY_PER_REQUEST billing
- S3 bucket blocks all public access
