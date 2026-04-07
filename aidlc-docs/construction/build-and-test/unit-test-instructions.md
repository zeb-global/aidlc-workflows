# Unit Test Execution — AgentCore Infrastructure Scaffold

## Run All Unit Tests
```bash
cd agentcore-scaffold
source .venv/bin/activate
python -m pytest -q --tb=short
```

## Expected Results
- 56 tests pass, 0 failures
- Test breakdown by stack:
  - `test_config.py` — Configuration loader tests
  - `test_foundation_stack.py` — Foundation resources + exports
  - `test_memory_guardrails_stack.py` — Memory + Guardrail resources
  - `test_agent_runtime_stack.py` — ECR, CodeBuild, Runtime, Endpoint
  - `test_gateway_policy_identity_stack.py` — Gateway, Policy, Identity resources
  - `test_tools_stack.py` — Browser, BrowserProfile, CodeInterpreter
  - `test_observability_evaluations_stack.py` — Log delivery, Evaluator, OnlineEvalConfig

## Run Individual Test Files
```bash
python -m pytest tests/test_foundation_stack.py -q
python -m pytest tests/test_tools_stack.py -q
python -m pytest tests/test_observability_evaluations_stack.py -q
```

## Run Specific Tests by Name
```bash
python -m pytest -k "test_snapshot" -q
python -m pytest -k "test_cfn_outputs" -q
```

## Test Patterns Used
- Snapshot tests: verify `template.to_json()` is not None
- Resource count assertions: `template.resource_count_is(type, count)`
- Export assertions: verify CfnOutput export names present
- All tests use CDK `Template.from_stack()` — no AWS credentials needed
