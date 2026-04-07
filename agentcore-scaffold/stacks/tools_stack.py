"""ToolsStack — Browser automation and sandboxed code execution."""

import aws_cdk as cdk
from aws_cdk import aws_bedrockagentcore as bedrockagentcore
from constructs import Construct

from config import get_project_name, get_agentcore_name


class ToolsStack(cdk.Stack):
    """CfnBrowserCustom, CfnBrowserProfile, CfnCodeInterpreterCustom."""

    def __init__(self, scope: Construct, id: str, *, config: dict, **kwargs) -> None:
        super().__init__(scope, id, **kwargs)

        project_name = get_project_name(config)
        tools_cfg = config.get("stacks", {}).get("tools", {})
        browser_cfg = tools_cfg.get("browser", {})
        ci_cfg = tools_cfg.get("code_interpreter", {})

        execution_role_arn = cdk.Fn.import_value(f"{project_name}-ExecutionRoleArn")

        # ---- CfnBrowserCustom ----
        browser_props: dict = {
            "name": get_agentcore_name(f"{project_name}_browser"),
            "network_configuration": bedrockagentcore.CfnBrowserCustom.BrowserNetworkConfigurationProperty(
                network_mode=browser_cfg.get("network_mode", "PUBLIC"),
            ),
            "execution_role_arn": execution_role_arn,
            "browser_signing": bedrockagentcore.CfnBrowserCustom.BrowserSigningProperty(
                enabled=browser_cfg.get("signing_enabled", False),
            ),
            "description": f"Browser tool for {project_name}",
        }

        recording_cfg = browser_cfg.get("recording", {})
        if recording_cfg.get("enabled", False):
            artifacts_bucket_name = cdk.Fn.import_value(f"{project_name}-ArtifactsBucketName")
            browser_props["recording_config"] = bedrockagentcore.CfnBrowserCustom.RecordingConfigProperty(
                enabled=True,
                s3_location=bedrockagentcore.CfnBrowserCustom.S3LocationProperty(
                    bucket=artifacts_bucket_name,
                    prefix=recording_cfg.get("s3_prefix", "browser-recordings/"),
                ),
            )

        self._browser = bedrockagentcore.CfnBrowserCustom(self, "Browser", **browser_props)

        # ---- CfnBrowserProfile ----
        self._browser_profile = bedrockagentcore.CfnBrowserProfile(
            self, "BrowserProfile",
            name=get_agentcore_name(f"{project_name}_browser_profile"),
            description=f"Default browser profile for {project_name}",
        )

        # ---- CfnCodeInterpreterCustom ----
        self._code_interpreter = bedrockagentcore.CfnCodeInterpreterCustom(
            self, "CodeInterpreter",
            name=get_agentcore_name(f"{project_name}_code_interpreter"),
            network_configuration=bedrockagentcore.CfnCodeInterpreterCustom.CodeInterpreterNetworkConfigurationProperty(
                network_mode=ci_cfg.get("network_mode", "PUBLIC"),
            ),
            execution_role_arn=execution_role_arn,
            description=f"Code interpreter for {project_name}",
        )

        # ---- CfnOutput Exports ----
        cdk.CfnOutput(self, "BrowserIdOutput",
            value=self._browser.attr_browser_id,
            export_name=f"{project_name}-BrowserId",
        )
        cdk.CfnOutput(self, "BrowserProfileIdOutput",
            value=self._browser_profile.attr_profile_id,
            export_name=f"{project_name}-BrowserProfileId",
        )
        cdk.CfnOutput(self, "CodeInterpreterIdOutput",
            value=self._code_interpreter.attr_code_interpreter_id,
            export_name=f"{project_name}-CodeInterpreterId",
        )
