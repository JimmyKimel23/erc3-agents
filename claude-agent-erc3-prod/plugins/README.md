# ERC3 Agent Plugin System

Extensible plugin system for adding custom tools to the ERC3 agent.

## Overview

The plugin system allows you to extend the agent's capabilities by adding new tools without modifying the core agent code. Plugins are automatically discovered and loaded at agent initialization.

## Architecture

```
plugins/
├── __init__.py              # Plugin loader and management
├── knowledge_work_plugins/  # Category: Knowledge work tools
│   ├── finance/            # Finance plugin
│   │   ├── plugin.json     # Plugin manifest
│   │   ├── tools.py        # Tool definitions
│   │   ├── executor.py     # Tool execution logic
│   │   ├── __init__.py     # Plugin module
│   │   └── README.md       # Plugin documentation
│   └── __init__.py
└── README.md               # This file
```

## Plugin Structure

Each plugin consists of:

1. **plugin.json** - Manifest file describing the plugin
2. **tools.py** - Tool definitions (compatible with Anthropic SDK format)
3. **executor.py** - Tool execution logic
4. **__init__.py** - Python module initialization
5. **README.md** - Plugin documentation

### plugin.json Format

```json
{
  "name": "plugin-name",
  "version": "1.0.0",
  "description": "Plugin description",
  "category": "category-name",
  "tools": ["tool1", "tool2"],
  "dependencies": ["required_core_tool1", "required_core_tool2"],
  "metadata": {
    "tags": ["tag1", "tag2"],
    "requires_api_version": "1.0",
    "enabled_by_default": true
  }
}
```

### Tool Definition Format

Tools follow the Anthropic SDK tool format:

```python
PLUGIN_TOOLS = [
    {
        "name": "tool_name",
        "description": "Detailed tool description...",
        "input_schema": {
            "type": "object",
            "properties": {
                "param1": {
                    "type": "string",
                    "description": "Parameter description"
                }
            },
            "required": ["param1"]
        }
    }
]
```

### Executor Implementation

Executors implement tool logic using the base ToolExecutor:

```python
class PluginToolExecutor:
    def __init__(self, base_executor):
        self.base_executor = base_executor

    def execute(self, tool_name: str, tool_input: dict) -> dict:
        # Execute tool logic
        # Can call core tools via self.base_executor.execute()
        return {"result": "..."}
```

## Creating a New Plugin

### 1. Create Plugin Directory

```bash
cd plugins/knowledge_work_plugins  # or create new category
mkdir my_plugin
cd my_plugin
```

### 2. Create plugin.json

```json
{
  "name": "my_plugin",
  "version": "1.0.0",
  "description": "My custom plugin",
  "category": "knowledge_work",
  "tools": ["my_tool"],
  "dependencies": [],
  "metadata": {
    "enabled_by_default": true
  }
}
```

### 3. Create tools.py

```python
MY_TOOLS = [
    {
        "name": "my_tool",
        "description": "My custom tool",
        "input_schema": {
            "type": "object",
            "properties": {
                "input": {"type": "string", "description": "Input"}
            },
            "required": ["input"]
        }
    }
]

def get_tools():
    return MY_TOOLS

def get_tool_names():
    return [tool["name"] for tool in MY_TOOLS]
```

### 4. Create executor.py

```python
class MyPluginExecutor:
    def __init__(self, base_executor):
        self.base_executor = base_executor

    def execute(self, tool_name: str, tool_input: dict) -> dict:
        if tool_name == "my_tool":
            return self._execute_my_tool(tool_input)
        return {"error": f"Tool '{tool_name}' not implemented"}

    def _execute_my_tool(self, tool_input: dict) -> dict:
        # Implement tool logic
        return {"result": "success"}
```

### 5. Create __init__.py

```python
from .tools import get_tools, get_tool_names, MY_TOOLS
from .executor import MyPluginExecutor

__all__ = ['get_tools', 'get_tool_names', 'MY_TOOLS', 'MyPluginExecutor']
```

### 6. Create README.md

Document your plugin's purpose, tools, usage examples, and dependencies.

## Using Core Tools in Plugins

Plugins can call core ERC3 tools through the base executor:

```python
# In your executor
def _execute_my_tool(self, tool_input: dict) -> dict:
    # Call core tool
    employees = self.base_executor.execute("employees_list", {})

    # Parse result
    emp_list = json.loads(employees)

    # Your logic here
    return {"result": len(emp_list.get("employees", []))}
```

## Available Core Tools

Plugins have access to all core ERC3 tools:

- **Identity**: whoami, respond
- **Employees**: employees_list, employees_search, employees_get, employee_update_safe
- **Wiki**: wiki_list, wiki_load, wiki_search, wiki_update, wiki_batch_update
- **Customers**: customers_list, customers_get, customers_search
- **Projects**: projects_list, projects_get, projects_search, projects_status_update, projects_team_update
- **Time**: time_log, time_search, time_update, time_get, time_summary_by_project, time_summary_by_employee
- **Composite**: find_employees_by_skill, find_projects_by_employee, calculate_workloads, etc.

## Testing Plugins

Run the plugin test suite:

```bash
cd claude-agent-erc3-prod
python3 test_plugins.py
```

Tests verify:
- Plugin discovery
- Tool loading
- Tool definition validity
- Integration with core tools

## Plugin Categories

### knowledge_work_plugins

Tools for knowledge work and business operations:
- **finance** - Financial analysis and budget management

### Future Categories

Suggested categories for future plugins:
- **data_analytics** - Data analysis and reporting
- **project_management** - Advanced project management features
- **communication** - Communication and notification tools
- **automation** - Workflow automation tools

## Plugin Lifecycle

1. **Discovery**: Agent scans plugins/ directory at initialization
2. **Loading**: Enabled plugins are imported and tools are registered
3. **Execution**: When LLM calls a plugin tool, executor is lazily initialized
4. **Cleanup**: No explicit cleanup needed (Python garbage collection)

## Best Practices

1. **Single Responsibility**: Each plugin should focus on one domain
2. **Clear Descriptions**: Tool descriptions should be detailed and actionable
3. **Error Handling**: Always return structured error responses
4. **Dependencies**: Document required core tools in plugin.json
5. **Testing**: Test plugins independently before integration
6. **Documentation**: Maintain comprehensive README for each plugin
7. **Versioning**: Use semantic versioning for plugins
8. **Performance**: Cache expensive operations when possible

## Troubleshooting

### Plugin Not Loading

Check:
- Plugin directory follows naming convention (use underscores, not hyphens)
- plugin.json is valid JSON
- All required files exist (__init__.py, tools.py, executor.py)
- enabled_by_default is true in metadata

### Tool Not Found

Check:
- Tool name in tools.py matches name in plugin.json
- Tool definition has all required fields (name, description, input_schema)
- Executor implements handler for the tool

### Import Errors

Check:
- Python module naming (use underscores, not hyphens)
- __init__.py exports correct symbols
- Dependencies are available

## Contributing

To contribute a new plugin:

1. Follow the plugin structure guidelines
2. Test thoroughly with test_plugins.py
3. Document all tools and usage examples
4. Submit with clear description of use cases

## Version

Plugin System: 1.0.0
