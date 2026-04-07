# Infrastructure Design — Unit 0: Scaffold Core

## Overview
Unit 0 establishes the project skeleton, toolchain, configuration system, agent code scaffold, gateway tools template, and AI assistant context. No CDK stack is created — this unit produces the files that all subsequent units build on.

## Toolchain Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Python version | 3.12 | Current LTS, full CDK + Lambda + Strands support |
| Dependency management | pyproject.toml + uv | Fast resolver, lockfile for reproducibility, modern standard |
| CDK version | >=2.180.0,<3.0.0 | Flexible range — scaffold stays current, users pin via lockfile |
| Lambda runtime | Python 3.12 | Matches agent runtime for consistent toolchain |
| Test framework | pytest | CDK Python convention, snapshot support via assert_template |
| Snapshot storage | Co-located in tests/ | Default CDK/pytest behavior, simple |

## Configuration Schema (config/default.yaml)

### AgentCore Resource Naming Constraint
All AgentCore resource names must match `^[a-zA-Z][a-zA-Z0-9_]{0,47}$`. The config loader converts hyphens to underscores automatically when generating AgentCore resource names.

```yaml
project:
  name: "my-agentcore-app"          # Used as stack name prefix and export prefix
  region: "us-east-1"               # Target AWS region

stacks:
  foundation:
    enabled: true                    # Base stack — required for all others
  memory_guardrails:
    enabled: true
    memory:
      strategies:
        - type: "SEMANTIC"
      event_expiry_days: 30          # 3-365, CloudFormation uses days
    guardrail:
      content_filters:
        - type: "SEXUAL"
          input_strength: "HIGH"
          output_strength: "HIGH"
        - type: "VIOLENCE"
          input_strength: "HIGH"
          output_strength: "HIGH"
        - type: "HATE"
          input_strength: "HIGH"
          output_strength: "HIGH"
        - type: "INSULTS"
          input_strength: "HIGH"
          output_strength: "HIGH"
        - type: "MISCONDUCT"
          input_strength: "HIGH"
          output_strength: "HIGH"
        - type: "PROMPT_ATTACK"
          input_strength: "HIGH"
          output_strength: "NONE"
  agent_runtime:
    enabled: true
    runtime_name: "my-agent-runtime"
    model_id: "CHANGE_ME"           # e.g., us.anthropic.claude-sonnet-4-20250514
    network_mode: "PUBLIC"           # PUBLIC or VPC
    protocol: "HTTP"                 # HTTP, MCP, A2A, AGUI
    deployment_type: "docker"        # docker (container) or zip (direct_code_deploy — skips Docker entirely)
    ecr_max_images: 5
  gateway_policy_identity:
    enabled: true
    gateway:
      authorizer_type: "CUSTOM_JWT"  # CUSTOM_JWT, AWS_IAM, NONE
    policy:
      cedar_rules: |
        permit(
          principal,
          action == Action::"InvokeTool",
          resource
        );
    oauth2:
      vendor: "GOOGLE"              # 24+ vendors supported
  tools:
    enabled: true
  observability_evaluations:
    enabled: true
    evaluator:
      level: "TRACE"                # TOOL_CALL, TRACE, SESSION
    online_evaluation:
      sampling_rate: 0.1            # 0.0-1.0
      execution_status: "ENABLED"   # ENABLED, DISABLED
```

## Agent Container Design

| Aspect | Choice |
|---|---|
| Base image | public.ecr.aws/docker/library/python:3.12-slim (ECR mirror, avoids Docker Hub rate limits) |
| Architecture | ARM64 (required by AgentCore Runtime) |
| OTel instrumentation | aws-opentelemetry-distro>=0.10.1 (installed via pip, auto-configures OTel env vars) |
| Framework | Strands Agents + BedrockAgentCoreApp wrapper (runtime service contract) |
| Ports | 8080 (invocations + ping + WebSocket) |
| Entry point | `opentelemetry-instrument python -m my_agent` (BedrockAgentCoreApp.run() controls execution) |
| Security | Non-root user (bedrock_agentcore, uid 1000) |

### Agent Code Pattern (REQUIRED)
The agent entry point MUST use the `BedrockAgentCoreApp` wrapper — this is the runtime service contract:
```python
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent

app = BedrockAgentCoreApp()

@app.entrypoint
async def invoke(payload=None):
    query = payload.get("prompt", "Hello!") if payload else "Hello!"
    agent = Agent(system_prompt="You are a helpful assistant.")
    result = agent(query)
    return {"result": result.message["content"][0]["text"]}

if __name__ == "__main__":
    app.run()
```

### Dockerfile Strategy
```
FROM public.ecr.aws/docker/library/python:3.12-slim
WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install aws-opentelemetry-distro>=0.10.1

# Non-root user (security best practice)
RUN useradd -m -u 1000 bedrock_agentcore
USER bedrock_agentcore

EXPOSE 8080

COPY . .

CMD ["opentelemetry-instrument", "python", "-m", "my_agent"]
```

## Gateway Tools Design

| Aspect | Choice |
|---|---|
| Lambda runtime | Python 3.12 |
| Tool schema | tool_spec.json per tool (MCP format) |
| Directory pattern | gateway/tools/{tool_name}/ |
| Packaging | Inline code (Code.from_asset) per tool directory |

### Sample Tool Structure
```
gateway/tools/sample_tool/
  sample_tool_lambda.py    # Lambda handler
  tool_spec.json           # MCP tool schema definition
```

## Test Infrastructure

| Aspect | Choice |
|---|---|
| Framework | pytest |
| CDK assertions | aws_cdk.assertions (Template.from_stack) |
| Snapshot tests | Template.to_json() compared against stored snapshots |
| Snapshot location | tests/ (co-located with test files) |
| Test naming | test_{stack_name}.py |
| Mock strategy | Mock Code.from_asset and ContainerImage.from_asset |

## Project Structure (Final)

```
agentcore-scaffold/
  app.py                              # CDK app entry point
  config/
    default.yaml                      # Default config (all stacks toggleable)
  stacks/
    __init__.py
    foundation_stack.py               # Unit 1
    memory_guardrails_stack.py        # Unit 2
    agent_runtime_stack.py            # Unit 3
    gateway_policy_identity_stack.py  # Unit 4
    tools_stack.py                    # Unit 5
    observability_evaluations_stack.py # Unit 6
  constructs/
    __init__.py
    build_waiter/
      handler/index.py                # Unit 3
    usage_transform/
      handler/index.py                # Unit 6
    xray_setup/
      handler/index.py                # Unit 6
  agent/
    Dockerfile                        # ARM64, OTel auto-instrumentation
    requirements.txt                  # Strands + dependencies
    my_agent/
      __init__.py                     # Strands agent entry point
  gateway/
    tools/
      sample_tool/
        sample_tool_lambda.py         # Sample Lambda handler
        tool_spec.json                # MCP tool schema
  vibe-context/
    AGENTS.md                         # AI assistant rules
    coding-conventions.md             # Coding conventions
  tests/
    __init__.py
    test_foundation_stack.py          # Unit 1
    test_memory_guardrails_stack.py   # Unit 2
    test_agent_runtime_stack.py       # Unit 3
    test_gateway_policy_identity_stack.py # Unit 4
    test_tools_stack.py               # Unit 5
    test_observability_evaluations_stack.py # Unit 6
  pyproject.toml                      # Python project + CDK + pytest deps
  cdk.json                            # CDK app config
  README.md                           # Project documentation
```

## Dependencies (pyproject.toml)

### Runtime (CDK project)
- aws-cdk-lib >=2.180.0,<3.0.0
- constructs >=10.0.0,<11.0.0
- pyyaml >=6.0

### Agent Container (agent/requirements.txt — NOT CDK deps)
- bedrock-agentcore (REQUIRED — provides BedrockAgentCoreApp runtime wrapper)
- strands-agents (agent framework — note: NOT "strands")
- strands-agents-tools (agent tools — note: NOT "strands-tools")
- boto3

### Development
- pytest >=8.0
- pytest-cov
- aws-cdk-lib (same as runtime)

## Validation Criteria
- `cdk synth` succeeds with all stacks disabled (empty app, no CloudFormation output)
- `cdk synth` succeeds with only Foundation enabled
- `pytest` discovers test files (no import errors)
- Config loader reads default.yaml and returns expected structure
- `uv sync` resolves all dependencies without conflicts
