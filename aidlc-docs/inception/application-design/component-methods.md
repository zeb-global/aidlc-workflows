# Component Methods — AgentCore Infrastructure Scaffold

## Configuration Loader

### load_config(env: str) → dict
- Loads `config/{env}.yaml`, merges with `config/default.yaml`
- Returns merged config dict with stack enablement flags and parameters
- Supports `deployment_type` field: "docker" (default) or "zip" (direct code deploy)

### is_stack_enabled(config: dict, stack_name: str) → bool
- Checks if a given stack is enabled in the config
- Returns boolean

---

## FoundationStack

### __init__(scope, id, config)
- Creates Cognito User Pool with password policy, self-signup, email verification
- Creates web app client (SRP + auth code grant) and M2M client (client credentials)
- Creates DynamoDB tables (PAY_PER_REQUEST, DESTROY removal policy)
- Creates S3 artifacts bucket (DESTROY removal policy, auto-delete objects)
- Creates Runtime execution IAM role with confused deputy protection
- Adds policies: bedrock:InvokeModel, ecr:*, logs:*, xray:*, cloudwatch:PutMetricData, bedrock-agentcore:* (Memory)
- Exports all resource identifiers via CfnOutput

---

## MemoryGuardrailsStack

### __init__(scope, id, config, foundation_exports)
- Creates Memory execution IAM role (trusts bedrock-agentcore.amazonaws.com)
- Creates CfnMemory with strategies from config (summary, user_preference, semantic)
- Sets eventExpiryDuration from config (in DAYS, min 3, max 365 — note: CloudFormation uses days, Python SDK uses seconds)
- Creates CfnGuardrail with content filter config from YAML
- Creates CfnGuardrailVersion
- Exports MemoryId, GuardrailId, GuardrailVersion

---

## AgentRuntimeStack

### __init__(scope, id, config, foundation_exports, bedrock_exports)
- Creates ECR repository with lifecycle rules (maxImageCount from config)
- Creates S3 source bucket + BucketDeployment from agent/ directory
- Creates CodeBuild project (ARM64, privileged, buildspec for docker build+push)
- Creates AwsCustomResource to trigger CodeBuild
- Creates Lambda Waiter function (Python 3.12, 14min timeout, polls batch_get_builds)
- Creates Provider + CustomResource for build waiter
- Creates CfnRuntime with:
  - agentRuntimeName from config
  - roleArn from Foundation exports
  - networkConfiguration from config (PUBLIC default)
  - protocolConfiguration from config (HTTP default; supports HTTP, MCP, A2A, AGUI)
  - containerUri from ECR repo
  - environmentVariables: MEMORY_ID, GUARDRAIL_ID, GUARDRAIL_VERSION, MODEL_ID, AWS_REGION
  - authorizerConfiguration: customJwtAuthorizer with Cognito discovery URL
- Adds dependency: runtime depends on build waiter
- Creates CfnRuntimeEndpoint (DEFAULT)
- Exports RuntimeArn, RuntimeId

---

## GatewayPolicyIdentityStack

### __init__(scope, id, config, foundation_exports)
- Creates Gateway execution IAM role
- Creates CfnGateway with protocol config
- Creates CfnPolicyEngine
- Creates CfnPolicy with Cedar rules from config
- Wires PolicyEngine to Gateway via GatewayPolicyEngineConfiguration
- Creates CfnWorkloadIdentity
- Creates CfnOAuth2CredentialProvider (vendor from config)
- Creates CfnApiKeyCredentialProvider
- Creates CfnGatewayTarget for each tool in gateway/tools/ (reads tool_spec.json for schema)

---

## ToolsStack

### __init__(scope, id, config, foundation_exports)
- Creates CfnBrowserCustom with network config
- Creates CfnBrowserProfile
- Creates CfnCodeInterpreterCustom with network config
- Creates tool execution IAM roles

---

## ObservabilityEvaluationsStack

### __init__(scope, id, config, foundation_exports, runtime_exports)
- Creates CloudWatch log group (/aws/vendedlogs/bedrock-agentcore/runtime/{runtimeId})
- Creates APPLICATION_LOGS delivery: CfnDeliverySource → CfnDeliveryDestination (CWL) → CfnDelivery
- Creates TRACES delivery: CfnDeliverySource → CfnDeliveryDestination (XRAY) → CfnDelivery
- Creates S3 usage backup bucket
- Creates Firehose IAM role
- Creates Lambda transform function (parses USAGE_LOGS, writes to DynamoDB)
- Creates Firehose CfnDeliveryStream (S3 + Lambda transform)
- Creates USAGE_LOGS delivery: CfnDeliverySource → CfnDeliveryDestination (FH) → CfnDelivery
- Creates X-Ray Transaction Search custom resource (Lambda + Provider)
- Creates CfnEvaluator (LLM-as-a-Judge, level from config)
- Creates CfnOnlineEvaluationConfig (sampling rate from config)
- Creates evaluation execution IAM role
