# Infrastructure Design Plan — Unit 1: Foundation

## Context
Unit 1 creates the FoundationStack — base infrastructure shared by all other stacks. Resources: Cognito User Pool + clients, DynamoDB tables (x3), S3 artifacts bucket, Runtime execution IAM role with confused deputy protection. All resource identifiers exported via CfnOutput.

## Plan Steps

- [x] Step 1: Collect answers to infrastructure design questions
- [x] Step 2: Define Cognito User Pool configuration (password policy, clients, auth flows)
- [x] Step 3: Define DynamoDB table schemas (partition/sort keys, GSIs)
- [x] Step 4: Define S3 bucket configuration (encryption, lifecycle)
- [x] Step 5: Define IAM execution role policies (confused deputy, permissions)
- [x] Step 6: Define CfnOutput export naming and cross-stack contract
- [x] Step 7: Generate infrastructure design artifacts
