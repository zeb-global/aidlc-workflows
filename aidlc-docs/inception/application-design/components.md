# Components — AgentCore Infrastructure Scaffold

## Stack Components

### 1. FoundationStack
**Purpose**: Base infrastructure shared across all other stacks. Rarely changes.

**Resources**:
- Amazon Cognito User Pool + app clients (web, M2M)
- DynamoDB tables (agent-config, agent-metadata, usage-tracking)
- S3 bucket (agent artifacts/documents)
- IAM Runtime execution role (with confused deputy protection)
- CfnOutputs for all exported values

**Exports**: UserPoolId, UserPoolClientId, M2MClientId, ExecutionRoleArn, ConfigTableName, MetadataTableName, UsageTableName, ArtifactsBucketArn

---

### 2. MemoryGuardrailsStack
**Purpose**: AgentCore Memory and Bedrock Guardrails for content filtering.

**Resources**:
- CfnMemory with configurable strategies (summary, user_preference, semantic)
- Memory execution IAM role (trusts bedrock-agentcore.amazonaws.com)
- CfnGuardrail with content filters
- CfnGuardrailVersion

**Exports**: MemoryId, GuardrailId, GuardrailVersion

---

### 3. AgentRuntimeStack
**Purpose**: Agent container build and AgentCore Runtime deployment. Most frequently deployed.

**Resources**:
- ECR Repository (with lifecycle rules)
- CodeBuild Project (ARM64, LinuxArmBuildImage)
- S3 bucket for source code upload
- Lambda Waiter custom resource (polls CodeBuild completion)
- CfnRuntime (with Cognito JWT authorizer, env vars from other stacks)
- CfnRuntimeEndpoint (DEFAULT + optional versioned endpoints)

**Imports**: ExecutionRoleArn, UserPoolId, UserPoolClientId, MemoryId, GuardrailId, GuardrailVersion

---

### 4. GatewayPolicyIdentityStack
**Purpose**: Tool access layer — Gateway for MCP tools, Policy for Cedar authorization, Identity for outbound OAuth2.

**Resources**:
- CfnGateway
- CfnGatewayTarget for Lambda tools (following gateway/tools/{tool_name}/ pattern with tool_spec.json per tool)
- CfnPolicyEngine
- CfnPolicy (Cedar rules)
- CfnWorkloadIdentity
- CfnOAuth2CredentialProvider
- CfnApiKeyCredentialProvider
- Gateway execution IAM role

**Imports**: ExecutionRoleArn (from Foundation)

---

### 5. ToolsStack
**Purpose**: Agent tools — Browser for web automation, Code Interpreter for sandboxed execution.

**Resources**:
- CfnBrowserCustom
- CfnBrowserProfile
- CfnCodeInterpreterCustom
- Supporting Lambda functions for custom tools
- Tool execution IAM roles

**Imports**: ExecutionRoleArn

---

### 6. ObservabilityEvaluationsStack
**Purpose**: Monitoring pipeline and quality evaluation. Deploys after Agent stack.

**Resources**:
- CfnDeliverySource + CfnDeliveryDestination + CfnDelivery (APPLICATION_LOGS → CloudWatch)
- CfnDeliverySource + CfnDeliveryDestination + CfnDelivery (TRACES → X-Ray)
- CfnDeliverySource + CfnDeliveryDestination + CfnDelivery (USAGE_LOGS → Firehose)
- Firehose DeliveryStream (→ S3 backup + Lambda transform → DynamoDB)
- Lambda transform function
- X-Ray Transaction Search custom resource
- CloudWatch log groups (/aws/vendedlogs/ prefix)
- CfnEvaluator (LLM-as-a-Judge)
- CfnOnlineEvaluationConfig
- Evaluation execution IAM role
- Firehose IAM role

**Imports**: RuntimeArn, RuntimeId, UsageTableName
