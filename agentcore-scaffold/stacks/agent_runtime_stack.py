"""AgentRuntimeStack — container build pipeline and AgentCore Runtime."""

import aws_cdk as cdk
from aws_cdk import (
    aws_bedrockagentcore as bedrockagentcore,
    aws_codebuild as codebuild,
    aws_ecr as ecr,
    aws_iam as iam,
    aws_lambda as lambda_,
    Fn,
    RemovalPolicy,
)
from constructs import Construct

from config import get_project_name, get_agentcore_name, is_stack_enabled


class AgentRuntimeStack(cdk.Stack):
    """ECR, CodeBuild (ARM64), Lambda Waiter, CfnRuntime, CfnRuntimeEndpoint."""

    def __init__(self, scope: Construct, id: str, *, config: dict, **kwargs) -> None:
        super().__init__(scope, id, **kwargs)

        project_name = get_project_name(config)
        rt_cfg = config.get("stacks", {}).get("agent_runtime", {})

        # ---- ECR Repository ----
        self._ecr_repo = ecr.CfnRepository(
            self, "AgentRepo",
            repository_name=f"{self.stack_name}-agent-repo",
            image_tag_mutability="MUTABLE",
            empty_on_delete=True,
            image_scanning_configuration=ecr.CfnRepository.ImageScanningConfigurationProperty(
                scan_on_push=True,
            ),
            lifecycle_policy=ecr.CfnRepository.LifecyclePolicyProperty(
                lifecycle_policy_text='{"rules":[{"rulePriority":1,"selection":{"tagStatus":"any","countType":"imageCountMoreThan","countNumber":'
                + str(rt_cfg.get("ecr_max_images", 5))
                + '},"action":{"type":"expire"}}]}',
            ),
        )
        self._ecr_repo.apply_removal_policy(RemovalPolicy.DESTROY)

        # ---- CodeBuild IAM Role ----
        self._codebuild_role = iam.CfnRole(
            self, "CodeBuildRole",
            role_name=f"{project_name}-codebuild-role",
            assume_role_policy_document={
                "Version": "2012-10-17",
                "Statement": [{"Effect": "Allow", "Principal": {"Service": "codebuild.amazonaws.com"}, "Action": "sts:AssumeRole"}],
            },
            policies=[iam.CfnRole.PolicyProperty(
                policy_name="CodeBuildPolicy",
                policy_document={
                    "Version": "2012-10-17",
                    "Statement": [
                        {"Sid": "CloudWatchLogs", "Effect": "Allow",
                         "Action": ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"],
                         "Resource": f"arn:aws:logs:{cdk.Aws.REGION}:{cdk.Aws.ACCOUNT_ID}:log-group:/aws/codebuild/*"},
                        {"Sid": "ECRAccess", "Effect": "Allow",
                         "Action": ["ecr:BatchCheckLayerAvailability", "ecr:GetDownloadUrlForLayer", "ecr:BatchGetImage",
                                    "ecr:GetAuthorizationToken", "ecr:PutImage", "ecr:InitiateLayerUpload",
                                    "ecr:UploadLayerPart", "ecr:CompleteLayerUpload"],
                         "Resource": [self._ecr_repo.attr_arn, "*"]},
                    ],
                },
            )],
        )

        # ---- CodeBuild Project (ARM64, inline buildspec) ----
        self._build_project = codebuild.CfnProject(
            self, "AgentBuildProject",
            name=f"{self.stack_name}-agent-build",
            description=f"Build agent Docker image for {self.stack_name}",
            service_role=self._codebuild_role.attr_arn,
            artifacts=codebuild.CfnProject.ArtifactsProperty(type="NO_ARTIFACTS"),
            environment=codebuild.CfnProject.EnvironmentProperty(
                type="ARM_CONTAINER",
                compute_type="BUILD_GENERAL1_LARGE",
                image="aws/codebuild/amazonlinux2-aarch64-standard:3.0",
                privileged_mode=True,
                environment_variables=[
                    codebuild.CfnProject.EnvironmentVariableProperty(name="AWS_DEFAULT_REGION", value=cdk.Aws.REGION),
                    codebuild.CfnProject.EnvironmentVariableProperty(name="AWS_ACCOUNT_ID", value=cdk.Aws.ACCOUNT_ID),
                    codebuild.CfnProject.EnvironmentVariableProperty(name="IMAGE_REPO_NAME", value=self._ecr_repo.ref),
                    codebuild.CfnProject.EnvironmentVariableProperty(name="IMAGE_TAG", value="latest"),
                ],
            ),
            source=codebuild.CfnProject.SourceProperty(
                type="NO_SOURCE",
                build_spec=self._build_spec(),
            ),
        )

        # ---- Lambda Waiter IAM Role ----
        self._waiter_role = iam.CfnRole(
            self, "WaiterRole",
            role_name=f"{project_name}-build-waiter-role",
            assume_role_policy_document={
                "Version": "2012-10-17",
                "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}],
            },
            managed_policy_arns=["arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"],
            policies=[iam.CfnRole.PolicyProperty(
                policy_name="WaiterPolicy",
                policy_document={
                    "Version": "2012-10-17",
                    "Statement": [
                        {"Sid": "CodeBuildAccess", "Effect": "Allow",
                         "Action": ["codebuild:StartBuild", "codebuild:BatchGetBuilds", "codebuild:BatchGetProjects"],
                         "Resource": self._build_project.attr_arn},
                    ],
                },
            )],
        )

        # ---- Lambda Waiter Function (L1 with inline code, matches official template) ----
        self._waiter_fn = lambda_.CfnFunction(
            self, "BuildWaiterFn",
            function_name=f"{project_name}-build-waiter",
            runtime="python3.12",
            handler="index.handler",
            role=self._waiter_role.attr_arn,
            timeout=900,
            code=lambda_.CfnFunction.CodeProperty(
                zip_file=open("custom_constructs/build_waiter/handler/index.py").read()
                if __import__("os").path.exists("custom_constructs/build_waiter/handler/index.py")
                else "# placeholder",
            ),
        )

        # ---- Custom Resource: Trigger CodeBuild ----
        self._build_trigger = cdk.CfnResource(
            self, "TriggerImageBuild",
            type="Custom::CodeBuildTrigger",
            properties={
                "ServiceToken": self._waiter_fn.attr_arn,
                "ProjectName": self._build_project.ref,
                "WaitForCompletion": "true",
            },
        )
        self._build_trigger.add_dependency(self._ecr_repo)
        self._build_trigger.add_dependency(self._build_project)

        # ---- Cross-stack imports ----
        execution_role_arn = Fn.import_value(f"{project_name}-ExecutionRoleArn")
        user_pool_id = Fn.import_value(f"{project_name}-UserPoolId")
        user_pool_client_id = Fn.import_value(f"{project_name}-UserPoolClientId")

        # Memory/Guardrails imports (empty string if stack disabled)
        mg_enabled = is_stack_enabled(config, "memory_guardrails")
        memory_id = Fn.import_value(f"{project_name}-MemoryId") if mg_enabled else ""
        guardrail_id = Fn.import_value(f"{project_name}-GuardrailId") if mg_enabled else ""
        guardrail_version = Fn.import_value(f"{project_name}-GuardrailVersion") if mg_enabled else ""

        # ---- CfnRuntime ----
        discovery_url = Fn.join("", [
            "https://cognito-idp.", cdk.Aws.REGION,
            ".amazonaws.com/", user_pool_id,
            "/.well-known/openid-configuration",
        ])

        self._runtime = bedrockagentcore.CfnRuntime(
            self, "AgentRuntime",
            agent_runtime_name=get_agentcore_name(f"{project_name}_runtime"),
            agent_runtime_artifact=bedrockagentcore.CfnRuntime.AgentRuntimeArtifactProperty(
                container_configuration=bedrockagentcore.CfnRuntime.ContainerConfigurationProperty(
                    container_uri=f"{self._ecr_repo.attr_repository_uri}:latest",
                ),
            ),
            role_arn=execution_role_arn,
            network_configuration=bedrockagentcore.CfnRuntime.NetworkConfigurationProperty(
                network_mode=rt_cfg.get("network_mode", "PUBLIC"),
            ),
            protocol_configuration=rt_cfg.get("protocol", "HTTP"),
            authorizer_configuration=bedrockagentcore.CfnRuntime.AuthorizerConfigurationProperty(
                custom_jwt_authorizer=bedrockagentcore.CfnRuntime.CustomJWTAuthorizerConfigurationProperty(
                    discovery_url=discovery_url,
                    allowed_clients=[user_pool_client_id],
                ),
            ),
            environment_variables={
                "MEMORY_ID": memory_id,
                "GUARDRAIL_ID": guardrail_id,
                "GUARDRAIL_VERSION": guardrail_version,
                "MODEL_ID": rt_cfg.get("model_id", "CHANGE_ME"),
                "AWS_REGION": cdk.Aws.REGION,
            },
            description=f"Agent runtime for {project_name}",
        )
        self._runtime.add_dependency(self._build_trigger)

        # ---- CfnRuntimeEndpoint ----
        self._endpoint = bedrockagentcore.CfnRuntimeEndpoint(
            self, "AgentRuntimeEndpoint",
            agent_runtime_id=self._runtime.attr_agent_runtime_id,
            name=get_agentcore_name(f"{project_name}_endpoint"),
            description="Default endpoint",
        )

        # ---- CfnOutput Exports ----
        cdk.CfnOutput(self, "RuntimeArnOutput",
            value=self._runtime.attr_agent_runtime_arn,
            export_name=f"{project_name}-RuntimeArn",
        )
        cdk.CfnOutput(self, "RuntimeIdOutput",
            value=self._runtime.attr_agent_runtime_id,
            export_name=f"{project_name}-RuntimeId",
        )

    @staticmethod
    def _build_spec() -> str:
        """Inline buildspec for ARM64 agent container build."""
        return """version: 0.2
phases:
  pre_build:
    commands:
      - echo Logging in to Amazon ECR...
      - aws ecr get-login-password --region $AWS_DEFAULT_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_DEFAULT_REGION.amazonaws.com
  build:
    commands:
      - echo Building ARM64 agent image...
      - |
        cat > requirements.txt << 'EOF'
        bedrock-agentcore
        strands-agents
        strands-agents-tools
        boto3
        EOF
      - |
        cat > my_agent.py << 'PYEOF'
        from bedrock_agentcore.runtime import BedrockAgentCoreApp
        from strands import Agent
        import os
        app = BedrockAgentCoreApp()
        @app.entrypoint
        async def invoke(payload=None):
            query = payload.get("prompt", "Hello!") if payload else "Hello!"
            agent = Agent(system_prompt="You are a helpful assistant.", name="MyAgent")
            result = agent(query)
            return {"status": "success", "response": result.message["content"][0]["text"]}
        if __name__ == "__main__":
            app.run()
        PYEOF
      - |
        cat > Dockerfile << 'DEOF'
        FROM public.ecr.aws/docker/library/python:3.12-slim
        WORKDIR /app
        COPY requirements.txt .
        RUN pip install --no-cache-dir -r requirements.txt
        RUN pip install aws-opentelemetry-distro>=0.10.1
        RUN useradd -m -u 1000 bedrock_agentcore
        USER bedrock_agentcore
        EXPOSE 8080
        COPY . .
        CMD ["opentelemetry-instrument", "python", "-m", "my_agent"]
        DEOF
      - docker build -t $IMAGE_REPO_NAME:latest .
      - docker tag $IMAGE_REPO_NAME:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_DEFAULT_REGION.amazonaws.com/$IMAGE_REPO_NAME:latest
  post_build:
    commands:
      - docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_DEFAULT_REGION.amazonaws.com/$IMAGE_REPO_NAME:latest
      - echo Image pushed successfully
"""
