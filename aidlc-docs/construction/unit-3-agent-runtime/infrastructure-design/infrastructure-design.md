# Infrastructure Design — Unit 3: Agent Runtime

## Overview
AgentRuntimeStack provisions the container build pipeline and AgentCore Runtime deployment. Most complex stack — ECR, CodeBuild (ARM64), Lambda Waiter, CfnRuntime with Cognito JWT auth, CfnRuntimeEndpoint. Imports from Foundation and Memory/Guardrails stacks.

## ECR Repository

| Property | Value |
|---|---|
| RepositoryName | `{stack_name}-agent-repo` |
| ImageTagMutability | MUTABLE |
| EmptyOnDelete | true |
| ImageScanningConfiguration | ScanOnPush: true |
| Lifecycle | maxImageCount from config (default 5) |

## CodeBuild Project (ARM64)

| Property | Value |
|---|---|
| Environment.Type | ARM_CONTAINER |
| Environment.ComputeType | BUILD_GENERAL1_LARGE |
| Environment.Image | aws/codebuild/amazonlinux2-aarch64-standard:3.0 |
| PrivilegedMode | true (Docker-in-Docker) |
| Source.Type | NO_SOURCE (inline buildspec) |
| Artifacts.Type | NO_ARTIFACTS |

### Buildspec (inline, creates agent code in CodeBuild)
Matches official template pattern — creates requirements.txt, agent code, and Dockerfile inline:
1. Pre-build: ECR login
2. Build: Create files, `docker build`, `docker tag`
3. Post-build: `docker push`

### CodeBuild IAM Role
- Trust: `codebuild.amazonaws.com`
- Policies: CloudWatch Logs (`/aws/codebuild/*`), ECR (push/pull), ECR auth token

## Lambda Waiter Custom Resource

Lambda function that triggers CodeBuild and polls for completion. Matches the official CloudFormation template pattern exactly.

| Property | Value |
|---|---|
| Runtime | python3.12 |
| Timeout | 900 seconds (15 min — Lambda max) |
| Handler | index.handler |
| Code | ZipFile (inline) |

### Waiter Logic
1. On Create/Update: call `codebuild.start_build()`
2. Poll `codebuild.batch_get_builds()` every 30 seconds
3. On SUCCEEDED: `cfnresponse.send(SUCCESS)`
4. On FAILED/FAULT/STOPPED/TIMED_OUT: `cfnresponse.send(FAILED)`
5. On Delete: `cfnresponse.send(SUCCESS)` (no-op)

### Waiter IAM Role
- Trust: `lambda.amazonaws.com`
- Managed: `AWSLambdaBasicExecutionRole`
- Inline: `codebuild:StartBuild`, `codebuild:BatchGetBuilds` (scoped to project ARN)

## CfnRuntime (AWS::BedrockAgentCore::Runtime)

| Property | Value | Source |
|---|---|---|
| AgentRuntimeName | `{project_name}_runtime` (underscores) | Config |
| AgentRuntimeArtifact | ContainerConfiguration.ContainerUri | ECR repo URI + `:latest` |
| RoleArn | ExecutionRoleArn | Fn.import_value from Foundation |
| NetworkConfiguration.NetworkMode | PUBLIC (default) | Config |
| ProtocolConfiguration | HTTP (default) | Config |
| AuthorizerConfiguration | CustomJWTAuthorizer | See below |
| EnvironmentVariables | See below | Cross-stack imports + config |

### AuthorizerConfiguration
```yaml
AuthorizerConfiguration:
  CustomJwtAuthorizer:
    DiscoveryUrl: https://cognito-idp.{region}.amazonaws.com/{user_pool_id}/.well-known/openid-configuration
    AllowedClients:
      - {user_pool_client_id}
```
- `user_pool_id` from `Fn.import_value("{project_name}-UserPoolId")`
- `user_pool_client_id` from `Fn.import_value("{project_name}-UserPoolClientId")`

### EnvironmentVariables
| Key | Value | Source |
|---|---|---|
| MEMORY_ID | Memory ID or "" | Fn.import_value or "" if disabled |
| GUARDRAIL_ID | Guardrail ID or "" | Fn.import_value or "" if disabled |
| GUARDRAIL_VERSION | Guardrail version or "" | Fn.import_value or "" if disabled |
| MODEL_ID | From config | Config (default "CHANGE_ME") |
| AWS_REGION | Stack region | cdk.Aws.REGION |

### Dependency
CfnRuntime depends on the CodeBuild custom resource (build must complete before Runtime references the container image).

## CfnRuntimeEndpoint (AWS::BedrockAgentCore::RuntimeEndpoint)

| Property | Value |
|---|---|
| AgentRuntimeId | Runtime's AgentRuntimeId |
| Name | `{project_name}_endpoint` |
| Description | "Default endpoint" |

## Cross-Stack Imports

| Import | Export Name | Source Stack |
|---|---|---|
| ExecutionRoleArn | `{project_name}-ExecutionRoleArn` | Foundation |
| UserPoolId | `{project_name}-UserPoolId` | Foundation |
| UserPoolClientId | `{project_name}-UserPoolClientId` | Foundation |
| MemoryId | `{project_name}-MemoryId` | Memory/Guardrails |
| GuardrailId | `{project_name}-GuardrailId` | Memory/Guardrails |
| GuardrailVersion | `{project_name}-GuardrailVersion` | Memory/Guardrails |

## CfnOutput Exports

| Export Name | Value | Consumed By |
|---|---|---|
| `{project_name}-RuntimeArn` | Runtime ARN | Unit 6 (Observability) |
| `{project_name}-RuntimeId` | Runtime ID | Unit 6 (Observability) |

## Validation Criteria
- `cdk synth AgentRuntimeStack` succeeds
- CfnRuntime has AgentRuntimeArtifact with ContainerUri
- CfnRuntime has AuthorizerConfiguration with DiscoveryUrl
- CfnRuntime depends on CodeBuild custom resource
- CfnRuntimeEndpoint references the Runtime
- CodeBuild uses ARM_CONTAINER type
- All 2 CfnOutputs present
- Lambda Waiter has 900s timeout
