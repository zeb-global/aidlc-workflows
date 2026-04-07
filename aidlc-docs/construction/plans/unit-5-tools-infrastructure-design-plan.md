# Infrastructure Design Plan — Unit 5: Tools

## Overview
Map ToolsStack components (CfnBrowserCustom, CfnBrowserProfile, CfnCodeInterpreterCustom) to AWS resource configurations with IAM roles and config-driven parameters.

## Verified CDK L1 Constructs (aws-cdk-lib 2.248.0)

All three constructs are available as native L1s (no CfnResource fallback needed):

| Construct | Required Props | Optional Props | Key Attributes |
|---|---|---|---|
| `CfnBrowserCustom` | `name`, `network_configuration` | `browser_signing`, `description`, `execution_role_arn`, `recording_config`, `tags` | `attr_browser_arn`, `attr_browser_id` |
| `CfnBrowserProfile` | `name` | `description`, `tags` | `attr_profile_arn`, `attr_profile_id` |
| `CfnCodeInterpreterCustom` | `name`, `network_configuration` | `description`, `execution_role_arn`, `tags` | `attr_code_interpreter_arn`, `attr_code_interpreter_id` |

### Network Configuration Structures
- `BrowserNetworkConfigurationProperty`: `network_mode` (required), `vpc_config` (optional: `security_groups`, `subnets`)
- `CodeInterpreterNetworkConfigurationProperty`: `network_mode` (required), `vpc_config` (optional: `security_groups`, `subnets`)

## Plan Steps

- [x] Step 1: Generate infrastructure design questions
- [x] Step 2: Collect and analyze user answers
- [x] Step 3: Generate infrastructure design document
- [x] Step 4: Present completion message and await approval — APPROVED

## Questions

### Q1 — Network Mode
Both CfnBrowserCustom and CfnCodeInterpreterCustom require a `network_mode` setting. The scaffold currently uses `PUBLIC` for the Agent Runtime network config.

Should the Tools stack default to the same `PUBLIC` network mode, or should it use a separate config key so users can independently control Browser vs CodeInterpreter networking?

A) Same `PUBLIC` default for both, single `network_mode` key under `stacks.tools`
B) Separate keys: `stacks.tools.browser.network_mode` and `stacks.tools.code_interpreter.network_mode`, both defaulting to `PUBLIC`
C) Reuse the agent runtime's `network_mode` from `stacks.agent_runtime`

[Answer]: B

### Q2 — Browser Recording
CfnBrowserCustom supports an optional `recording_config` (enabled + S3 location for session recordings). This is useful for debugging agent browser interactions.

Should the scaffold include recording config as a toggleable option in default.yaml?

A) Yes — add `recording.enabled: false` and `recording.s3_prefix` under `stacks.tools.browser`, wired to Foundation's artifacts bucket
B) Yes — but create a dedicated S3 bucket for browser recordings
C) No — omit recording config entirely, users can add it later

[Answer]: A

### Q3 — Browser Signing
CfnBrowserCustom has an optional `browser_signing` property (enabled: bool). This controls whether browser sessions are cryptographically signed.

Should the scaffold include browser signing config?

A) Yes — add `browser_signing.enabled: false` as a toggleable config option
B) No — omit it, users can add later

[Answer]: A

### Q4 — Execution Role Strategy
The component design says "tool execution IAM roles." CfnBrowserCustom and CfnCodeInterpreterCustom both accept an optional `execution_role_arn`.

What IAM role strategy should the Tools stack use?

A) Reuse Foundation's ExecutionRoleArn (import via Fn.import_value) — simplest, consistent with other stacks
B) Create one shared Tools execution role within ToolsStack — scoped to browser + code interpreter permissions
C) Create separate roles per tool (one for Browser, one for CodeInterpreter) — most granular

[Answer]: A

### Q5 — CfnOutput Exports
What identifiers should ToolsStack export for downstream consumption?

A) BrowserId, BrowserProfileId, CodeInterpreterId (all three)
B) BrowserId and CodeInterpreterId only (profile is internal detail)
C) No exports — Tools stack is a leaf with no downstream consumers

[Answer]: A

### Q6 — Config Structure
How should the tools config section in default.yaml be structured?

A) Flat: `stacks.tools.enabled`, `stacks.tools.network_mode`, `stacks.tools.browser_signing_enabled`
B) Nested by tool: `stacks.tools.browser.network_mode`, `stacks.tools.code_interpreter.network_mode`
C) Minimal: just `stacks.tools.enabled` with all other values hardcoded as sensible defaults

[Answer]: B
