# Requirements: Amazon Bedrock AgentCore Infrastructure Scaffold

## Intent Analysis

- **User Request**: Build an AgentCore scaffold for infra that can be reused easily to build a comprehensive fullstack AgentCore implementation
- **Request Type**: New Project (Greenfield)
- **Scope Estimate**: Multiple Components — monorepo with pluggable CDK stacks covering AgentCore services
- **Complexity Estimate**: Moderate — IaC scaffold leveraging AWS managed services with proven reference patterns
- **Depth**: Standard

---

## AgentCore Platform Context

Amazon Bedrock AgentCore (GA October 2025) provides 9 managed services. The scaffold must be grounded in the actual CloudFormation resource types (definitive list from AWS::BedrockAgentCore namespace):

| CloudFormation Resource Type | AgentCore Service | CDK L1 Class | CDK L2 (alpha) |
|---|---|---|---|
| AWS::BedrockAgentCore::Runtime | Runtime | CfnRuntime | Runtime |
| AWS::BedrockAgentCore::RuntimeEndpoint | Runtime | CfnRuntimeEndpoint | Runtime.addEndpoint() |
| AWS::BedrockAgentCore::Memory | Memory | CfnMemory | Memory |
| AWS::BedrockAgentCore::Gateway | Gateway | CfnGateway | Gateway |
| AWS::BedrockAgentCore::GatewayTarget | Gateway | CfnGatewayTarget | GatewayTarget |
| AWS::BedrockAgentCore::WorkloadIdentity | Identity | CfnWorkloadIdentity | — |
| AWS::BedrockAgentCore::OAuth2CredentialProvider | Identity | CfnOAuth2CredentialProvider | — |
| AWS::BedrockAgentCore::ApiKeyCredentialProvider | Identity | CfnApiKeyCredentialProvider | — |
| AWS::BedrockAgentCore::BrowserCustom | Browser | CfnBrowserCustom | Browser |
| AWS::BedrockAgentCore::BrowserProfile | Browser | CfnBrowserProfile | — |
| AWS::BedrockAgentCore::CodeInterpreterCustom | Code Interpreter | CfnCodeInterpreterCustom | CodeInterpreter |
| AWS::BedrockAgentCore::PolicyEngine | Policy | CfnPolicyEngine | — |
| AWS::BedrockAgentCore::Policy | Policy | CfnPolicy | — |
| AWS::BedrockAgentCore::Evaluator | Evaluations | CfnEvaluator | — |
| AWS::BedrockAgentCore::OnlineEvaluationConfig | Evaluations | CfnOnlineEvaluationConfig | — |

**Observability**: No dedicated CloudFormation resource type. Configured via CloudWatch Vended Logs delivery resources (CfnDeliverySource/CfnDeliveryDestination/CfnDelivery from aws_cdk.aws_logs) + X-Ray.

### Key Design Constraints (from reference implementations):
- Runtime containers MUST target ARM64 (CodeBuild must use LinuxArmBuildImage)
- Lambda Waiter pattern required for CodeBuild → Runtime deployment dependency
- Observability uses 3 log delivery types: APPLICATION_LOGS → CloudWatch, USAGE_LOGS → Firehose, TRACES → X-Ray
- Identity has two aspects:
  - Inbound auth: Runtime authorizerConfiguration (Cognito JWT, OAuth, IAM)
  - Outbound auth: WorkloadIdentity + OAuth2CredentialProvider/ApiKeyCredentialProvider for tool access
- Policy = PolicyEngine (container) + Policy (Cedar rules), integrates with Gateway via GatewayPolicyEngineConfiguration
- Browser resource is BrowserCustom (not CfnBrowser), with optional BrowserProfile
- Code Interpreter resource is CodeInterpreterCustom (not CfnCodeInterpreter)
- Evaluations DO have CloudFormation support: Evaluator + OnlineEvaluationConfig
- OAuth2CredentialProvider supports 24+ vendors (Google, GitHub, Slack, Salesforce, Microsoft, Atlassian, etc.)

---

## Functional Requirements

### FR-01: Monorepo Structure
The scaffold MUST be organized as a Python monorepo with pluggable CDK stacks following a 6-stack architecture pattern: Foundation, Memory/Guardrails, Agent/Runtime, Gateway/Policy/Identity, Tools, Observability/Evaluations.

### FR-02: Foundation Stack Module
The scaffold MUST include a Foundation stack that provisions:
- Amazon Cognito User Pool (for inbound user authentication via Runtime authorizerConfiguration)
- Cognito app clients (web app + M2M)
- DynamoDB tables (agent config, metadata, usage tracking)
- IAM execution role for AgentCore Runtime (with confused deputy protection via SourceAccount + SourceArn conditions)
- S3 buckets for artifacts/documents

### FR-03: Bedrock Stack Module
The scaffold MUST include a Bedrock stack that provisions:
- AgentCore Memory (CfnMemory) with configurable strategies (summary, user preference, semantic)
- Bedrock Guardrails (CfnGuardrail + CfnGuardrailVersion) for content filtering
- Memory execution IAM role (separate from Runtime execution role)

### FR-04: Agent Stack Module
The scaffold MUST include an Agent stack that provisions:
- ECR repository for agent container images
- CodeBuild project (ARM64 via LinuxArmBuildImage) for building agent containers
- Lambda Waiter custom resource for build completion polling
- AgentCore Runtime (CfnRuntime) with:
  - Cognito JWT authorizer configuration (referencing Foundation stack)
  - Environment variables injected from Bedrock stack (Memory ID, Guardrail ID, Model ID)
  - Public network mode (default, VPC-configurable)
- RuntimeEndpoint (CfnRuntimeEndpoint) for versioned deployment endpoints

### FR-05: Gateway and Policy Module
The scaffold MUST include a CDK module that provisions:
- AgentCore Gateway (CfnGateway) for MCP-compatible tool access
- Gateway Targets (CfnGatewayTarget) for Lambda functions and API endpoints
- PolicyEngine (CfnPolicyEngine) as the Cedar authorization container
- Policy (CfnPolicy) with Cedar authorization rules
- Gateway integration with PolicyEngine via GatewayPolicyEngineConfiguration

### FR-06: Identity Module (Outbound Auth)
The scaffold MUST include a CDK module that provisions:
- AgentCore WorkloadIdentity (CfnWorkloadIdentity) for OAuth2-based outbound authentication
- OAuth2CredentialProvider (CfnOAuth2CredentialProvider) for third-party tool access (supports Google, GitHub, Slack, Salesforce, Microsoft, Atlassian, etc.)
- ApiKeyCredentialProvider (CfnApiKeyCredentialProvider) for API key-based tool access

### FR-07: Tools Module
The scaffold MUST include a CDK module that provisions:
- AgentCore Code Interpreter (CfnCodeInterpreterCustom) for sandboxed code execution
- AgentCore Browser (CfnBrowserCustom) for web automation
- BrowserProfile (CfnBrowserProfile) for browser configuration
- Supporting Lambda functions for custom tool implementations

### FR-08: Observability Module
The scaffold MUST include a CDK module that provisions the observability pipeline:
- CloudWatch Vended Logs delivery for APPLICATION_LOGS (CfnDeliverySource → CfnDeliveryDestination → CfnDelivery from aws_cdk.aws_logs)
- X-Ray trace delivery for TRACES (deliveryDestinationType: XRAY)
- Firehose delivery stream for USAGE_LOGS → DynamoDB (with Lambda transform)
- X-Ray Transaction Search configuration (via Lambda-backed custom resource)
- S3 backup bucket for usage logs with Hive-format partitioning

### FR-09: Evaluations Module
The scaffold MUST include a CDK module that provisions:
- Evaluator (CfnEvaluator) for LLM-as-a-Judge quality assessment (supports TOOL_CALL, TRACE, SESSION levels)
- OnlineEvaluationConfig (CfnOnlineEvaluationConfig) for continuous production monitoring
- Evaluation execution IAM role

### FR-10: Module Toggle Configuration
Each stack/module MUST be independently enable/disable-able via a central configuration file (YAML or Python dict) so deployments can pick only the stacks they need.

### FR-11: CDK App Entry Point
The scaffold MUST include a top-level CDK app (`app.py`) that:
- Reads module configuration
- Instantiates only enabled stacks
- Passes cross-stack references via CfnOutput + Fn.importValue

### FR-12: Agent Code Scaffold
The scaffold MUST include a minimal agent code directory (`agent/`) with:
- Dockerfile (ARM64, with OpenTelemetry auto-instrumentation via aws-opentelemetry-distro)
- Requirements file
- Minimal Strands/framework-agnostic agent entry point
- Health check endpoint

---

## Non-Functional Requirements

### NFR-01: Reusability
All CDK stacks MUST be designed as self-contained, composable modules that can be used independently or together. Cross-stack dependencies use CfnOutput/Fn.importValue.

### NFR-02: Configuration-Driven
Stack enablement and parameters MUST be driven by a central config file, not hardcoded in stack definitions.

### NFR-03: CDK Best Practices
The scaffold MUST follow CDK Python best practices:
- Constructs in `constructs/` subdirectory
- Stacks in `stacks/` subdirectory
- Lambda handlers in `handler/` subdirectories of their defining construct
- Snake_case filenames
- pytest for testing
- L1 constructs (CfnXxx) for production stability

### NFR-04: Single Account/Region
Initial scaffold targets single AWS account, single region. Structure should not preclude multi-env extension.

### NFR-05: Backend Only
Frontend is out of scope. The scaffold covers backend infrastructure only.

### NFR-06: Proven Patterns
The scaffold MUST follow proven AgentCore deployment patterns:
- 6-stack architecture adapted from 4-stack pattern (Foundation → Memory/Guardrails → Agent/Runtime → {Gateway/Policy/Identity | Tools | Observability/Evaluations})
- ARM64 container builds via CodeBuild
- Lambda Waiter for CodeBuild dependencies
- Vended Logs for observability (APPLICATION_LOGS, USAGE_LOGS, TRACES)
- Confused deputy protection on IAM roles (SourceAccount + SourceArn)

---

## Technical Decisions

| Decision | Choice | Rationale |
|---|---|---|
| IaC Tool | AWS CDK (Python) | Composable constructs, native AWS, matches AgentCore SDK |
| CDK Construct Level | L1 (CfnXxx) primary | L1 for production stability, L2 still alpha |
| Project Structure | Monorepo with pluggable stacks | Fast iteration, atomic changes, single team |
| Stack Pattern | 6-stack architecture | Adapted from 4-stack pattern for toggleable modularity |
| Inbound Auth | Runtime authorizerConfiguration + Cognito JWT | Native AgentCore pattern |
| Outbound Auth | WorkloadIdentity + OAuth2CredentialProvider + ApiKeyCredentialProvider | Full AgentCore Identity for tool access |
| Data Storage | DynamoDB + AgentCore Memory | DynamoDB for config/metadata/usage, Memory for agent context |
| Observability | CloudWatch Vended Logs + X-Ray + Firehose | Native AgentCore observability pipeline |
| Evaluations | CfnEvaluator + CfnOnlineEvaluationConfig | Full CloudFormation support confirmed |
| Policy | CfnPolicyEngine + CfnPolicy + Gateway integration | Cedar-based authorization |
| Container Architecture | ARM64 | Required by AgentCore Runtime |
| Deployment | Single account, single region | Scaffold simplicity |

---

## Extension Configuration

| Extension | Enabled | Mode | Decided At |
|---|---|---|---|
| Security Baseline | No | — | Requirements Analysis |
| Property-Based Testing | Yes | Partial (PBT-02, PBT-03, PBT-07, PBT-08, PBT-09 enforced) | Requirements Analysis |

---

## Out of Scope
- Frontend / UI components
- Multi-account / multi-region deployment
- Production hardening (WAF, advanced networking, compliance controls)
- CI/CD pipeline definition
- Agent application business logic (prompts, tool implementations, workflows)
