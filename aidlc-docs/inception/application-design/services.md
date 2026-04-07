# Services (Stack Orchestration) — AgentCore Infrastructure Scaffold

## CDK App Orchestration

The `app.py` entry point acts as the orchestrator. It loads config, determines which stacks to instantiate, and wires cross-stack dependencies.

### Orchestration Flow

```
1. Load config/default.yaml (merge with env-specific if provided)
2. Create CDK App
3. IF foundation.enabled:
     foundation = FoundationStack(app, config)
4. IF memory_guardrails.enabled:
     bedrock = MemoryGuardrailsStack(app, config, foundation.exports)
     bedrock.add_dependency(foundation)
5. IF agent_runtime.enabled:
     agent = AgentRuntimeStack(app, config, foundation.exports, bedrock.exports)
     agent.add_dependency(foundation)
     agent.add_dependency(bedrock)  # if bedrock enabled
6. IF gateway_policy_identity.enabled:
     gateway = GatewayPolicyIdentityStack(app, config, foundation.exports)
     gateway.add_dependency(foundation)
7. IF tools.enabled:
     tools = ToolsStack(app, config, foundation.exports)
     tools.add_dependency(foundation)
8. IF observability_evaluations.enabled:
     obs = ObservabilityEvaluationsStack(app, config, foundation.exports, agent.exports)
     obs.add_dependency(agent)  # needs RuntimeArn
9. app.synth()
```

### Dependency Chain

```
Foundation (base, no dependencies)
    |
    +---> Memory/Guardrails (needs Foundation exports)
    |         |
    |         +---> Agent/Runtime (needs Foundation + Memory/Guardrails exports)
    |                   |
    |                   +---> Observability/Evaluations (needs Foundation + Runtime exports)
    |
    +---> Gateway/Policy/Identity (needs Foundation exports only)
    |
    +---> Tools (needs Foundation exports only)
```

### Cross-Stack Communication Pattern

All cross-stack communication uses CfnOutput + Fn.import_value:

```python
# In FoundationStack:
CfnOutput(self, "ExecutionRoleArn", value=role.role_arn, export_name=f"{stack_name}-ExecutionRoleArn")

# In AgentRuntimeStack:
execution_role_arn = Fn.import_value(f"{foundation_stack_name}-ExecutionRoleArn")
```

### Config-Driven Stack Instantiation

```python
# app.py pattern
config = load_config(env)

if is_stack_enabled(config, "foundation"):
    foundation = FoundationStack(app, "FoundationStack", config=config)

if is_stack_enabled(config, "memory_guardrails"):
    bedrock = MemoryGuardrailsStack(app, "MemoryGuardrailsStack", config=config)
    if foundation:
        bedrock.add_dependency(foundation)
```
