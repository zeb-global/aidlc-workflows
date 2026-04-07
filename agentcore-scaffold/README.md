# AgentCore Infrastructure Scaffold

AWS CDK (Python) monorepo for provisioning Amazon Bedrock AgentCore services.
6 toggleable stacks covering all 15 AgentCore CloudFormation resource types.

## Quick Start

```bash
# Install uv (if not already installed)
pip install uv

# Create virtual environment and install dependencies
uv sync --extra dev

# Configure your AWS account
export CDK_DEFAULT_ACCOUNT=123456789012
export CDK_DEFAULT_REGION=us-east-1

# Edit config — set your model ID
# config/default.yaml → stacks.agent_runtime.model_id

# Synthesize CloudFormation templates
uv run cdk synth

# Deploy all enabled stacks
uv run cdk deploy --all
```

## Configuration

All stack parameters are in `config/default.yaml`. Create environment
overrides (e.g., `config/prod.yaml`) and set `CDK_ENV=prod`.

Each stack can be independently enabled/disabled:

```yaml
stacks:
  foundation:
    enabled: true    # Required base stack
  memory_guardrails:
    enabled: true    # AgentCore Memory + Bedrock Guardrails
  agent_runtime:
    enabled: true    # ECR, CodeBuild, AgentCore Runtime
  gateway_policy_identity:
    enabled: true    # Gateway, Policy, Identity providers
  tools:
    enabled: true    # Browser, Code Interpreter
  observability_evaluations:
    enabled: true    # Vended Logs, X-Ray, Evaluator
```

## Stacks

| Stack | Resources | Depends On |
|---|---|---|
| Foundation | Cognito, DynamoDB, S3, IAM | — |
| Memory/Guardrails | CfnMemory, CfnGuardrail | Foundation |
| Agent Runtime | ECR, CodeBuild, CfnRuntime, CfnRuntimeEndpoint | Foundation, Memory |
| Gateway/Policy/Identity | CfnGateway, CfnPolicyEngine, CfnWorkloadIdentity | Foundation |
| Tools | CfnBrowserCustom, CfnCodeInterpreterCustom | Foundation |
| Observability/Evaluations | Vended Logs, Firehose, CfnEvaluator | Foundation, Agent |

## Agent Code

The `agent/` directory contains a minimal Strands agent with BedrockAgentCoreApp
wrapper. Build and deploy via the Agent Runtime stack's CodeBuild project.

## Testing

```bash
uv run pytest -q
```

## Cleanup

```bash
uv run cdk destroy --all
```
