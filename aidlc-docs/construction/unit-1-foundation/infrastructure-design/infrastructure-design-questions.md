# Infrastructure Design Questions — Unit 1: Foundation

Most Foundation decisions are already locked in from requirements and application design. These questions cover the remaining specifics.

## Question 1
What partition key scheme should the DynamoDB tables use?

A) Simple string keys — config: `agent_id`, metadata: `agent_id`, usage: `session_id`
B) Composite keys — config: `PK=agent_id`, metadata: `PK=agent_id / SK=timestamp`, usage: `PK=session_id / SK=timestamp`
C) Single-table design — one table with PK/SK for all entity types
D) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 2
Should the Cognito User Pool use email or username as the primary sign-in attribute?

A) Email only (most common for web apps)
B) Username only (more flexible)
C) Both email and username
D) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 3
What IAM policy approach should the Runtime execution role use?

A) AWS managed policy `BedrockAgentCoreFullAccess` + scoped inline policies (matches official templates)
B) Fully custom inline policies only (tighter control, more maintenance)
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 4
Should the S3 artifacts bucket enable versioning?

A) Yes — enables rollback of agent artifacts
B) No — simpler, lower cost for a dev scaffold
C) Other (please describe after [Answer]: tag below)

[Answer]: A
