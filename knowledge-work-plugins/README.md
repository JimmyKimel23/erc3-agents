# Knowledge Work Plugins

Modular plugin system for extending Claude agent capabilities with domain-specific tools.

## Overview

The Knowledge Work Plugins system provides a modular architecture for adding specialized tool sets to the Claude agent. Each plugin is a self-contained module that can be loaded independently or combined with other plugins.

## Architecture

```
knowledge-work-plugins/
├── __init__.py           # Package initialization
├── plugin_loader.py      # Plugin loading and management system
├── README.md            # This file
├── legal/               # Legal & compliance plugin
│   ├── __init__.py
│   ├── tools.py         # Tool definitions
│   └── README.md        # Plugin documentation
└── [future plugins]/    # Additional domain plugins
```

## Available Plugins

### 1. Legal Plugin
Provides 17 tools for legal and compliance management:
- Contract management (search, tracking, expiration alerts)
- Compliance monitoring (GDPR, ISO, safety regulations)
- Data retention and privacy (GDPR compliance)
- Legal document search and retrieval
- Risk assessment for business decisions
- IP and confidentiality management
- Employment law compliance
- Regulatory update tracking

See [legal/README.md](legal/README.md) for detailed documentation.

## Usage

### Quick Start

```python
from knowledge_work_plugins.plugin_loader import PluginLoader, merge_tools
from knowledge_work_plugins.legal import LEGAL_TOOLS

# Load legal plugins
loader = PluginLoader()
legal_tools = loader.get_all_tools(['legal'])

# Merge with existing agent tools
ALL_TOOLS = BASE_TOOLS + legal_tools
```

### Using the Plugin Loader

```python
# Initialize loader
loader = PluginLoader()

# List available plugins
plugins = loader.list_available_plugins()
# Output: ['legal']

# Load specific plugin
legal_plugin = loader.load_plugin('legal')
print(f"Loaded {len(legal_plugin['tools'])} tools")

# Get plugin information
info = loader.get_plugin_info('legal')
print(f"Plugin: {info['name']}")
print(f"Tools: {info['tool_count']}")
print(f"Tool names: {info['tool_names']}")

# Load multiple plugins at once
plugins = loader.load_multiple_plugins(['legal', 'finance'])

# Get all tools from all plugins
all_tools = loader.get_all_tools()
```

### Safe Tool Merging

```python
from knowledge_work_plugins.plugin_loader import merge_tools

# Check for name conflicts before merging
try:
    merged_tools = merge_tools(BASE_TOOLS, plugin_tools)
except ValueError as e:
    print(f"Tool conflict detected: {e}")
```

## Integration with Claude Agent

### Option 1: Direct Import

```python
# In agent.py
from knowledge_work_plugins.legal import LEGAL_TOOLS

TOOLS = [
    # ... existing base tools ...
] + LEGAL_TOOLS
```

### Option 2: Dynamic Loading

```python
# In agent.py
from knowledge_work_plugins.plugin_loader import PluginLoader

def load_agent_tools(base_tools, enabled_plugins=None):
    """Load base tools and plugins"""
    if enabled_plugins is None:
        enabled_plugins = ['legal']  # Default plugins

    loader = PluginLoader()
    plugin_tools = loader.get_all_tools(enabled_plugins)

    return base_tools + plugin_tools

# Usage
TOOLS = load_agent_tools(BASE_TOOLS, ['legal'])
```

### Option 3: Configuration-Based Loading

```python
# In evolution/vXXX/config.json
{
  "version": 104,
  "enabled_plugins": ["legal"],
  ...
}

# In agent.py
def load_evolution_config_with_plugins(base_dir: str = "evolution"):
    config, version = load_evolution_config(base_dir)

    # Load enabled plugins
    enabled_plugins = config.get("enabled_plugins", [])
    if enabled_plugins:
        loader = PluginLoader()
        plugin_tools = loader.get_all_tools(enabled_plugins)
        config['plugin_tools'] = plugin_tools

    return config, version
```

## Creating New Plugins

### Plugin Structure

```
knowledge-work-plugins/
└── your-plugin/
    ├── __init__.py       # Must export TOOLS
    ├── tools.py          # Tool definitions
    ├── README.md         # Documentation
    └── [handlers.py]     # Optional: tool execution logic
```

### Minimal Plugin Example

```python
# your-plugin/__init__.py
from .tools import YOUR_PLUGIN_TOOLS

__all__ = ['YOUR_PLUGIN_TOOLS']

# your-plugin/tools.py
YOUR_PLUGIN_TOOLS = [
    {
        "name": "your_tool",
        "description": "Tool description",
        "input_schema": {
            "type": "object",
            "properties": {
                "param": {"type": "string"}
            },
            "required": ["param"]
        }
    }
]
```

### Tool Definition Format

Each tool must follow the Anthropic tool schema:

```python
{
    "name": "tool_name",           # Unique identifier
    "description": "...",          # Clear description of functionality
    "input_schema": {              # JSON Schema for parameters
        "type": "object",
        "properties": {
            "param_name": {
                "type": "string|integer|boolean|array",
                "description": "Parameter description",
                "enum": [...],      # Optional: allowed values
                "default": value    # Optional: default value
            }
        },
        "required": ["param1"]      # Required parameters
    }
}
```

## Plugin Guidelines

### Design Principles

1. **Single Responsibility**: Each plugin focuses on one domain (legal, finance, HR, etc.)
2. **Self-Contained**: Plugins should not depend on other plugins
3. **Consistent Naming**: Use clear, descriptive tool names with domain prefix
4. **Standard Schemas**: Follow consistent parameter patterns (offset, limit, etc.)
5. **Documentation**: Include comprehensive README with examples

### Tool Design Best Practices

1. **Pagination**: Use `offset` and `limit` parameters for list operations
2. **Filtering**: Provide multiple filter options (date ranges, status, type)
3. **Enums**: Use enums for fixed value sets to prevent errors
4. **Default Values**: Provide sensible defaults for optional parameters
5. **Clear Descriptions**: Write descriptions that help the LLM understand when to use the tool

### Security Considerations

1. **Permission Checks**: Document required permissions for each tool
2. **Data Sensitivity**: Mark tools that access sensitive data
3. **Audit Logging**: Recommend logging for compliance-sensitive operations
4. **Error Handling**: Return clear error messages without exposing internals

## Testing Plugins

```python
# Test plugin loading
loader = PluginLoader()

# Verify plugin structure
try:
    plugin = loader.load_plugin('legal')
    assert 'tools' in plugin
    assert len(plugin['tools']) > 0
    print(f"✓ Plugin 'legal' loaded successfully")
except Exception as e:
    print(f"✗ Plugin loading failed: {e}")

# Verify tool schemas
for tool in plugin['tools']:
    assert 'name' in tool
    assert 'description' in tool
    assert 'input_schema' in tool
    print(f"✓ Tool '{tool['name']}' is valid")
```

## Roadmap

### Planned Plugins

- **Finance**: Accounting, budgeting, financial reporting
- **HR**: Recruitment, performance reviews, training management
- **Sales**: CRM integration, pipeline management, forecasting
- **IT**: Infrastructure monitoring, incident management, asset tracking
- **Quality**: QA processes, testing, defect tracking
- **Supply Chain**: Inventory, procurement, logistics

### Future Enhancements

- Plugin versioning system
- Plugin dependency management
- Hot-reloading of plugins during runtime
- Plugin marketplace/registry
- Automated plugin testing framework
- Plugin performance monitoring

## Contributing

To add a new plugin:

1. Create plugin directory under `knowledge-work-plugins/`
2. Implement tool definitions in `tools.py`
3. Create `__init__.py` that exports tools
4. Write comprehensive `README.md`
5. Test with `plugin_loader.py`
6. Submit for review

## Support

For questions or issues:
- Check plugin-specific README files
- Review example integrations
- Consult Claude Code documentation

## License

Same as parent project (ERC3 Agents).
