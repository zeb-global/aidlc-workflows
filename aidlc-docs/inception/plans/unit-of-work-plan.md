# Unit of Work Plan — AgentCore Infrastructure Scaffold

## Decomposition Approach

The system decomposes naturally into units aligned with the 6-stack architecture plus supporting artifacts. Each unit maps to one CDK stack plus its associated constructs and tests. Units are ordered by dependency chain.

## Plan Steps

- [x] 1. Define units of work with boundaries and responsibilities
- [x] 2. Define unit dependency matrix and implementation order
- [x] 3. Map requirements (FR/NFR) to units
- [x] 4. Define shared artifacts unit (config, app.py, agent scaffold, gateway tools, vibe-context)
- [x] 5. Validate unit completeness — all 15 CloudFormation resource types covered
- [x] 6. Generate unit-of-work.md
- [x] 7. Generate unit-of-work-dependency.md
- [x] 8. Generate unit-of-work-story-map.md (requirements map, since no user stories)

## Proposed Units

| Unit | Stack | Key Resources | Dependencies |
|---|---|---|---|
| Unit 0: Scaffold Core | — (no stack) | app.py, config/, pyproject.toml, cdk.json, agent/, gateway/, vibe-context/, README | None |
| Unit 1: Foundation | FoundationStack | Cognito, DynamoDB, S3, IAM execution role | Unit 0 |
| Unit 2: Memory & Guardrails | MemoryGuardrailsStack | CfnMemory, CfnGuardrail, CfnGuardrailVersion | Unit 1 |
| Unit 3: Agent Runtime | AgentRuntimeStack | ECR, CodeBuild, Lambda Waiter, CfnRuntime, CfnRuntimeEndpoint | Unit 1, Unit 2 |
| Unit 4: Gateway, Policy & Identity | GatewayPolicyIdentityStack | CfnGateway, CfnGatewayTarget, CfnPolicyEngine, CfnPolicy, CfnWorkloadIdentity, CfnOAuth2CredentialProvider, CfnApiKeyCredentialProvider | Unit 1, Unit 3 |
| Unit 5: Tools | ToolsStack | CfnBrowserCustom, CfnBrowserProfile, CfnCodeInterpreterCustom | Unit 1 |
| Unit 6: Observability & Evaluations | ObservabilityEvaluationsStack | Vended Logs, Firehose, X-Ray, CfnEvaluator, CfnOnlineEvaluationConfig | Unit 1, Unit 3 |

## Design Question

## Question 1
Should Unit 0 (Scaffold Core) be implemented first as a standalone unit, or bundled into Unit 1 (Foundation)?

A) Separate Unit 0 — implement config loader, app.py, project structure, agent scaffold, gateway tools template, and vibe-context first, then build stacks on top
B) Bundle into Unit 1 — create the project structure as part of the Foundation stack unit
X) Other (please describe after [Answer]: tag below)

[Answer]: A
