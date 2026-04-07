# Code Generation Plan — Unit 1: Foundation

## Unit Context
- **Type**: CDK Stack (FoundationStack)
- **Requirements**: FR-02 (Foundation Stack)
- **NFRs**: NFR-01 (Reusability), NFR-03 (CDK Best Practices), NFR-06 (Proven Patterns)
- **Dependencies**: Unit 0 (Scaffold Core) — complete
- **Blocks**: Units 2, 3, 4, 5, 6

## Code Location
- **Stack code**: `agentcore-scaffold/stacks/foundation_stack.py`
- **Tests**: `agentcore-scaffold/tests/test_foundation_stack.py`
- **Documentation**: `aidlc-docs/construction/unit-1-foundation/code/`

## Generation Steps

### Step 1: FoundationStack Implementation
- [x] Create `agentcore-scaffold/stacks/foundation_stack.py`
  - Cognito User Pool (L1: CfnUserPool) with email sign-in, password policy
  - Web App Client (L1: CfnUserPoolClient) — SRP auth
  - M2M Client (L1: CfnUserPoolClient) — client credentials
  - DynamoDB config table (L1: CfnTable) — PK: agent_id
  - DynamoDB metadata table (L1: CfnTable) — PK: agent_id, SK: timestamp
  - DynamoDB usage table (L1: CfnTable) — PK: session_id, SK: timestamp
  - S3 artifacts bucket (L2: s3.Bucket) — versioned, encrypted, auto-delete
  - IAM execution role (L1: CfnRole) — confused deputy, managed policy, 9 inline statements
  - 8 CfnOutput exports

### Step 2: Foundation Stack Tests
- [x] Create `agentcore-scaffold/tests/test_foundation_stack.py`
  - Snapshot test
  - Assert Cognito User Pool exists
  - Assert 3 DynamoDB tables exist
  - Assert S3 bucket exists with versioning
  - Assert IAM role has confused deputy conditions
  - Assert all 8 CfnOutputs present

### Step 3: Code Generation Summary
- [x] Create `aidlc-docs/construction/unit-1-foundation/code/code-summary.md`

## Total: 3 steps, 3 files
