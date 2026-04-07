# Unit of Work Dependencies — AgentCore Infrastructure Scaffold

## Dependency Matrix

| Unit | Depends On | Blocks |
|---|---|---|
| Unit 0: Scaffold Core | — | All other units |
| Unit 1: Foundation | Unit 0 | Units 2, 3, 4, 5, 6 |
| Unit 2: Memory & Guardrails | Unit 0, Unit 1 | Unit 3 |
| Unit 3: Agent Runtime | Unit 0, Unit 1, Unit 2 | Unit 6 |
| Unit 4: Gateway/Policy/Identity | Unit 0, Unit 1 | — |
| Unit 5: Tools | Unit 0, Unit 1 | — |
| Unit 6: Observability/Evaluations | Unit 0, Unit 1, Unit 3 | — |

## Implementation Order (Critical Path)

```
Unit 0 ──> Unit 1 ──┬──> Unit 2 ──> Unit 3 ──> Unit 6
                     ├──> Unit 4
                     └──> Unit 5
```

**Sequential (critical path)**: Unit 0 → Unit 1 → Unit 2 → Unit 3 → Unit 6
**Parallel after Unit 1**: Units 2, 4, 5 can be implemented in parallel
**Parallel after Unit 3**: Unit 6 (only remaining)

## Cross-Unit Data Flow

| Export | Source Unit | Consumed By |
|---|---|---|
| ExecutionRoleArn | Unit 1 | Units 3, 4, 5 |
| UserPoolId | Unit 1 | Unit 3 |
| UserPoolClientId | Unit 1 | Unit 3 |
| M2MClientId | Unit 1 | — (available for service-to-service auth) |
| ConfigTableName | Unit 1 | — (available for agent code) |
| MetadataTableName | Unit 1 | — (available for agent code) |
| UsageTableName | Unit 1 | Unit 6 |
| ArtifactsBucketArn | Unit 1 | — (available for agent code) |
| MemoryId | Unit 2 | Unit 3 |
| GuardrailId | Unit 2 | Unit 3 |
| GuardrailVersion | Unit 2 | Unit 3 |
| RuntimeArn | Unit 3 | Unit 6 |
| RuntimeId | Unit 3 | Unit 6 |

## Toggle Dependency Rules

When a unit's stack is disabled, downstream units must handle missing imports:

| If Disabled | Effect on Downstream |
|---|---|
| Unit 1 (Foundation) | Nothing else can deploy — hard dependency |
| Unit 2 (Memory/Guardrails) | Unit 3 deploys without Memory/Guardrail env vars (conditional import) |
| Unit 3 (Agent Runtime) | Unit 6 cannot deploy (needs RuntimeArn) |
| Unit 4 (Gateway/Policy/Identity) | No downstream impact |
| Unit 5 (Tools) | No downstream impact |
| Unit 6 (Observability/Evaluations) | No downstream impact |
