# Coding Conventions

## Python
- Python 3.12, snake_case for files and functions
- Type hints on public functions
- Docstrings on modules, classes, and public functions
- No wildcard imports

## CDK
- L1 constructs (CfnXxx) only — no L2/L3 wrappers
- Stack constructors accept `config: dict` parameter
- Export names: `{project_name}-{ExportName}`
- Import pattern: `Fn.import_value(f"{project_name}-{ExportName}")`
- Removal policies: DESTROY for dev (configurable)

## Testing
- pytest, files named test_{stack_name}.py
- Snapshot tests via Template.from_stack().to_json()
- Mock Code.from_asset and ContainerImage.from_asset
- Fine-grained assertions for resource counts and properties

## Config
- YAML in config/, loaded by config/__init__.py
- Environment overrides merge onto default.yaml
- AgentCore names: hyphens converted to underscores automatically
