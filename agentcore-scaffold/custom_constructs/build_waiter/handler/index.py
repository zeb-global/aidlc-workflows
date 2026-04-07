"""Lambda custom resource: triggers CodeBuild and waits for completion.

Matches the official AgentCore CloudFormation template pattern.
"""

import boto3
import cfnresponse
import json
import logging
import time

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):
    logger.info("Received event: %s", json.dumps(event))

    try:
        if event["RequestType"] == "Delete":
            cfnresponse.send(event, context, cfnresponse.SUCCESS, {})
            return

        project_name = event["ResourceProperties"]["ProjectName"]
        codebuild = boto3.client("codebuild")

        # Verify project exists
        project_info = codebuild.batch_get_projects(names=[project_name])
        if not project_info["projects"]:
            raise Exception(f"CodeBuild project '{project_name}' not found")

        # Start build
        response = codebuild.start_build(projectName=project_name)
        build_id = response["build"]["id"]
        logger.info("Started build: %s", build_id)

        # Poll for completion
        max_wait = context.get_remaining_time_in_millis() / 1000 - 30
        start_time = time.time()

        while True:
            if time.time() - start_time > max_wait:
                cfnresponse.send(event, context, cfnresponse.FAILED,
                    {"Error": f"Build {build_id} timed out"})
                return

            build_resp = codebuild.batch_get_builds(ids=[build_id])
            status = build_resp["builds"][0]["buildStatus"]

            if status == "SUCCEEDED":
                logger.info("Build %s succeeded", build_id)
                cfnresponse.send(event, context, cfnresponse.SUCCESS,
                    {"BuildId": build_id, "Status": status})
                return

            if status in ("FAILED", "FAULT", "STOPPED", "TIMED_OUT"):
                cfnresponse.send(event, context, cfnresponse.FAILED,
                    {"Error": f"Build {build_id} failed: {status}"})
                return

            logger.info("Build %s status: %s", build_id, status)
            time.sleep(30)

    except Exception as e:
        logger.error("Error: %s", str(e))
        cfnresponse.send(event, context, cfnresponse.FAILED, {"Error": str(e)})
