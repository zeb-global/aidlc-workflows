# AI Assistant Rules — AgentCore Scaffold

## Project Overview
This is an Amazon Bedrock AgentCore infrastructure scaffold using AWS CDK (Python).
It provisions toggleable stacks for AgentCore services: Runtime, Memory, Gateway,
Identity, Tools, Observability, and Evaluations.

## Key Conventions
- CDK stacks live in `stacks/`, constructs in `custom_constructs/`, Lambda handlers in `handler/` subdirs
- All stacks use L1 constructs (CfnXxx) for production stability
- Cross-stack communication via CfnOutput + Fn.import_value
- Stack enablement is config-driven (config/default.yaml)
- Agent code is in `agent/` — uses BedrockAgentCoreApp + Strands Agents
- Gateway tools follow `gateway/tools/{tool_name}/` pattern with tool_spec.json

## Do NOT
- Create L2/L3 wrapper constructs — use L1 directly in stacks
- Hardcode resource names — use project name from config as prefix
- Put application code in aidlc-docs/
- Use context values in CDK app — use YAML config instead
