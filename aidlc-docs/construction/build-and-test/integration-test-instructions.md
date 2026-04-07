# Integration Test Instructions — AgentCore Infrastructure Scaffold

## Purpose
Validate cross-stack references resolve correctly and the full CDK app synthesizes with all stacks enabled.

## Test Scenarios

### Scenario 1: Full App Synthesis
Verify all 6 stacks synthesize together with correct dependency ordering.

```bash
cd agentcore-scaffold
source .venv/bin/activate
cdk synth --quiet
```

Expected: All stacks synthesize, `cdk.out/` contains 6 CloudFormation templates.

### Scenario 2: Stack Toggle Isolation
Verify disabling individual stacks doesn't break remaining stacks.

1. Edit `config/default.yaml`, set `stacks.tools.enabled: false`
2. Run `cdk synth --quiet`
3. Verify remaining 5 stacks synthesize
4. Restore `enabled: true`

### Scenario 3: Cross-Stack Export Verification
Verify all `Fn::ImportValue` references have matching `Export` names.

```bash
# List all exports across stacks
cdk synth | grep -A2 "Export"
```

Expected exports chain:
- Foundation → ExecutionRoleArn, ArtifactsBucketArn, ArtifactsBucketName, UserPoolId, etc.
- MemoryGuardrails → MemoryId, GuardrailId, GuardrailVersion
- AgentRuntime → RuntimeArn, RuntimeId
- Gateway → GatewayId, PolicyEngineId
- Tools → BrowserId, BrowserProfileId, CodeInterpreterId
- Observability → EvaluatorId, OnlineEvaluationConfigId

### Scenario 4: Deploy to AWS (Manual)
Full deployment requires AWS credentials and bootstrapped account.

```bash
# Bootstrap (one-time)
cdk bootstrap aws://ACCOUNT_ID/REGION

# Deploy all stacks in dependency order
cdk deploy --all --require-approval never
```

## Post-Deploy Manual Steps
1. Update `stacks.agent_runtime.model_id` in config from `CHANGE_ME` to actual model ID
2. Enable X-Ray Transaction Search: `aws cloudwatch enable-transaction-search`
3. Build and push agent container (triggered automatically by CodeBuild)
