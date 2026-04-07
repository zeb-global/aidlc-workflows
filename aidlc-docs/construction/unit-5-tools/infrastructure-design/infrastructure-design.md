# Infrastructure Design — Unit 5: Tools

## Overview
ToolsStack provisions 3 AgentCore resources for browser automation and sandboxed code execution. Depends on Foundation (ExecutionRoleArn, ArtifactsBucketArn). Exports BrowserId, BrowserProfileId, CodeInterpreterId.

## Design Decisions Summary

| Question | Decision |
|---|---|
| Network mode | Separate per tool (`stacks.tools.browser.network_mode`, `stacks.tools.code_interpreter.network_mode`), both default `PUBLIC` |
| Browser recording | Toggleable via config, wired to Foundation's artifacts bucket |
| Browser signing | Toggleable via config, default `false` |
| Execution role | Reuse Foundation's ExecutionRoleArn via Fn.import_value |
| Exports | All three: BrowserId, BrowserProfileId, CodeInterpreterId |
| Config structure | Nested by tool under `stacks.tools` |

## Resources

### CfnBrowserCustom
| Property | Value |
|---|---|
| Name | `{project_name}_browser` (via `get_agentcore_name`) |
| NetworkConfiguration | `BrowserNetworkConfigurationProperty(network_mode=config browser.network_mode, default "PUBLIC")` |
| ExecutionRoleArn | `Fn.import_value(f"{project_name}-ExecutionRoleArn")` |
| BrowserSigning | `BrowserSigningProperty(enabled=config browser.signing_enabled, default False)` |
| RecordingConfig | Conditional — only set when `config browser.recording.enabled` is `True`. Uses `RecordingConfigProperty(enabled=True, s3_location=S3LocationProperty(bucket=Fn.import_value ArtifactsBucketName, prefix=config browser.recording.s3_prefix))` |
| Description | `"Browser tool for {project_name}"` |

**Note on RecordingConfig**: Foundation currently exports `ArtifactsBucketArn`. For recording config we need the bucket name. Two options: (1) add a new `ArtifactsBucketName` export to Foundation, or (2) parse the name from the ARN using `Fn.select(5, Fn.split(":", arn))`. Option 2 avoids modifying Foundation. However, S3 bucket ARNs use format `arn:aws:s3:::bucket-name` so we'd use `Fn.select(5, Fn.split(":::", arn))`. Simpler: add a `ArtifactsBucketName` CfnOutput to Foundation during code generation.

### CfnBrowserProfile
| Property | Value |
|---|---|
| Name | `{project_name}_browser_profile` (via `get_agentcore_name`) |
| Description | `"Default browser profile for {project_name}"` |

### CfnCodeInterpreterCustom
| Property | Value |
|---|---|
| Name | `{project_name}_code_interpreter` (via `get_agentcore_name`) |
| NetworkConfiguration | `CodeInterpreterNetworkConfigurationProperty(network_mode=config code_interpreter.network_mode, default "PUBLIC")` |
| ExecutionRoleArn | `Fn.import_value(f"{project_name}-ExecutionRoleArn")` |
| Description | `"Code interpreter for {project_name}"` |

## Config Schema (default.yaml additions)

```yaml
  tools:
    enabled: true
    browser:
      network_mode: "PUBLIC"
      signing_enabled: false
      recording:
        enabled: false
        s3_prefix: "browser-recordings/"
    code_interpreter:
      network_mode: "PUBLIC"
```

## Cross-Stack Dependencies

```
FoundationStack
  |
  +---> ToolsStack (imports ExecutionRoleArn, ArtifactsBucketName)
```

ToolsStack depends on Foundation only. No dependency on Memory/Guardrails, Agent Runtime, or Gateway.

## CfnOutput Exports

| Export | Value | Source |
|---|---|---|
| `{project_name}-BrowserId` | `browser.attr_browser_id` | CfnBrowserCustom |
| `{project_name}-BrowserProfileId` | `browser_profile.attr_profile_id` | CfnBrowserProfile |
| `{project_name}-CodeInterpreterId` | `code_interpreter.attr_code_interpreter_id` | CfnCodeInterpreterCustom |

## Foundation Stack Modification

During code generation, add one new CfnOutput to FoundationStack:

```python
cdk.CfnOutput(self, "ArtifactsBucketNameOutput",
    value=self._artifacts_bucket.bucket_name,  # or ref for CfnBucket
    export_name=f"{project_name}-ArtifactsBucketName",
)
```

This enables ToolsStack to reference the bucket name for browser recording config without ARN parsing.

## Validation Criteria

- `cdk synth ToolsStack` succeeds
- 3 AgentCore resource types present: `AWS::BedrockAgentCore::BrowserCustom`, `AWS::BedrockAgentCore::BrowserProfile`, `AWS::BedrockAgentCore::CodeInterpreterCustom`
- Both Browser and CodeInterpreter have `NetworkConfiguration` with `NetworkMode`
- Browser has `ExecutionRoleArn` set
- CodeInterpreter has `ExecutionRoleArn` set
- 3 CfnOutputs present
- Recording config only present when `recording.enabled: true`
- Config uses nested structure under `stacks.tools.browser` and `stacks.tools.code_interpreter`
