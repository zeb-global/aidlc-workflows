# Units of Work — AgentCore Infrastructure Scaffold

## Unit 0: Scaffold Core
**Type**: Project scaffolding (no CDK stack)
**Responsibility**: Project structure, configuration system, agent code scaffold, gateway tools template, AI assistant context

**Deliverables**:
- `pyproject.toml` — Python project with CDK + pytest dependencies
- `cdk.json` — CDK app configuration
- `app.py` — CDK app entry point with config-driven stack instantiation
- `config/default.yaml` — Default YAML config with all stacks toggleable
- `stacks/__init__.py` — Stacks package
- `constructs/__init__.py` — Constructs package
- `agent/Dockerfile` — ARM64 container with OTel auto-instrumentation
- `agent/requirements.txt` — Strands Agents + dependencies
- `agent/my_agent/__init__.py` — Minimal Strands agent entry point
- `gateway/tools/sample_tool/sample_tool_lambda.py` — Sample Lambda tool handler
- `gateway/tools/sample_tool/tool_spec.json` — MCP tool schema
- `vibe-context/AGENTS.md` — AI assistant rules
- `vibe-context/coding-conventions.md` — Coding conventions
- `tests/__init__.py` — Tests package
- `README.md` — Project documentation

**Validation**: `cdk synth` succeeds with all stacks disabled (empty app)

---

## Unit 1: Foundation
**Type**: CDK Stack (FoundationStack)
**Responsibility**: Base infrastructure — auth, storage, IAM, artifacts

**Deliverables**:
- `stacks/foundation_stack.py` — Cognito, DynamoDB, S3, IAM execution role
- `tests/test_foundation_stack.py` — Snapshot + assertion tests

**CloudFormation Resources**: AWS::Cognito::UserPool, AWS::Cognito::UserPoolClient, AWS::DynamoDB::Table (x3), AWS::S3::Bucket, AWS::IAM::Role
**Exports**: UserPoolId, UserPoolClientId, M2MClientId, ExecutionRoleArn, ConfigTableName, MetadataTableName, UsageTableName, ArtifactsBucketArn

**Validation**: `cdk synth FoundationStack` succeeds, snapshot test passes

---

## Unit 2: Memory & Guardrails
**Type**: CDK Stack (MemoryGuardrailsStack)
**Responsibility**: AgentCore Memory and Bedrock content filtering

**Deliverables**:
- `stacks/memory_guardrails_stack.py` — CfnMemory, CfnGuardrail, CfnGuardrailVersion, Memory IAM role
- `tests/test_memory_guardrails_stack.py` — Snapshot + assertion tests

**CloudFormation Resources**: AWS::BedrockAgentCore::Memory, AWS::Bedrock::Guardrail, AWS::Bedrock::GuardrailVersion, AWS::IAM::Role
**Exports**: MemoryId, GuardrailId, GuardrailVersion

**Validation**: `cdk synth MemoryGuardrailsStack` succeeds

---

## Unit 3: Agent Runtime
**Type**: CDK Stack (AgentRuntimeStack)
**Responsibility**: Container build pipeline and AgentCore Runtime deployment

**Deliverables**:
- `stacks/agent_runtime_stack.py` — ECR, CodeBuild (ARM64), Lambda Waiter, CfnRuntime, CfnRuntimeEndpoint
- `constructs/build_waiter/handler/index.py` — Lambda Waiter function
- `tests/test_agent_runtime_stack.py` — Snapshot + assertion tests

**CloudFormation Resources**: AWS::ECR::Repository, AWS::CodeBuild::Project, AWS::Lambda::Function (waiter), AWS::CloudFormation::CustomResource, AWS::BedrockAgentCore::Runtime, AWS::BedrockAgentCore::RuntimeEndpoint, AWS::S3::Bucket (source), AWS::IAM::Role (CodeBuild)
**Imports**: (from Foundation) ExecutionRoleArn, UserPoolId, UserPoolClientId; (from Memory/Guardrails) MemoryId, GuardrailId, GuardrailVersion
**Exports**: RuntimeArn, RuntimeId

**Validation**: `cdk synth AgentRuntimeStack` succeeds

---

## Unit 4: Gateway, Policy & Identity
**Type**: CDK Stack (GatewayPolicyIdentityStack)
**Responsibility**: Tool access, Cedar authorization, outbound OAuth2 identity

**Deliverables**:
- `stacks/gateway_policy_identity_stack.py` — CfnGateway, CfnGatewayTarget, CfnPolicyEngine, CfnPolicy, CfnWorkloadIdentity, CfnOAuth2CredentialProvider, CfnApiKeyCredentialProvider
- `tests/test_gateway_policy_identity_stack.py` — Snapshot + assertion tests

**CloudFormation Resources**: AWS::BedrockAgentCore::Gateway, AWS::BedrockAgentCore::GatewayTarget, AWS::BedrockAgentCore::PolicyEngine, AWS::BedrockAgentCore::Policy, AWS::BedrockAgentCore::WorkloadIdentity, AWS::BedrockAgentCore::OAuth2CredentialProvider, AWS::BedrockAgentCore::ApiKeyCredentialProvider, AWS::IAM::Role
**Imports**: (from Foundation) ExecutionRoleArn
**Exports**: GatewayId, PolicyEngineId

**Validation**: `cdk synth GatewayPolicyIdentityStack` succeeds

---

## Unit 5: Tools
**Type**: CDK Stack (ToolsStack)
**Responsibility**: Browser automation and sandboxed code execution

**Deliverables**:
- `stacks/tools_stack.py` — CfnBrowserCustom, CfnBrowserProfile, CfnCodeInterpreterCustom
- `tests/test_tools_stack.py` — Snapshot + assertion tests

**CloudFormation Resources**: AWS::BedrockAgentCore::BrowserCustom, AWS::BedrockAgentCore::BrowserProfile, AWS::BedrockAgentCore::CodeInterpreterCustom, AWS::IAM::Role
**Imports**: (from Foundation) ExecutionRoleArn

**Validation**: `cdk synth ToolsStack` succeeds

---

## Unit 6: Observability & Evaluations
**Type**: CDK Stack (ObservabilityEvaluationsStack)
**Responsibility**: Monitoring pipeline, usage tracking, agent quality evaluation

**Deliverables**:
- `stacks/observability_evaluations_stack.py` — Vended Logs delivery, Firehose, X-Ray config, CfnEvaluator, CfnOnlineEvaluationConfig
- `constructs/usage_transform/handler/index.py` — Firehose → DynamoDB Lambda transform
- `constructs/xray_setup/handler/index.py` — X-Ray Transaction Search custom resource
- `tests/test_observability_evaluations_stack.py` — Snapshot + assertion tests

**CloudFormation Resources**: AWS::Logs::DeliverySource (x3), AWS::Logs::DeliveryDestination (x3), AWS::Logs::Delivery (x3), AWS::KinesisFirehose::DeliveryStream, AWS::Lambda::Function (x2), AWS::Logs::LogGroup, AWS::S3::Bucket, AWS::BedrockAgentCore::Evaluator, AWS::BedrockAgentCore::OnlineEvaluationConfig, AWS::IAM::Role (x3)
**Imports**: (from Foundation) UsageTableName; (from Agent) RuntimeArn, RuntimeId

**Validation**: `cdk synth ObservabilityEvaluationsStack` succeeds

---

## Implementation Order
```
Unit 0 (Scaffold Core) → Unit 1 (Foundation) → Unit 2, 4, 5 (parallel) → Unit 3 (Agent Runtime, needs Unit 2) → Unit 6 (Observability, needs Unit 3)
```

## CloudFormation Resource Coverage
All 15 AWS::BedrockAgentCore resource types are covered:
- [x] Runtime (Unit 3)
- [x] RuntimeEndpoint (Unit 3)
- [x] Memory (Unit 2)
- [x] Gateway (Unit 4)
- [x] GatewayTarget (Unit 4)
- [x] WorkloadIdentity (Unit 4)
- [x] OAuth2CredentialProvider (Unit 4)
- [x] ApiKeyCredentialProvider (Unit 4)
- [x] BrowserCustom (Unit 5)
- [x] BrowserProfile (Unit 5)
- [x] CodeInterpreterCustom (Unit 5)
- [x] PolicyEngine (Unit 4)
- [x] Policy (Unit 4)
- [x] Evaluator (Unit 6)
- [x] OnlineEvaluationConfig (Unit 6)
