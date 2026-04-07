# Infrastructure Design Plan — Unit 6: Observability & Evaluations

## Overview
Map ObservabilityEvaluationsStack components to AWS resource configurations. This is the most complex stack — combines CloudWatch Vended Logs delivery, optional Firehose usage pipeline, and AgentCore Evaluator/OnlineEvaluationConfig.

## Key Finding from AWS Docs Audit
AgentCore **generates** observability data automatically (metrics, logs, traces, spans) but does NOT configure **delivery destinations** automatically (except a default CWL log group for runtime). The scaffold must provision the delivery plumbing via `AWS::Logs::DeliverySource/DeliveryDestination/Delivery` CloudFormation resources.

The official AgentCore example template (end-to-end-weather-agent) confirms this pattern — it provisions DeliverySource → DeliveryDestination → Delivery for both APPLICATION_LOGS (→ CWL) and TRACES (→ X-Ray).

## Verified CDK L1 Constructs (aws-cdk-lib 2.248.0)

| Construct | Required Props | Key Attributes |
|---|---|---|
| `CfnEvaluator` | `evaluator_config`, `evaluator_name`, `level` | `attr_evaluator_arn`, `attr_evaluator_id` |
| `CfnOnlineEvaluationConfig` | `data_source_config`, `evaluation_execution_role_arn`, `evaluators`, `online_evaluation_config_name`, `rule` | `attr_online_evaluation_config_arn`, `attr_online_evaluation_config_id` |

### CfnEvaluator.EvaluatorConfigProperty
- `llm_as_aJudge`: LlmAsAJudgeEvaluatorConfigProperty
  - `instructions` (str), `model_config` (EvaluatorModelConfigProperty), `rating_scale` (RatingScaleProperty)

### CfnOnlineEvaluationConfig Required Sub-Properties
- `data_source_config`: CloudWatchLogsInputConfigProperty (log_group_names, service_names)
- `evaluation_execution_role_arn`: IAM role ARN
- `evaluators`: list of EvaluatorReferenceProperty (evaluator_id)
- `rule`: RuleProperty with SamplingConfigProperty (sampling_percentage)
- `execution_status`: optional (ENABLED/DISABLED)

## Plan Steps

- [x] Step 1: Generate infrastructure design questions
- [x] Step 2: Collect and analyze user answers
- [x] Step 3: Generate infrastructure design document
- [x] Step 4: Present completion message and await approval — APPROVED

## Questions

### Q1 — Observability Scope
The original design calls for 3 delivery pipelines (APPLICATION_LOGS → CWL, TRACES → X-Ray, USAGE_LOGS → Firehose). However, the USAGE_LOGS → Firehose → Lambda → DynamoDB pipeline is a significant custom addition (Firehose stream, Lambda transform function, IAM roles).

Should the scaffold include the full Firehose usage pipeline, or keep it simpler?

A) Full pipeline: APPLICATION_LOGS + TRACES + USAGE_LOGS (Firehose → Lambda → DynamoDB) — as originally designed
B) Core only: APPLICATION_LOGS (→ CWL) + TRACES (→ X-Ray) — matches the official example template pattern. Skip Firehose/Lambda/DynamoDB usage pipeline.
C) Core + placeholder: APPLICATION_LOGS + TRACES provisioned, USAGE_LOGS delivery source created but destination left as a TODO comment for users

[Answer]: B

### Q2 — X-Ray Transaction Search Custom Resource
The original design includes a Lambda custom resource to enable X-Ray Transaction Search. This requires an API call (`cloudwatch:EnableTransactionSearch`) that isn't a CloudFormation resource.

Should the scaffold include this custom resource?

A) Yes — include Lambda + CustomResource to enable Transaction Search automatically
B) No — document it as a manual post-deploy step. Keeps the stack simpler and avoids custom resource complexity.

[Answer]: B

### Q3 — Evaluator Model Configuration
CfnEvaluator requires an LLM-as-a-Judge config with a model_id. The scaffold needs a default.

A) Use a config key `stacks.observability_evaluations.evaluator.model_id` defaulting to the same model as the agent runtime (from `stacks.agent_runtime.model_id`)
B) Hardcode a sensible default evaluator model (e.g., `anthropic.claude-haiku-4-5-20251001-v1:0`) in the stack, overridable via config
C) Use a separate config key with its own default, independent of the runtime model

[Answer]: C

### Q4 — Evaluator Instructions
CfnEvaluator requires `instructions` (the judge prompt). Should the scaffold:

A) Include a sensible default evaluation prompt in config (e.g., "Evaluate the agent response for helpfulness, accuracy, and safety")
B) Use a minimal placeholder that users must customize
C) Load instructions from a file (e.g., `config/evaluator_prompt.txt`)

[Answer]: A

### Q5 — Evaluation Execution Role
CfnOnlineEvaluationConfig requires an `evaluation_execution_role_arn`. This role needs permissions to read CloudWatch logs and invoke Bedrock models.

A) Create a dedicated evaluation IAM role within ObservabilityEvaluationsStack
B) Reuse Foundation's ExecutionRoleArn

[Answer]: A

### Q6 — Log Group Naming
The vended logs log group needs a name. The official pattern is `/aws/vendedlogs/bedrock-agentcore/runtime/{runtimeId}`.

Since RuntimeId is imported from AgentRuntimeStack, should the log group name:

A) Use the RuntimeId import: `/aws/vendedlogs/bedrock-agentcore/runtime/{Fn.import_value RuntimeId}`
B) Use the project name: `/aws/vendedlogs/bedrock-agentcore/runtime/{project_name}` — simpler, no cross-stack token in name

[Answer]: A
