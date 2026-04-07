# Infrastructure Design Plan — Unit 0: Scaffold Core

## Context
Unit 0 is project scaffolding — no CDK stack. It establishes the monorepo structure, configuration system, agent code scaffold, gateway tools template, and AI assistant context files. Infrastructure design for this unit focuses on the toolchain, runtime environment, and configuration schema that all subsequent units depend on.

## Plan Steps

- [x] Step 1: Collect answers to infrastructure design questions
- [x] Step 2: Define project toolchain (Python version, CDK version, dependency management)
- [x] Step 3: Define YAML configuration schema (config/default.yaml structure)
- [x] Step 4: Define agent container base image and OTel instrumentation approach
- [x] Step 5: Define gateway tools Lambda runtime and packaging
- [x] Step 6: Define test infrastructure (pytest config, snapshot strategy)
- [x] Step 7: Generate infrastructure design artifacts
