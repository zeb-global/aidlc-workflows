# Requirements Verification Questions

Please answer the following questions to help clarify the requirements for the AgentCore infrastructure scaffold.

## Question 1
What does "AgentCore" mean in your context?

A) An AI agent orchestration framework (managing multiple AI agents, tool use, memory, routing)
B) A backend core service layer (APIs, auth, data, business logic) that agents interact with
C) A full platform for building, deploying, and managing AI-powered agents end-to-end
D) An infrastructure-as-code scaffold for deploying agent workloads on AWS
X) Other (please describe after [Answer]: tag below)

[Answer]: C — Specifically Amazon Bedrock AgentCore, the AWS managed agentic platform (GA Oct 2025) with 9 services: Runtime, Memory, Gateway, Identity, Code Interpreter, Browser, Observability, Evaluations, Policy.

## Question 2
What AWS services should the infrastructure scaffold target?

A) Serverless-first (Lambda, API Gateway, DynamoDB, Step Functions, SQS/SNS)
B) Container-based (ECS/Fargate, ALB, RDS, ElastiCache)
C) Mixed (Lambda for lightweight, containers for long-running, managed services for data)
D) Bedrock-centric (Bedrock Agents, Knowledge Bases, Lambda action groups, S3)
X) Other (please describe after [Answer]: tag below)

[Answer]: X — Amazon Bedrock AgentCore services as the foundation (Runtime, Memory, Gateway, Identity, Code Interpreter, Browser, Observability, Evaluations, Policy) plus supporting AWS services (S3, Lambda, IAM, CloudWatch, etc.)

## Question 3
What IaC tool should the scaffold use?

A) AWS CDK (Python) — programmatic, composable, reusable constructs
B) AWS CloudFormation (YAML) — declarative, native AWS
C) Terraform — multi-cloud, HCL-based
D) AWS SAM — serverless-focused, simplified CloudFormation
X) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 4
What does "reusable" mean for your use case?

A) A template repo I clone for each new agent project (cookiecutter/scaffold style)
B) A shared library of CDK constructs/modules I import into different projects
C) A monorepo with pluggable modules I enable/disable per deployment
D) A reference architecture with clear extension points I customize per project
X) Other (please describe after [Answer]: tag below)

[Answer]: C

## Question 5
What "fullstack" components should the scaffold eventually support?

A) API layer + database + auth + frontend (React/Next.js)
B) API layer + database + auth + agent runtime (LLM orchestration, tool use, memory)
C) API layer + database + auth + agent runtime + frontend + observability
D) Just the backend infrastructure — frontend is separate
X) Other (please describe after [Answer]: tag below)

[Answer]: D

## Question 6
What is the target deployment environment?

A) Single AWS account, single region
B) Multi-environment (dev/staging/prod) in a single AWS account
C) Multi-account (separate AWS accounts per environment)
D) Multi-account, multi-region
X) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 7
What authentication/authorization approach?

A) Amazon Cognito (user pools + identity pools)
B) IAM-based (service-to-service, no end-user auth needed yet)
C) Third-party IdP (Auth0, Okta) integrated via API Gateway authorizers
D) No auth needed for the scaffold — add later
X) Other (please describe after [Answer]: tag below)

[Answer]: X — Amazon Bedrock AgentCore Identity as the agent-facing identity layer, with Amazon Cognito as the backing IdP.

## Question 8
What data storage needs does the scaffold require?

A) NoSQL only (DynamoDB for config, metadata, custom state beyond AgentCore Memory)
B) Relational only (Aurora PostgreSQL/RDS for structured data)
C) Both NoSQL and relational (DynamoDB for hot data, Aurora for structured)
D) Minimal — just S3 for documents/artifacts and DynamoDB for state
X) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 9: Security Extensions
Should security extension rules be enforced for this project?

A) Yes — enforce all SECURITY rules as blocking constraints (recommended for production-grade applications)
B) No — skip all SECURITY rules (suitable for PoCs, prototypes, and experimental projects)
X) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 10: Property-Based Testing Extension
Should property-based testing (PBT) rules be enforced for this project?

A) Yes — enforce all PBT rules as blocking constraints (recommended for projects with business logic, data transformations, serialization, or stateful components)
B) Partial — enforce PBT rules only for pure functions and serialization round-trips (suitable for projects with limited algorithmic complexity)
C) No — skip all PBT rules (suitable for simple CRUD applications, UI-only projects, or thin integration layers with no significant business logic)
X) Other (please describe after [Answer]: tag below)

[Answer]: B
