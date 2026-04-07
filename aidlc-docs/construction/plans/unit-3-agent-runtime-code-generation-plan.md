# Code Generation Plan — Unit 3: Agent Runtime

## Unit Context
- **Type**: CDK Stack (AgentRuntimeStack) — most complex stack
- **Requirements**: FR-04 (Agent Stack)
- **Dependencies**: Unit 0, Unit 1 (Foundation), Unit 2 (Memory/Guardrails)
- **Blocks**: Unit 6 (Observability needs RuntimeArn, RuntimeId)

## Code Location
- **Stack**: `agentcore-scaffold/stacks/agent_runtime_stack.py`
- **Lambda Waiter**: `agentcore-scaffold/custom_constructs/build_waiter/handler/index.py`
- **Tests**: `agentcore-scaffold/tests/test_agent_runtime_stack.py`
- **Docs**: `aidlc-docs/construction/unit-3-agent-runtime/code/`

## Generation Steps

### Step 1: Lambda Waiter Handler
- [ ] Create `custom_constructs/build_waiter/handler/index.py`
  - cfnresponse pattern from official template
  - start_build, poll batch_get_builds, 30s intervals
  - Handle Create/Update (build) and Delete (no-op)

### Step 2: AgentRuntimeStack Implementation
- [ ] Create `stacks/agent_runtime_stack.py`
  - ECR repo (CfnRepository) with scan-on-push, lifecycle, repo policy
  - CodeBuild IAM role (CfnRole) — logs + ECR push/pull
  - CodeBuild project (CfnProject) — ARM64, inline buildspec
  - Lambda Waiter IAM role — Lambda basic + CodeBuild start/get
  - Lambda Waiter function — Code.from_asset, 900s timeout
  - Custom resource trigger — Custom::CodeBuildTrigger
  - CfnRuntime — container URI, auth config, env vars, network
  - CfnRuntimeEndpoint
  - 2 CfnOutput exports (RuntimeArn, RuntimeId)

### Step 3: Agent Runtime Stack Tests
- [ ] Create `tests/test_agent_runtime_stack.py`
  - Snapshot test
  - Assert ECR repo exists
  - Assert CodeBuild project is ARM_CONTAINER
  - Assert Lambda function exists with 900s timeout
  - Assert CfnRuntime exists
  - Assert CfnRuntimeEndpoint exists
  - Assert 2 CfnOutputs present

### Step 4: Code Generation Summary
- [ ] Create `aidlc-docs/construction/unit-3-agent-runtime/code/code-summary.md`

## Total: 4 steps, 4 files
