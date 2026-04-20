# AgentCore Infrastructure Scaffold

AWS CDK (Python) project for provisioning Amazon Bedrock AgentCore services.
Six toggleable stacks covering all 15 AgentCore CloudFormation resource types.

## Prerequisites

- **Python 3.12+** — [python.org/downloads](https://www.python.org/downloads/)
- **uv** (Python package manager) — install with `pip install uv` or `brew install uv`
- **AWS CDK CLI** — `npm install -g aws-cdk` (requires Node.js 18+)
- **AWS CLI** — configured with credentials that have permissions to deploy CloudFormation, IAM, Lambda, ECR, Cognito, DynamoDB, S3, and Bedrock resources
- **Docker** — required for the Agent Runtime stack (builds and pushes a container image to ECR)

## Quick Start

```bash
# 1. Move into the project directory
cd agentcore-scaffold

# 2. Create virtual environment and install all dependencies (including dev/test)
uv sync --extra dev

# 3. Set your AWS account and region
export CDK_DEFAULT_ACCOUNT=123456789012
export CDK_DEFAULT_REGION=us-east-1

# 4. Edit config/default.yaml — at minimum, set a valid model ID:
#    stacks.agent_runtime.model_id  (replace "CHANGE_ME")

# 5. Bootstrap CDK in your account/region (one-time per account+region)
uv run cdk bootstrap

# 6. Synthesize CloudFormation templates (validates everything compiles)
uv run cdk synth

# 7. Deploy all enabled stacks
uv run cdk deploy --all
```

## Project Structure

```
agentcore-scaffold/
├── app.py                          # CDK app entry point
├── cdk.json                        # CDK CLI configuration
├── pyproject.toml                  # Python project metadata and dependencies
├── config/
│   ├── __init__.py                 # Config loader (YAML merge logic)
│   └── default.yaml                # Default configuration for all stacks
├── stacks/
│   ├── foundation_stack.py         # Cognito, DynamoDB, S3, IAM
│   ├── memory_guardrails_stack.py  # AgentCore Memory + Bedrock Guardrails
│   ├── agent_runtime_stack.py      # ECR, CodeBuild, AgentCore Runtime + Endpoint
│   ├── gateway_policy_identity_stack.py  # Gateway, Policy Engine, Workload Identity
│   ├── tools_stack.py              # Browser, Code Interpreter
│   └── observability_evaluations_stack.py  # Vended Logs, Firehose, Evaluator
├── custom_constructs/
│   └── build_waiter/               # Custom resource for CodeBuild wait logic
├── agent/
│   ├── Dockerfile                  # Container image for the agent runtime
│   ├── requirements.txt            # Agent Python dependencies (strands, boto3, etc.)
│   └── my_agent/
│       └── __init__.py             # Strands agent entry point
├── gateway/
│   └── tools/
│       └── sample_tool/            # Example Lambda tool for AgentCore Gateway
│           ├── sample_tool_lambda.py
│           └── tool_spec.json
└── tests/
    ├── test_foundation_stack.py
    ├── test_memory_guardrails_stack.py
    ├── test_agent_runtime_stack.py
    ├── test_gateway_policy_identity_stack.py
    ├── test_tools_stack.py
    ├── test_observability_evaluations_stack.py
    └── test_config.py
```

## Configuration

All stack parameters live in `config/default.yaml`. The config loader supports
environment-specific overrides — create `config/prod.yaml` (or any name) with
only the values you want to change, then set:

```bash
export CDK_ENV=prod
```

The override file is deep-merged onto `default.yaml`, so you only need to
include the keys you're changing.

### Required Configuration Changes

Before deploying, you **must** update these values in `config/default.yaml`:

| Key | What to set |
|-----|-------------|
| `stacks.agent_runtime.model_id` | A valid Bedrock model ID (e.g., `anthropic.claude-sonnet-4-20250514-v1:0`) |

### Enabling / Disabling Stacks

Each stack has an `enabled` flag. Set to `false` to skip deployment:

```yaml
stacks:
  foundation:
    enabled: true          # Base stack — required by all others
  memory_guardrails:
    enabled: true          # AgentCore Memory + Bedrock Guardrails
  agent_runtime:
    enabled: true          # ECR, CodeBuild, AgentCore Runtime + Endpoint
  gateway_policy_identity:
    enabled: true          # Gateway, Policy Engine, Workload Identity
  tools:
    enabled: true          # Browser, Code Interpreter
  observability_evaluations:
    enabled: true          # Vended Logs, X-Ray, Evaluator
```

## Stacks and Dependencies

| Stack | Resources | Depends On |
|-------|-----------|------------|
| Foundation | Cognito User Pool, DynamoDB Table, S3 Bucket, IAM Roles | — |
| Memory / Guardrails | CfnMemory, CfnGuardrail | Foundation |
| Agent Runtime | ECR Repo, CodeBuild Project, CfnRuntime, CfnRuntimeEndpoint | Foundation, Memory/Guardrails |
| Gateway / Policy / Identity | CfnGateway, CfnPolicyEngine, CfnWorkloadIdentity | Foundation |
| Tools | CfnBrowserCustom, CfnCodeInterpreterCustom | Foundation |
| Observability / Evaluations | Vended Logs, Firehose, CfnEvaluator | Foundation, Agent Runtime |

CDK enforces these dependency ordering automatically via `add_dependency()`.

## Agent Code

The `agent/` directory contains a minimal [Strands Agents](https://github.com/strands-agents/strands-agents) agent
wrapped with `BedrockAgentCoreApp`. It runs as a Docker container deployed to
AgentCore Runtime.

Key files:
- `agent/my_agent/__init__.py` — agent logic (system prompt, tools, invocation handler)
- `agent/Dockerfile` — container build (Python 3.12-slim, OpenTelemetry instrumentation)
- `agent/requirements.txt` — runtime dependencies (`strands-agents`, `bedrock-agentcore`, `boto3`)

The Agent Runtime stack creates an ECR repository and a CodeBuild project that
builds and pushes this container image automatically during deployment.

### Customizing the Agent

1. Edit `agent/my_agent/__init__.py` to change the system prompt, add tools, or modify invocation logic
2. Add any new Python dependencies to `agent/requirements.txt`
3. Redeploy with `uv run cdk deploy --all`

## Gateway Tools

The `gateway/tools/` directory holds Lambda-based tools that AgentCore Gateway
can invoke. Each tool is a subdirectory containing:

- A Lambda handler (`*_lambda.py`)
- A tool spec (`tool_spec.json`) defining the tool's name, description, and input schema

The included `sample_tool` is a placeholder. To add your own:

1. Create a new directory under `gateway/tools/`
2. Add your Lambda handler and `tool_spec.json`
3. Register the tool in `stacks/tools_stack.py`

## Testing

```bash
# Run all tests (quiet output)
uv run pytest -q

# Run a specific test file
uv run pytest tests/test_foundation_stack.py -q

# Run with coverage
uv run pytest --cov=stacks --cov=config -q
```

## Useful CDK Commands

```bash
# List all stacks
uv run cdk list

# Diff against deployed stacks
uv run cdk diff

# Synthesize CloudFormation templates
uv run cdk synth

# Deploy a specific stack
uv run cdk deploy my-agentcore-app-FoundationStack

# Deploy all enabled stacks
uv run cdk deploy --all

# Destroy all stacks
uv run cdk destroy --all
```

## Cleanup

```bash
# Destroy all deployed stacks
uv run cdk destroy --all
```

Note: Resources with `removal_policy: RETAIN` in the config will not be deleted
automatically. Check the AWS Console for any retained resources (S3 buckets,
DynamoDB tables) after stack deletion.
