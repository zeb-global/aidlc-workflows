# Unit of Work — Requirements Map

Since User Stories were skipped, this maps functional requirements (FR) and non-functional requirements (NFR) to units.

## Requirements to Unit Mapping

| Requirement | Unit(s) | Coverage |
|---|---|---|
| FR-01: Monorepo Structure | Unit 0 | Project structure, pyproject.toml, cdk.json |
| FR-02: Foundation Stack | Unit 1 | Cognito, DynamoDB, S3, IAM |
| FR-03: Bedrock Stack (Memory/Guardrails) | Unit 2 | CfnMemory, CfnGuardrail |
| FR-04: Agent Stack (Runtime) | Unit 3 | ECR, CodeBuild, CfnRuntime, CfnRuntimeEndpoint |
| FR-05: Gateway and Policy | Unit 4 | CfnGateway, CfnGatewayTarget, CfnPolicyEngine, CfnPolicy |
| FR-06: Identity (Outbound Auth) | Unit 4 | CfnWorkloadIdentity, CfnOAuth2CredentialProvider, CfnApiKeyCredentialProvider |
| FR-07: Tools | Unit 5 | CfnBrowserCustom, CfnBrowserProfile, CfnCodeInterpreterCustom |
| FR-08: Observability | Unit 6 | Vended Logs, Firehose, X-Ray |
| FR-09: Evaluations | Unit 6 | CfnEvaluator, CfnOnlineEvaluationConfig |
| FR-10: Module Toggle | Unit 0 | config/default.yaml, app.py toggle logic |
| FR-11: CDK App Entry Point | Unit 0 | app.py |
| FR-12: Agent Code Scaffold | Unit 0 | agent/ directory |
| NFR-01: Reusability | All units | CfnOutput/Fn.import_value pattern |
| NFR-02: Configuration-Driven | Unit 0 | YAML config loader |
| NFR-03: CDK Best Practices | All units | stacks/, constructs/, handler/, snake_case, pytest |
| NFR-04: Single Account/Region | Unit 0 | Config defaults |
| NFR-05: Backend Only | All units | No frontend code |
| NFR-06: Proven Patterns | Units 1-6 | 4-stack pattern adapted to 6-stack, ARM64, Lambda Waiter, Vended Logs |

## Unit Coverage Summary

| Unit | FRs Covered | NFRs Covered |
|---|---|---|
| Unit 0: Scaffold Core | FR-01, FR-10, FR-11, FR-12 | NFR-02, NFR-03, NFR-04, NFR-05 |
| Unit 1: Foundation | FR-02 | NFR-01, NFR-03, NFR-06 |
| Unit 2: Memory & Guardrails | FR-03 | NFR-01, NFR-03, NFR-06 |
| Unit 3: Agent Runtime | FR-04 | NFR-01, NFR-03, NFR-06 |
| Unit 4: Gateway/Policy/Identity | FR-05, FR-06 | NFR-01, NFR-03, NFR-06 |
| Unit 5: Tools | FR-07 | NFR-01, NFR-03, NFR-06 |
| Unit 6: Observability/Evaluations | FR-08, FR-09 | NFR-01, NFR-03, NFR-06 |

**All 12 FRs and 6 NFRs are covered. No gaps.**
