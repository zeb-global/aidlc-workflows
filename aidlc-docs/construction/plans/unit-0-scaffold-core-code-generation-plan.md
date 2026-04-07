# Code Generation Plan — Unit 0: Scaffold Core

## Unit Context
- **Type**: Project scaffolding (no CDK stack)
- **Requirements**: FR-01 (Monorepo Structure), FR-10 (Module Toggle), FR-11 (CDK App Entry Point), FR-12 (Agent Code Scaffold)
- **NFRs**: NFR-02 (Configuration-Driven), NFR-03 (CDK Best Practices), NFR-04 (Single Account/Region), NFR-05 (Backend Only)
- **Dependencies**: None (Unit 0 is the base)
- **Blocks**: All other units

## Code Location
- **Application code**: Workspace root (`agentcore-scaffold/`)
- **Documentation**: `aidlc-docs/construction/unit-0-scaffold-core/code/`

## Generation Steps

### Step 1: Project Configuration Files
- [x] Create `agentcore-scaffold/pyproject.toml` — Python project with CDK + pytest deps, uv config
- [x] Create `agentcore-scaffold/cdk.json` — CDK app entry point config

### Step 2: Configuration System
- [x] Create `agentcore-scaffold/config/default.yaml` — Full YAML config with all stack toggles and parameters
- [x] Create `agentcore-scaffold/config/__init__.py` — Config loader (load_config, is_stack_enabled)

### Step 3: CDK App Entry Point
- [x] Create `agentcore-scaffold/app.py` — Config-driven stack instantiation with cross-stack wiring

### Step 4: Stack and Construct Package Init Files
- [x] Create `agentcore-scaffold/stacks/__init__.py` — Stacks package
- [x] Create `agentcore-scaffold/constructs/__init__.py` — Constructs package

### Step 5: Agent Code Scaffold
- [x] Create `agentcore-scaffold/agent/Dockerfile` — ARM64, python:3.12-slim ECR mirror, OTel, non-root user
- [x] Create `agentcore-scaffold/agent/requirements.txt` — bedrock-agentcore, strands-agents, strands-agents-tools, boto3
- [x] Create `agentcore-scaffold/agent/my_agent/__init__.py` — BedrockAgentCoreApp + Strands agent entry point

### Step 6: Gateway Tools Template
- [x] Create `agentcore-scaffold/gateway/tools/sample_tool/sample_tool_lambda.py` — Sample Lambda handler
- [x] Create `agentcore-scaffold/gateway/tools/sample_tool/tool_spec.json` — MCP tool schema

### Step 7: AI Assistant Context Files
- [x] Create `agentcore-scaffold/vibe-context/AGENTS.md` — Rules for AI coding assistants
- [x] Create `agentcore-scaffold/vibe-context/coding-conventions.md` — Project coding conventions

### Step 8: Test Package Init
- [x] Create `agentcore-scaffold/tests/__init__.py` — Tests package
- [x] Create `agentcore-scaffold/tests/test_config.py` — Config loader unit tests

### Step 9: README
- [x] Create `agentcore-scaffold/README.md` — Project documentation (setup, config, deploy, test)

### Step 10: Code Generation Summary
- [x] Create `aidlc-docs/construction/unit-0-scaffold-core/code/code-summary.md` — Summary of generated files

## Total: 10 steps, ~18 files
