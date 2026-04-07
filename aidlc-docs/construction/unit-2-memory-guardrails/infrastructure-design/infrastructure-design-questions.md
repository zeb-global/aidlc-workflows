# Infrastructure Design Questions — Unit 2: Memory & Guardrails

## Question 1
Should the Memory execution IAM role use the BedrockAgentCoreFullAccess managed policy or a minimal custom policy?

A) BedrockAgentCoreFullAccess managed policy (consistent with Foundation execution role, simpler)
B) Minimal custom inline policy scoped to bedrock-agentcore:Memory* actions only (tighter, more maintenance)
C) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 2
Should the Guardrail include a blocked messaging response or use the default?

A) Use default Bedrock messaging ("Sorry, the model cannot answer this question")
B) Custom blocked message from config
C) Other (please describe after [Answer]: tag below)

[Answer]: A
