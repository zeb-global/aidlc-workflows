# Code Generation Plan — Unit 5: Tools

## Unit Context
- **Stack**: ToolsStack
- **Resources**: CfnBrowserCustom, CfnBrowserProfile, CfnCodeInterpreterCustom (all native L1)
- **Dependencies**: Foundation (ExecutionRoleArn, ArtifactsBucketName)
- **Exports**: BrowserId, BrowserProfileId, CodeInterpreterId
- **Config**: Nested by tool under `stacks.tools.browser` and `stacks.tools.code_interpreter`

## Steps

- [x] Step 1: Update Foundation — add `ArtifactsBucketName` CfnOutput export
  - File: `agentcore-scaffold/stacks/foundation_stack.py`
  - Add: `cdk.CfnOutput(self, "ArtifactsBucketNameOutput", value=self._artifacts_bucket.bucket_name, export_name=f"{project_name}-ArtifactsBucketName")`

- [x] Step 2: Update default.yaml — expand `stacks.tools` config with nested browser/code_interpreter keys
  - File: `agentcore-scaffold/config/default.yaml`
  - Replace flat `tools.enabled: true` with nested structure per infrastructure design

- [x] Step 3: Generate ToolsStack
  - File: `agentcore-scaffold/stacks/tools_stack.py`
  - CfnBrowserCustom with network config, signing, conditional recording
  - CfnBrowserProfile
  - CfnCodeInterpreterCustom with network config
  - Both use Foundation ExecutionRoleArn via Fn.import_value
  - 3 CfnOutputs

- [x] Step 4: Generate ToolsStack tests
  - File: `agentcore-scaffold/tests/test_tools_stack.py`
  - Snapshot test
  - Resource count assertions for all 3 AgentCore types
  - CfnOutput export assertions
  - Pattern: match existing test style (gateway tests)

- [x] Step 5: Run tests — verify all 42+ tests pass (existing + new tools tests)

- [x] Step 6: Generate code summary
  - File: `aidlc-docs/construction/unit-5-tools/code/code-summary.md`
