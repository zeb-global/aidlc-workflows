# Application Design — AgentCore Infrastructure Scaffold (Consolidated)

## Architecture Overview

A Python CDK monorepo with 6 toggleable stacks provisioning Amazon Bedrock AgentCore services. Uses L1 constructs directly, YAML-driven configuration, and hybrid IAM role strategy. Agent code scaffold targets Strands Agents framework.

## Design Decisions

| Decision | Choice |
|---|---|
| Stack organization | 6-stack: Foundation, Memory/Guardrails, Agent/Runtime, Gateway/Policy/Identity, Tools, Observability/Evaluations |
| Module toggle | YAML config file (config/default.yaml, env-specific overrides) |
| IAM roles | Hybrid — shared Runtime execution role in Foundation, service-specific roles in own stacks |
| Construct abstraction | Direct L1 (CfnXxx) usage in stacks, no wrapper constructs |
| Agent framework | Strands Agents (AWS-native, tight AgentCore integration) |

## Stack Architecture

### 1. FoundationStack (base, rarely changes)
Cognito User Pool + clients, DynamoDB tables, S3 bucket, Runtime execution IAM role (confused deputy protection). Exports all shared resource identifiers.

### 2. MemoryGuardrailsStack (depends on Foundation)
CfnMemory with configurable strategies, CfnGuardrail + CfnGuardrailVersion, Memory execution IAM role.

### 3. AgentRuntimeStack (depends on Foundation + Memory/Guardrails)
ECR repo, CodeBuild (ARM64), Lambda Waiter, CfnRuntime (Cognito JWT auth, env vars from other stacks), CfnRuntimeEndpoint.

### 4. GatewayPolicyIdentityStack (depends on Foundation only)
CfnGateway, CfnGatewayTarget, CfnPolicyEngine, CfnPolicy (Cedar), CfnWorkloadIdentity, CfnOAuth2CredentialProvider, CfnApiKeyCredentialProvider.

### 5. ToolsStack (depends on Foundation only)
CfnBrowserCustom, CfnBrowserProfile, CfnCodeInterpreterCustom, tool Lambda functions.

### 6. ObservabilityEvaluationsStack (depends on Foundation + Agent)
Vended Logs delivery (APPLICATION_LOGS → CloudWatch, TRACES → X-Ray, USAGE_LOGS → Firehose → DynamoDB), X-Ray Transaction Search, CfnEvaluator, CfnOnlineEvaluationConfig.

## Deploy Order
```
Foundation → { Memory/Guardrails | Gateway/Policy/Identity | Tools } → Agent/Runtime → Observability/Evaluations
```

## Cross-Stack Communication
All via CfnOutput + Fn.import_value. Stack name prefix on export names for uniqueness.

## Project Structure
```
agentcore-scaffold/
  app.py                          # CDK app entry point
  config/
    default.yaml                  # Default stack config (docker + zip deployment types)
  stacks/
    foundation_stack.py
    memory_guardrails_stack.py
    agent_runtime_stack.py
    gateway_policy_identity_stack.py
    tools_stack.py
    observability_evaluations_stack.py
  constructs/
    build_waiter/
      handler/index.py            # Lambda Waiter for CodeBuild
    usage_transform/
      handler/index.py            # Firehose → DynamoDB transform
    xray_setup/
      handler/index.py            # X-Ray Transaction Search config
  agent/
    Dockerfile                    # ARM64, OTel auto-instrumentation
    requirements.txt
    my_agent/__init__.py          # Strands agent entry point
  gateway/
    tools/
      sample_tool/
        sample_tool_lambda.py     # Lambda handler
        tool_spec.json            # MCP tool schema definition
  vibe-context/
    AGENTS.md                     # Rules for AI coding assistants
    coding-conventions.md         # Project coding conventions
  tests/
    test_foundation_stack.py
    test_memory_guardrails_stack.py
    test_agent_runtime_stack.py
    test_gateway_policy_identity_stack.py
    test_tools_stack.py
    test_observability_evaluations_stack.py
  pyproject.toml
  cdk.json
  README.md
```

## Detailed Artifacts
- [components.md](components.md) — Stack components and resources
- [component-methods.md](component-methods.md) — Stack constructors and method signatures
- [services.md](services.md) — Stack orchestration and dependency wiring
- [component-dependency.md](component-dependency.md) — Dependency matrix and deploy order
