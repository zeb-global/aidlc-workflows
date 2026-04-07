# Infrastructure Design Plan — Unit 3: Agent Runtime

## Context
Unit 3 creates the AgentRuntimeStack — the most complex stack. ECR repo, CodeBuild (ARM64), Lambda Waiter custom resource, CfnRuntime with Cognito JWT auth, CfnRuntimeEndpoint. Imports from Foundation (ExecutionRoleArn, UserPoolId, UserPoolClientId) and Memory/Guardrails (MemoryId, GuardrailId, GuardrailVersion).

## Plan Steps

- [x] Step 1: Collect answers to infrastructure design questions
- [x] Step 2: Define ECR + CodeBuild configuration
- [x] Step 3: Define Lambda Waiter custom resource pattern
- [x] Step 4: Define CfnRuntime configuration (auth, env vars, network)
- [x] Step 5: Define CfnRuntimeEndpoint configuration
- [x] Step 6: Define cross-stack imports and CfnOutput exports
- [x] Step 7: Generate infrastructure design artifacts
