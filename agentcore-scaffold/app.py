#!/usr/bin/env python3
"""CDK app entry point — config-driven stack instantiation."""

import os

import aws_cdk as cdk

from config import load_config, is_stack_enabled, get_project_name

app = cdk.App()

# Load config: use CDK_ENV or default
env_name = os.environ.get("CDK_ENV", "default")
config = load_config(env_name)
project_name = get_project_name(config)

cdk_env = cdk.Environment(
    account=os.environ.get("CDK_DEFAULT_ACCOUNT"),
    region=config.get("project", {}).get("region", os.environ.get("CDK_DEFAULT_REGION")),
)

# --- Foundation (base, required for all others) ---
foundation = None
if is_stack_enabled(config, "foundation"):
    from stacks.foundation_stack import FoundationStack

    foundation = FoundationStack(
        app,
        f"{project_name}-FoundationStack",
        config=config,
        env=cdk_env,
    )

# --- Memory & Guardrails ---
memory_guardrails = None
if is_stack_enabled(config, "memory_guardrails"):
    from stacks.memory_guardrails_stack import MemoryGuardrailsStack

    memory_guardrails = MemoryGuardrailsStack(
        app,
        f"{project_name}-MemoryGuardrailsStack",
        config=config,
        env=cdk_env,
    )
    if foundation:
        memory_guardrails.add_dependency(foundation)

# --- Agent Runtime ---
agent_runtime = None
if is_stack_enabled(config, "agent_runtime"):
    from stacks.agent_runtime_stack import AgentRuntimeStack

    agent_runtime = AgentRuntimeStack(
        app,
        f"{project_name}-AgentRuntimeStack",
        config=config,
        env=cdk_env,
    )
    if foundation:
        agent_runtime.add_dependency(foundation)
    if memory_guardrails:
        agent_runtime.add_dependency(memory_guardrails)

# --- Gateway / Policy / Identity ---
if is_stack_enabled(config, "gateway_policy_identity"):
    from stacks.gateway_policy_identity_stack import GatewayPolicyIdentityStack

    gateway = GatewayPolicyIdentityStack(
        app,
        f"{project_name}-GatewayPolicyIdentityStack",
        config=config,
        env=cdk_env,
    )
    if foundation:
        gateway.add_dependency(foundation)

# --- Tools ---
if is_stack_enabled(config, "tools"):
    from stacks.tools_stack import ToolsStack

    tools = ToolsStack(
        app,
        f"{project_name}-ToolsStack",
        config=config,
        env=cdk_env,
    )
    if foundation:
        tools.add_dependency(foundation)

# --- Observability & Evaluations ---
if is_stack_enabled(config, "observability_evaluations"):
    from stacks.observability_evaluations_stack import ObservabilityEvaluationsStack

    observability = ObservabilityEvaluationsStack(
        app,
        f"{project_name}-ObservabilityEvaluationsStack",
        config=config,
        env=cdk_env,
    )
    if agent_runtime:
        observability.add_dependency(agent_runtime)

app.synth()
