# Build Instructions — AgentCore Infrastructure Scaffold

## Prerequisites
- Python 3.12 (system Python 3.14 doesn't work with CDK jsii)
- Node.js 20+ (for CDK CLI)
- AWS CDK CLI: `npm install -g aws-cdk`
- Virtual environment at `agentcore-scaffold/.venv`

## Build Steps

### 1. Set Up Virtual Environment
```bash
cd agentcore-scaffold
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. Verify CDK Installation
```bash
cdk --version
```

### 3. Synthesize All Stacks
```bash
# Synth all enabled stacks (uses config/default.yaml)
cdk synth

# Synth individual stacks
cdk synth my-agentcore-app-FoundationStack
cdk synth my-agentcore-app-MemoryGuardrailsStack
cdk synth my-agentcore-app-AgentRuntimeStack
cdk synth my-agentcore-app-GatewayPolicyIdentityStack
cdk synth my-agentcore-app-ToolsStack
cdk synth my-agentcore-app-ObservabilityEvaluationsStack
```

### 4. Verify Build Success
- All 6 stacks synthesize without errors
- CloudFormation templates generated in `cdk.out/`
- No unresolved tokens or missing imports

## Stack Dependency Order
```
FoundationStack (no dependencies)
  ├── MemoryGuardrailsStack
  ├── GatewayPolicyIdentityStack
  ├── ToolsStack
  └── AgentRuntimeStack (depends on MemoryGuardrails)
        └── ObservabilityEvaluationsStack
```

## Toggling Stacks
Edit `config/default.yaml` and set `enabled: false` for any stack to exclude it from synthesis.

## Troubleshooting

### jsii serialization errors
- Ensure Python 3.12 (not 3.14) — jsii doesn't support 3.14 yet
- Verify `aws-cdk-lib` version matches `pyproject.toml`

### Import value resolution errors during synth
- Cross-stack `Fn.import_value` references are tokens at synth time — this is expected
- Actual resolution happens at deploy time
