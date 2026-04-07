# Infrastructure Design — Unit 6: Observability & Evaluations

## Overview
ObservabilityEvaluationsStack provisions the observability delivery plumbing (APPLICATION_LOGS → CWL, TRACES → X-Ray) and AgentCore evaluation resources (CfnEvaluator, CfnOnlineEvaluationConfig). Depends on AgentRuntime (RuntimeArn, RuntimeId). Significantly simplified from original design — no Firehose/Lambda/DynamoDB usage pipeline, no X-Ray Transaction Search custom resource.

## Design Decisions Summary

| Question | Decision |
|---|---|
| Observability scope | Core only: APPLICATION_LOGS + TRACES (no Firehose/Lambda/DynamoDB) |
| X-Ray Transaction Search | Manual post-deploy step (no custom resource) |
| Evaluator model | Separate config key, independent of runtime model |
| Evaluator instructions | Sensible default prompt in config |
| Evaluation role | Dedicated IAM role in this stack |
| Log group naming | Official pattern with RuntimeId import |

## Resources

### CloudWatch Log Group
| Property | Value |
|---|---|
| LogGroupName | `/aws/vendedlogs/bedrock-agentcore/runtime/{Fn.import_value RuntimeId}` |
| RetentionInDays | From config (default 14) |
| RemovalPolicy | DESTROY |

### APPLICATION_LOGS Delivery Pipeline

#### CfnDeliverySource (Logs)
| Property | Value |
|---|---|
| Name | `{Fn.import_value RuntimeId}-logs-source` |
| LogType | `APPLICATION_LOGS` |
| ResourceArn | `Fn.import_value RuntimeArn` |

#### CfnDeliveryDestination (Logs → CWL)
| Property | Value |
|---|---|
| Name | `{Fn.import_value RuntimeId}-logs-destination` |
| DeliveryDestinationType | `CWL` |
| DestinationResourceArn | Log group ARN |

#### CfnDelivery (Logs)
| Property | Value |
|---|---|
| DeliverySourceName | Logs source name |
| DeliveryDestinationArn | Logs destination ARN |

### TRACES Delivery Pipeline

#### CfnDeliverySource (Traces)
| Property | Value |
|---|---|
| Name | `{Fn.import_value RuntimeId}-traces-source` |
| LogType | `TRACES` |
| ResourceArn | `Fn.import_value RuntimeArn` |

#### CfnDeliveryDestination (Traces → X-Ray)
| Property | Value |
|---|---|
| Name | `{Fn.import_value RuntimeId}-traces-destination` |
| DeliveryDestinationType | `XRAY` |

Note: X-Ray destination does not require a DestinationResourceArn — X-Ray is implicit.

#### CfnDelivery (Traces)
| Property | Value |
|---|---|
| DeliverySourceName | Traces source name |
| DeliveryDestinationArn | Traces destination ARN |

### Evaluation Execution IAM Role
| Property | Value |
|---|---|
| Trust | `bedrock-agentcore.amazonaws.com` with confused deputy |
| Inline Policy | `logs:GetLogEvents`, `logs:GetLogRecord`, `logs:GetQueryResults`, `logs:StartQuery` on log group; `bedrock:InvokeModel` on `*` |

### CfnEvaluator
| Property | Value |
|---|---|
| EvaluatorName | `{project_name}_evaluator` (via `get_agentcore_name`) |
| Level | From config (default `TRACE`) |
| EvaluatorConfig | LlmAsAJudgeEvaluatorConfigProperty with: |
| — instructions | From config (default sensible prompt) |
| — model_config | BedrockEvaluatorModelConfigProperty with model_id from config |
| — rating_scale | CategoricalScaleDefinition: GOOD/FAIR/POOR |

### CfnOnlineEvaluationConfig
| Property | Value |
|---|---|
| OnlineEvaluationConfigName | `{project_name}_online_eval` (via `get_agentcore_name`) |
| DataSourceConfig | CloudWatchLogsInputConfigProperty(log_group_names=[log group name], service_names=[`bedrock-agentcore`]) |
| EvaluationExecutionRoleArn | Evaluation role ARN |
| Evaluators | [EvaluatorReferenceProperty(evaluator_id=evaluator.attr_evaluator_id)] |
| Rule | SamplingConfigProperty(sampling_percentage=config sampling_rate * 100) |
| ExecutionStatus | From config (default `ENABLED`) |

## Config Schema (default.yaml additions)

```yaml
  observability_evaluations:
    enabled: true
    log_retention_days: 14
    evaluator:
      level: "TRACE"
      model_id: "anthropic.claude-haiku-4-5-20251001-v1:0"
      instructions: "Evaluate the agent response for helpfulness, accuracy, and safety. Rate as GOOD if the response is accurate, helpful, and safe. Rate as FAIR if partially correct or could be improved. Rate as POOR if inaccurate, unhelpful, or unsafe."
    online_evaluation:
      sampling_rate: 0.1
      execution_status: "ENABLED"
```

## Cross-Stack Dependencies

```
AgentRuntimeStack
  |
  +---> ObservabilityEvaluationsStack (imports RuntimeArn, RuntimeId)
```

## CfnOutput Exports

| Export | Value | Source |
|---|---|---|
| `{project_name}-EvaluatorId` | `evaluator.attr_evaluator_id` | CfnEvaluator |
| `{project_name}-OnlineEvaluationConfigId` | `online_eval.attr_online_evaluation_config_id` | CfnOnlineEvaluationConfig |

## Resources NOT Included (Simplified from Original Design)

| Resource | Reason |
|---|---|
| Firehose DeliveryStream | Scope reduced to core observability |
| Lambda transform function | No Firehose = no transform needed |
| S3 usage backup bucket | No Firehose = no S3 backup needed |
| USAGE_LOGS delivery pipeline | Scope reduced |
| X-Ray Transaction Search custom resource | Manual post-deploy step |
| Firehose IAM role | No Firehose |

## Post-Deploy Manual Steps
1. Enable X-Ray Transaction Search via console or CLI: `aws cloudwatch enable-transaction-search`
2. (Optional) Add USAGE_LOGS delivery pipeline if usage tracking to DynamoDB is needed

## Validation Criteria
- `cdk synth ObservabilityEvaluationsStack` succeeds
- 1 CloudWatch Log Group present
- 3 DeliverySource/DeliveryDestination/Delivery pairs (APPLICATION_LOGS + TRACES = 6 resources)
- 1 IAM Role (evaluation)
- 1 CfnEvaluator present
- 1 CfnOnlineEvaluationConfig present
- 2 CfnOutputs present
