# Code Generation Plan — Unit 6: Observability & Evaluations

## Unit Context
- **Stack**: ObservabilityEvaluationsStack
- **Resources**: CWL LogGroup, 2x DeliverySource/Destination/Delivery (logs + traces), IAM Role, CfnEvaluator, CfnOnlineEvaluationConfig
- **Dependencies**: AgentRuntime (RuntimeArn, RuntimeId)
- **Exports**: EvaluatorId, OnlineEvaluationConfigId
- **Config**: Under `stacks.observability_evaluations`

## Steps

- [x] Step 1: Update default.yaml — expand `stacks.observability_evaluations` config
  - File: `agentcore-scaffold/config/default.yaml`

- [x] Step 2: Generate ObservabilityEvaluationsStack
  - File: `agentcore-scaffold/stacks/observability_evaluations_stack.py`
  - CWL LogGroup with RuntimeId in name
  - APPLICATION_LOGS delivery pipeline (Source → Destination → Delivery)
  - TRACES delivery pipeline (Source → Destination → Delivery)
  - Evaluation IAM role (logs + bedrock permissions)
  - CfnEvaluator with LLM-as-a-Judge config
  - CfnOnlineEvaluationConfig wired to evaluator + log group
  - 2 CfnOutputs

- [x] Step 3: Generate ObservabilityEvaluationsStack tests
  - File: `agentcore-scaffold/tests/test_observability_evaluations_stack.py`
  - Snapshot test
  - Resource count assertions
  - CfnOutput export assertions

- [x] Step 4: Run tests — verify all tests pass

- [x] Step 5: Generate code summary
  - File: `aidlc-docs/construction/unit-6-observability-evaluations/code/code-summary.md`
