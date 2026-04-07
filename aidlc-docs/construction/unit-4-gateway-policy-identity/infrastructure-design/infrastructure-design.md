# Infrastructure Design — Unit 4: Gateway/Policy/Identity

## Overview
GatewayPolicyIdentityStack provisions 7 AgentCore resources for tool access, Cedar authorization, and outbound OAuth2 identity. Depends only on Foundation (ExecutionRoleArn). Exports GatewayId, PolicyEngineId.

## Resources

### CfnGateway
| Property | Value |
|---|---|
| Name | `{project_name}_gateway` (underscores) |
| AuthorizerType | From config (default CUSTOM_JWT) |
| ProtocolType | MCP |
| RoleArn | Fn.import_value ExecutionRoleArn |

### CfnPolicyEngine
| Property | Value |
|---|---|
| Name | `{project_name}_policy_engine` |

### CfnPolicy
| Property | Value |
|---|---|
| PolicyEngineIdentifier | PolicyEngine ID |
| PolicyType | CEDAR |
| Policy document | Cedar rules from config |

### CfnWorkloadIdentity
| Property | Value |
|---|---|
| Name | `{project_name}_workload_identity` |

### CfnOAuth2CredentialProvider
| Property | Value |
|---|---|
| Name | `{project_name}_oauth2_provider` |
| CredentialProviderVendor | From config (default GOOGLE) |

### CfnApiKeyCredentialProvider
| Property | Value |
|---|---|
| Name | `{project_name}_apikey_provider` |

### CfnGatewayTarget (per tool in gateway/tools/)
| Property | Value |
|---|---|
| GatewayIdentifier | Gateway ID |
| Name | Tool name from tool_spec.json |
| TargetConfiguration | Lambda function ARN (from Unit 5 or external) |

Note: For the scaffold, GatewayTarget is created with a placeholder configuration. Users wire actual Lambda targets after deploying tool functions.

### Gateway Execution IAM Role
- Trust: `bedrock-agentcore.amazonaws.com` with confused deputy
- Inline: scoped to gateway operations

## CfnOutput Exports
| Export | Value | Consumed By |
|---|---|---|
| `{project_name}-GatewayId` | Gateway ID | — |
| `{project_name}-PolicyEngineId` | PolicyEngine ID | — |

## Validation Criteria
- `cdk synth GatewayPolicyIdentityStack` succeeds
- All 7 AgentCore resource types present
- Gateway has AuthorizerType
- Policy references PolicyEngine
- 2 CfnOutputs present
