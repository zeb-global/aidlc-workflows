# Code Summary — Unit 6: Observability & Evaluations

## Files Modified
- `agentcore-scaffold/config/default.yaml` — Expanded `stacks.observability_evaluations` with log_retention_days, evaluator model/instructions/level, online_evaluation sampling/status

## Files Created
- `agentcore-scaffold/stacks/observability_evaluations_stack.py` — ObservabilityEvaluationsStack with CWL LogGroup, 2 delivery pipelines (APPLICATION_LOGS + TRACES), evaluation IAM role, CfnEvaluator, CfnOnlineEvaluationConfig
- `agentcore-scaffold/tests/test_observability_evaluations_stack.py` — 9 tests (snapshot, log group, 2 sources, 2 destinations, 2 deliveries, IAM role, evaluator, online eval config, exports)

## Resources Provisioned
| Resource Type | Count | Purpose |
|---|---|---|
| AWS::Logs::LogGroup | 1 | Vended logs for runtime |
| AWS::Logs::DeliverySource | 2 | APPLICATION_LOGS + TRACES sources |
| AWS::Logs::DeliveryDestination | 2 | CWL + X-Ray destinations |
| AWS::Logs::Delivery | 2 | Connect sources to destinations |
| AWS::IAM::Role | 1 | Evaluation execution role |
| AWS::BedrockAgentCore::Evaluator | 1 | LLM-as-a-Judge evaluator |
| AWS::BedrockAgentCore::OnlineEvaluationConfig | 1 | Continuous monitoring config |

## Test Results
- 56 tests passing (47 existing + 9 new)
- All stacks synthesize successfully
