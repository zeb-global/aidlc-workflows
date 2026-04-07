# Infrastructure Design Questions — Unit 3: Agent Runtime

Most decisions are locked in from requirements and the official CloudFormation templates. These cover the remaining specifics.

## Question 1
How should the CodeBuild trigger work?

A) Lambda custom resource (cfnresponse) — matches official templates exactly, waits for build completion inline
B) CDK AwsCustomResource — simpler CDK code, but less control over polling
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 2
Should the agent source code be uploaded to S3 via CDK BucketDeployment, or should CodeBuild pull from the local agent/ directory via buildspec?

A) Inline buildspec that creates files in CodeBuild (matches official templates — no S3 upload needed)
B) S3 BucketDeployment from agent/ directory, CodeBuild pulls from S3
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 3
How should conditional Memory/Guardrail env vars be handled when those stacks are disabled?

A) Always set env vars — use empty string "" when disabled (simple, Runtime ignores empty values)
B) Conditionally include env vars only when Memory/Guardrails stack is enabled (cleaner but more complex CDK logic)
C) Other (please describe after [Answer]: tag below)

[Answer]: A
