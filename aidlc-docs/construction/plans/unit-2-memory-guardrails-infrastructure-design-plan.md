# Infrastructure Design Plan — Unit 2: Memory & Guardrails

## Context
Unit 2 creates the MemoryGuardrailsStack — AgentCore Memory (CfnMemory) with configurable strategies, Bedrock Guardrails (CfnGuardrail + CfnGuardrailVersion), and a Memory execution IAM role. Exports MemoryId, GuardrailId, GuardrailVersion for Unit 3 (Agent Runtime).

## Plan Steps

- [x] Step 1: Collect answers to infrastructure design questions
- [x] Step 2: Define CfnMemory configuration (strategies, expiry, IAM role)
- [x] Step 3: Define CfnGuardrail + CfnGuardrailVersion configuration
- [x] Step 4: Define CfnOutput exports
- [x] Step 5: Generate infrastructure design artifacts
