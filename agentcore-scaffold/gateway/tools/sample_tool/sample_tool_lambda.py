"""Sample Lambda tool handler for AgentCore Gateway."""

import json


def handler(event, context):
    """Process a tool invocation from AgentCore Gateway.

    Args:
        event: Gateway tool invocation payload.
        context: Lambda context.

    Returns:
        Tool result as a JSON-serializable dict.
    """
    body = json.loads(event.get("body", "{}")) if isinstance(event.get("body"), str) else event
    input_text = body.get("input", "")

    return {
        "statusCode": 200,
        "body": json.dumps({
            "result": f"Sample tool processed: {input_text}",
        }),
    }
