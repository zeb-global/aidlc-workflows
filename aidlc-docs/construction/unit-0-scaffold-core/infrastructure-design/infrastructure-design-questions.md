# Infrastructure Design Questions — Unit 0: Scaffold Core

Unit 0 establishes the project foundation that all other units build on. These questions pin down the toolchain and configuration choices.

## Question 1
What Python version should the scaffold target?

A) Python 3.12 (current LTS, broad CDK/Lambda support)
B) Python 3.13 (latest stable, newest features)
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 2
How should Python dependencies be managed?

A) pyproject.toml with pip (standard, simple)
B) pyproject.toml with uv (fast resolver, lockfile support)
C) requirements.txt with pip (traditional)
D) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 3
What CDK version constraint should be used?

A) Pin to latest stable (e.g., aws-cdk-lib==2.180.0) for reproducibility
B) Use minimum version with compatible range (e.g., aws-cdk-lib>=2.180.0,<3.0.0) for flexibility
C) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 4
What base image should the agent Dockerfile use?

A) public.ecr.aws/lambda/python:3.12 (AWS-optimized, ARM64 native)
B) python:3.12-slim (official Python, smaller footprint)
C) public.ecr.aws/docker/library/python:3.12-slim (ECR mirror of official)
D) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 5
What naming prefix should be used for stack names and exported values?

A) Project name from config (e.g., "myagent" → "myagent-FoundationStack")
B) Fixed prefix "agentcore" (e.g., "agentcore-FoundationStack")
C) AWS account alias or environment name (e.g., "dev-FoundationStack")
D) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 6
What default model ID should be configured for the agent runtime?

A) us.anthropic.claude-sonnet-4-20250514 (Claude Sonnet 4, strong general purpose)
B) us.amazon.nova-pro-v1:0 (Amazon Nova Pro, cost-effective)
C) us.anthropic.claude-3-5-sonnet-20241022-v2:0 (Claude 3.5 Sonnet v2, proven)
D) Leave as placeholder "CHANGE_ME" for user to configure
E) Other (please describe after [Answer]: tag below)

[Answer]: D

## Question 7
What Lambda runtime should gateway tool functions use?

A) Python 3.12 (matches agent runtime, consistent toolchain)
B) Python 3.13 (latest available Lambda runtime)
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 8
How should CDK snapshot tests be managed?

A) Store snapshots in tests/ alongside test files (simple, co-located)
B) Store snapshots in a dedicated tests/snapshots/ directory (clean separation)
C) Other (please describe after [Answer]: tag below)

[Answer]: A
