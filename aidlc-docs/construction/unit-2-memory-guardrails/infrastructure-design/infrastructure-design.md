# Infrastructure Design — Unit 2: Memory & Guardrails

## Overview
MemoryGuardrailsStack provisions AgentCore Memory (CfnMemory) with configurable strategies, Bedrock Guardrails (CfnGuardrail + CfnGuardrailVersion), and a Memory execution IAM role. Exports MemoryId, GuardrailId, GuardrailVersion for Unit 3 (Agent Runtime).

## CfnMemory

| Property | Value | Notes |
|---|---|---|
| Name | `{project_name}_memory` (underscores for AgentCore) | Required, pattern `^[a-zA-Z][a-zA-Z0-9_]{0,47}$` |
| EventExpiryDuration | From config (default 30) | Required, integer 3-365 days |
| MemoryExecutionRoleArn | Memory IAM role ARN | Optional but needed for strategies |
| MemoryStrategies | From config (default: SEMANTIC) | Optional array of MemoryStrategy |

### MemoryStrategy Structure (CloudFormation)
```yaml
MemoryStrategies:
  - SemanticMemoryStrategy:
      Name: "semantic"
      Namespaces:
        - "default"
```

## Memory Execution IAM Role

Minimal custom inline policy — scoped to Memory operations only.

### Trust Policy
Same confused deputy pattern as Foundation:
- Principal: `bedrock-agentcore.amazonaws.com`
- Conditions: SourceAccount + SourceArn

### Inline Policy (minimal, Memory-scoped)

| Sid | Actions | Resource | Purpose |
|---|---|---|---|
| MemoryAccess | bedrock-agentcore:* (Memory operations) | `arn:aws:bedrock-agentcore:{region}:{account}:memory/*` | Memory data operations |
| BedrockModelForMemory | bedrock:InvokeModel, bedrock:InvokeModelWithResponseStream | `arn:aws:bedrock:*::foundation-model/*`, `arn:aws:bedrock:{region}:{account}:*` | Model inference for semantic strategies |

## CfnGuardrail (AWS::Bedrock::Guardrail — NOT BedrockAgentCore)

| Property | Value | Notes |
|---|---|---|
| Name | `{project_name}-guardrail` | Required |
| BlockedInputMessaging | "Sorry, your request was blocked by content filters." | REQUIRED — no CloudFormation default |
| BlockedOutputsMessaging | "Sorry, the response was blocked by content filters." | REQUIRED — no CloudFormation default |
| ContentPolicyConfig | Content filters from config YAML | Optional |

### ContentPolicyConfig Structure
```yaml
ContentPolicyConfig:
  FiltersConfig:
    - Type: SEXUAL
      InputStrength: HIGH
      OutputStrength: HIGH
    - Type: VIOLENCE
      InputStrength: HIGH
      OutputStrength: HIGH
    - Type: HATE
      InputStrength: HIGH
      OutputStrength: HIGH
    - Type: INSULTS
      InputStrength: HIGH
      OutputStrength: HIGH
    - Type: MISCONDUCT
      InputStrength: HIGH
      OutputStrength: HIGH
    - Type: PROMPT_ATTACK
      InputStrength: HIGH
      OutputStrength: NONE
```

## CfnGuardrailVersion (AWS::Bedrock::GuardrailVersion)

| Property | Value | Notes |
|---|---|---|
| GuardrailIdentifier | Guardrail ID | Required |
| Description | "Initial version" | Optional |

Creates an immutable version of the guardrail for use by the Runtime.

## CfnOutput Exports

| Export Name | Value | Consumed By |
|---|---|---|
| `{project_name}-MemoryId` | Memory ID | Unit 3 (Runtime env var) |
| `{project_name}-GuardrailId` | Guardrail ID | Unit 3 (Runtime env var) |
| `{project_name}-GuardrailVersion` | Guardrail version | Unit 3 (Runtime env var) |

## Stack Constructor Signature
```python
class MemoryGuardrailsStack(cdk.Stack):
    def __init__(self, scope, id, *, config: dict, **kwargs):
        super().__init__(scope, id, **kwargs)
```

## Validation Criteria
- `cdk synth MemoryGuardrailsStack` succeeds
- CfnMemory has EventExpiryDuration in range 3-365
- CfnMemory Name matches AgentCore naming pattern (underscores, no hyphens)
- CfnGuardrail has BlockedInputMessaging and BlockedOutputsMessaging (both required)
- CfnGuardrailVersion references the guardrail
- All 3 CfnOutputs present
- Memory IAM role has confused deputy conditions
