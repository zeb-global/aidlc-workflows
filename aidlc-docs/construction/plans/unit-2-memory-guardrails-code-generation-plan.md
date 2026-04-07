# Code Generation Plan — Unit 2: Memory & Guardrails

## Unit Context
- **Type**: CDK Stack (MemoryGuardrailsStack)
- **Requirements**: FR-03 (Bedrock Stack — Memory/Guardrails)
- **Dependencies**: Unit 0 (Scaffold Core), Unit 1 (Foundation — soft dependency for deploy order)
- **Blocks**: Unit 3 (Agent Runtime needs MemoryId, GuardrailId, GuardrailVersion)

## Code Location
- **Stack code**: `agentcore-scaffold/stacks/memory_guardrails_stack.py`
- **Tests**: `agentcore-scaffold/tests/test_memory_guardrails_stack.py`
- **Documentation**: `aidlc-docs/construction/unit-2-memory-guardrails/code/`

## Generation Steps

### Step 1: MemoryGuardrailsStack Implementation
- [x] Create `agentcore-scaffold/stacks/memory_guardrails_stack.py`
  - Memory execution IAM role (CfnRole) — confused deputy, minimal inline policy
  - CfnMemory with SemanticMemoryStrategy from config, EventExpiryDuration
  - CfnGuardrail with ContentPolicyConfig from config, required blocked messaging
  - CfnGuardrailVersion referencing the guardrail
  - 3 CfnOutput exports (MemoryId, GuardrailId, GuardrailVersion)

### Step 2: Memory & Guardrails Stack Tests
- [x] Create `agentcore-scaffold/tests/test_memory_guardrails_stack.py`
  - Snapshot test
  - Assert CfnMemory exists
  - Assert CfnGuardrail exists with blocked messaging
  - Assert CfnGuardrailVersion exists
  - Assert Memory IAM role has confused deputy
  - Assert all 3 CfnOutputs present

### Step 3: Code Generation Summary
- [x] Create `aidlc-docs/construction/unit-2-memory-guardrails/code/code-summary.md`

## Total: 3 steps, 3 files
