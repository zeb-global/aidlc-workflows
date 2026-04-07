# Component Dependencies — AgentCore Infrastructure Scaffold

## Dependency Matrix

| Stack | Depends On | Exports Used |
|---|---|---|
| FoundationStack | — (none) | UserPoolId, UserPoolClientId, M2MClientId, ExecutionRoleArn, ConfigTableName, MetadataTableName, UsageTableName, ArtifactsBucketArn |
| MemoryGuardrailsStack | FoundationStack | MemoryId, GuardrailId, GuardrailVersion |
| AgentRuntimeStack | FoundationStack, MemoryGuardrailsStack | RuntimeArn, RuntimeId |
| GatewayPolicyIdentityStack | FoundationStack | GatewayId, PolicyEngineId |
| ToolsStack | FoundationStack | — |
| ObservabilityEvaluationsStack | FoundationStack, AgentRuntimeStack | — |

## Data Flow

```
+-------------------+
| FoundationStack   |
| Cognito, DynamoDB |----+---> ExecutionRoleArn
| IAM, S3           |    |---> UserPoolId, UserPoolClientId
+-------------------+    |---> Table names, Bucket ARN
        |                |
   +----+----+----+      |
   |    |    |    |      |
   v    |    v    v      |
+----+  | +----+ +----+  |
|Mem |  | |Gate| |Tool|  |
|Grd |  | |Pol | |    |  |
+----+  | |Iden| +----+  |
   |    | +----+         |
   v    |                |
+-------------------+    |
| AgentRuntime      |<---+  (imports ExecutionRoleArn, UserPool*, Memory*, Guardrail*)
| ECR, CodeBuild    |----+---> RuntimeArn, RuntimeId
| Runtime, Endpoint |    |
+-------------------+    |
        |                |
        v                |
+-------------------+    |
| Observ/Eval       |<---+  (imports RuntimeArn, RuntimeId, UsageTableName)
+-------------------+
```

## Deploy Order

Stacks MUST be deployed in this order (enforced by add_dependency):

1. FoundationStack
2. MemoryGuardrailsStack (parallel with 4 and 5)
3. AgentRuntimeStack (after 2)
4. GatewayPolicyIdentityStack (parallel with 2, 3, 5 — only needs Foundation)
5. ToolsStack (parallel with 2, 3, 4 — only needs Foundation)
6. ObservabilityEvaluationsStack (after 3)

`cdk deploy --all` respects dependency order automatically.

## Toggle Impact

When a stack is disabled, downstream stacks that import its values must handle missing imports gracefully:

| Disabled Stack | Impact |
|---|---|
| FoundationStack | Nothing else can deploy (base dependency) |
| MemoryGuardrailsStack | AgentRuntime deploys without Memory/Guardrail env vars |
| AgentRuntimeStack | Observability cannot deploy (needs RuntimeArn) |
| GatewayPolicyIdentityStack | No impact on other stacks |
| ToolsStack | No impact on other stacks |
| ObservabilityEvaluationsStack | No impact on other stacks |
