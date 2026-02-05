"""
Example: Integrating Knowledge Work Plugins with Claude Agent

This file demonstrates different approaches to integrating plugins
with the ERC3 Claude agent system.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import using relative path
import importlib.util
plugin_dir = Path(__file__).parent

# Load plugin_loader module
spec = importlib.util.spec_from_file_location("plugin_loader", plugin_dir / "plugin_loader.py")
plugin_loader_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin_loader_module)
PluginLoader = plugin_loader_module.PluginLoader
merge_tools = plugin_loader_module.merge_tools

# Load legal tools module
spec = importlib.util.spec_from_file_location("legal_tools", plugin_dir / "legal" / "tools.py")
legal_tools_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legal_tools_module)
LEGAL_TOOLS = legal_tools_module.LEGAL_TOOLS


# ============================================================
# APPROACH 1: Direct Import
# ============================================================

def example_direct_import():
    """
    Simplest approach: directly import plugin tools
    """
    print("=== Approach 1: Direct Import ===\n")

    # Simulate base agent tools
    BASE_TOOLS = [
        {"name": "whoami", "description": "Get user identity"},
        {"name": "respond", "description": "Submit final response"}
    ]

    # Merge with legal plugins
    ALL_TOOLS = BASE_TOOLS + LEGAL_TOOLS

    print(f"Base tools: {len(BASE_TOOLS)}")
    print(f"Legal tools: {len(LEGAL_TOOLS)}")
    print(f"Total tools: {len(ALL_TOOLS)}")
    print(f"\nLegal tools added:")
    for tool in LEGAL_TOOLS[:5]:
        print(f"  - {tool['name']}: {tool['description'][:60]}...")
    print(f"  ... and {len(LEGAL_TOOLS) - 5} more\n")


# ============================================================
# APPROACH 2: Dynamic Plugin Loading
# ============================================================

def example_dynamic_loading():
    """
    Flexible approach: use PluginLoader for runtime loading
    """
    print("=== Approach 2: Dynamic Plugin Loading ===\n")

    loader = PluginLoader()

    # Discover available plugins
    available = loader.list_available_plugins()
    print(f"Available plugins: {', '.join(available)}")

    # Load specific plugin
    legal_plugin = loader.load_plugin('legal')
    print(f"\nLoaded '{legal_plugin['name']}' plugin:")
    print(f"  Tools: {len(legal_plugin['tools'])}")
    print(f"  Path: {legal_plugin['path']}")

    # Get plugin info
    info = loader.get_plugin_info('legal')
    print(f"\nPlugin details:")
    print(f"  Name: {info['name']}")
    print(f"  Tool count: {info['tool_count']}")
    print(f"  Tools: {', '.join(info['tool_names'][:5])}...\n")


# ============================================================
# APPROACH 3: Configuration-Based Loading
# ============================================================

def example_config_based_loading():
    """
    Production approach: load plugins based on configuration
    """
    print("=== Approach 3: Configuration-Based Loading ===\n")

    # Simulate config from evolution system
    config = {
        "version": 104,
        "enabled_plugins": ["legal"],
        "base_prompt": "You are an AI assistant..."
    }

    # Load plugins based on config
    enabled_plugins = config.get("enabled_plugins", [])
    print(f"Config specifies plugins: {enabled_plugins}")

    if enabled_plugins:
        loader = PluginLoader()
        plugin_tools = loader.get_all_tools(enabled_plugins)
        print(f"Loaded {len(plugin_tools)} tools from {len(enabled_plugins)} plugin(s)")

        # Add to config for later use
        config['plugin_tools'] = plugin_tools
        print(f"Added to config as 'plugin_tools'\n")


# ============================================================
# APPROACH 4: Safe Merging with Conflict Detection
# ============================================================

def example_safe_merging():
    """
    Production-safe: detect tool name conflicts before merging
    """
    print("=== Approach 4: Safe Merging ===\n")

    BASE_TOOLS = [
        {"name": "whoami", "description": "Get user identity"},
        {"name": "respond", "description": "Submit final response"},
        {"name": "employees_list", "description": "List employees"}
    ]

    loader = PluginLoader()
    legal_tools = loader.get_all_tools(['legal'])

    # Try to merge with conflict detection
    try:
        merged = merge_tools(BASE_TOOLS, legal_tools)
        print(f"✓ Successfully merged tools")
        print(f"  Base: {len(BASE_TOOLS)}")
        print(f"  Plugins: {len(legal_tools)}")
        print(f"  Total: {len(merged)}")
        print(f"  No conflicts detected\n")
    except ValueError as e:
        print(f"✗ Merge failed: {e}\n")


# ============================================================
# APPROACH 5: Selective Tool Loading
# ============================================================

def example_selective_loading():
    """
    Advanced: load only specific tools from plugins
    """
    print("=== Approach 5: Selective Tool Loading ===\n")

    loader = PluginLoader()
    legal_plugin = loader.load_plugin('legal')

    # Filter for only contract-related tools
    contract_tools = [
        tool for tool in legal_plugin['tools']
        if 'contract' in tool['name']
    ]

    print(f"All legal tools: {len(legal_plugin['tools'])}")
    print(f"Contract tools only: {len(contract_tools)}")
    print(f"\nContract tools:")
    for tool in contract_tools:
        print(f"  - {tool['name']}")
    print()


# ============================================================
# DEMO: Complete Agent Integration
# ============================================================

def demo_complete_integration():
    """
    Complete example showing full integration flow
    """
    print("=== Complete Agent Integration Demo ===\n")

    # 1. Define base tools
    BASE_TOOLS = [
        {"name": "whoami", "description": "Get user identity"},
        {"name": "respond", "description": "Submit final response"},
        {"name": "employees_list", "description": "List employees"},
        {"name": "projects_search", "description": "Search projects"},
    ]

    # 2. Initialize plugin system
    loader = PluginLoader()
    print(f"Step 1: Initialized plugin loader")

    # 3. Load enabled plugins
    enabled_plugins = ['legal']
    plugin_tools = loader.get_all_tools(enabled_plugins)
    print(f"Step 2: Loaded {len(plugin_tools)} tools from plugins")

    # 4. Merge tools safely
    ALL_TOOLS = merge_tools(BASE_TOOLS, plugin_tools)
    print(f"Step 3: Merged tools (total: {len(ALL_TOOLS)})")

    # 5. Display tool categories
    print(f"\nTool Categories:")
    print(f"  Core tools: {len(BASE_TOOLS)}")
    print(f"  Legal plugins: {len(plugin_tools)}")

    # 6. Show example tools
    print(f"\nExample legal tools available:")
    sample_tools = [
        'contracts_search',
        'compliance_check',
        'nda_check',
        'legal_risk_assess'
    ]
    for name in sample_tools:
        tool = next((t for t in plugin_tools if t['name'] == name), None)
        if tool:
            print(f"  ✓ {name}")

    print(f"\n✓ Agent ready with {len(ALL_TOOLS)} total tools\n")


# ============================================================
# UTILITY: Inspect Plugin Tools
# ============================================================

def inspect_legal_tools():
    """
    Detailed inspection of legal plugin tools
    """
    print("=== Legal Plugin Tools Inspection ===\n")

    # Group by category
    categories = {}
    for tool in LEGAL_TOOLS:
        # Infer category from description or name
        if 'contract' in tool['name']:
            cat = 'Contract Management'
        elif 'compliance' in tool['name']:
            cat = 'Compliance'
        elif 'data' in tool['name']:
            cat = 'Data & Privacy'
        elif 'legal_document' in tool['name'] or 'legal_policy' in tool['name']:
            cat = 'Legal Documents'
        elif 'risk' in tool['name']:
            cat = 'Risk Assessment'
        elif 'nda' in tool['name'] or 'intellectual' in tool['name']:
            cat = 'IP & Confidentiality'
        elif 'employment' in tool['name']:
            cat = 'Employment Law'
        elif 'regulatory' in tool['name']:
            cat = 'Regulatory'
        else:
            cat = 'Other'

        if cat not in categories:
            categories[cat] = []
        categories[cat].append(tool)

    # Display by category
    for cat, tools in sorted(categories.items()):
        print(f"\n{cat} ({len(tools)} tools):")
        for tool in tools:
            print(f"  - {tool['name']}")
            # Show required parameters
            schema = tool['input_schema']
            required = schema.get('required', [])
            if required:
                print(f"    Required: {', '.join(required)}")

    print(f"\nTotal: {len(LEGAL_TOOLS)} legal tools\n")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    print("Knowledge Work Plugins - Integration Examples")
    print("=" * 60)
    print()

    # Run all examples
    example_direct_import()
    example_dynamic_loading()
    example_config_based_loading()
    example_safe_merging()
    example_selective_loading()
    demo_complete_integration()
    inspect_legal_tools()

    print("=" * 60)
    print("All examples completed successfully!")
