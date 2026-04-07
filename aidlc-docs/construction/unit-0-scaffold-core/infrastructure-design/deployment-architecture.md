# Deployment Architecture — Unit 0: Scaffold Core

## Overview
Unit 0 has no deployable infrastructure. It produces the project skeleton that subsequent units populate with CDK stacks. This document describes the deployment toolchain and local development setup.

## Development Environment

```
Developer Machine
  |
  +-- uv (Python package manager + virtual env)
  |     +-- .venv/ (isolated Python 3.12 environment)
  |     +-- uv.lock (reproducible dependency resolution)
  |
  +-- AWS CDK CLI (cdk synth, cdk deploy, cdk destroy)
  |     +-- cdk.json (app entry point: app.py)
  |     +-- cdk.out/ (synthesized CloudFormation templates)
  |
  +-- pytest (test runner)
  |     +-- tests/ (snapshot + assertion tests)
  |
  +-- Docker (agent container builds — local testing only)
        +-- agent/Dockerfile (ARM64 target)
```

## CDK App Bootstrap Flow

```
1. User runs: uv sync
   -> Creates .venv, installs all dependencies from uv.lock

2. User runs: cdk synth
   -> Python executes app.py
   -> app.py calls load_config("default")
   -> Config determines which stacks are enabled
   -> Enabled stacks are instantiated with cross-stack wiring
   -> CloudFormation templates written to cdk.out/

3. User runs: cdk deploy --all
   -> CDK respects add_dependency() ordering
   -> Foundation deploys first
   -> Dependent stacks deploy in parallel where possible
   -> Cross-stack values resolved via Fn.import_value
```

## Config Loading Flow

```
load_config(env="default")
  |
  +-- Read config/default.yaml
  +-- If env != "default": read config/{env}.yaml, merge (env overrides default)
  +-- Return merged dict
  
is_stack_enabled(config, "foundation")
  |
  +-- Return config["stacks"]["foundation"]["enabled"]
```

## Stack Naming Convention

All stack names and export names use the project name from config as prefix:

```
config.project.name = "myagent"

Stack names:        myagent-FoundationStack, myagent-AgentRuntimeStack, ...
Export names:       myagent-ExecutionRoleArn, myagent-UserPoolId, ...
Import pattern:     Fn.import_value(f"{project_name}-ExecutionRoleArn")
```

This prevents CloudFormation export name collisions when multiple scaffold instances deploy to the same account/region.

## Local Testing Flow

```
1. pytest tests/
   -> Discovers test_*.py files
   -> Each test instantiates its stack in an isolated CDK App
   -> Template.from_stack() generates CloudFormation JSON
   -> Assertions validate resource counts, properties, exports
   -> Snapshot tests compare against stored JSON

2. Docker build (optional, local agent testing):
   docker build --platform linux/arm64 -t my-agent agent/
   docker run -p 8080:8080 my-agent
   curl -X POST http://localhost:8080/invocations \
     -H "Content-Type: application/json" \
     -d '{"prompt": "Hello!"}'
```
