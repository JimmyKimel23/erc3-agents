#!/usr/bin/env python3
"""
Test script for plugin system
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from plugins import create_plugin_loader


def test_plugin_discovery():
    """Test plugin discovery"""
    print("=" * 60)
    print("Testing Plugin Discovery")
    print("=" * 60)

    loader = create_plugin_loader()
    plugins = loader.discover_plugins()

    print(f"\nFound {len(plugins)} plugin(s):\n")
    for plugin in plugins:
        print(f"  - {plugin['full_name']}")
        print(f"    Version: {plugin['version']}")
        print(f"    Description: {plugin['description']}")
        print(f"    Tools: {len(plugin['tools'])} tools")
        print(f"    Tools list: {', '.join(plugin['tools'])}")
        print()

    return len(plugins) > 0


def test_plugin_tools():
    """Test loading plugin tools"""
    print("=" * 60)
    print("Testing Plugin Tools Loading")
    print("=" * 60)

    loader = create_plugin_loader()

    # Import finance plugin tools
    try:
        from plugins.knowledge_work_plugins.finance import get_tools, get_tool_names

        tools = get_tools()
        tool_names = get_tool_names()

        print(f"\nFinance plugin tools ({len(tools)}):\n")
        for name in tool_names:
            print(f"  - {name}")

        print("\n✓ Successfully loaded finance plugin tools")
        return True

    except ImportError as e:
        print(f"\n✗ Failed to import finance plugin: {e}")
        return False


def test_plugin_tool_definitions():
    """Test that tool definitions are valid"""
    print("\n" + "=" * 60)
    print("Testing Plugin Tool Definitions")
    print("=" * 60)

    try:
        from plugins.knowledge_work_plugins.finance import get_tools

        tools = get_tools()

        print(f"\nValidating {len(tools)} tool definitions...\n")

        all_valid = True
        for tool in tools:
            # Check required fields
            required_fields = ['name', 'description', 'input_schema']
            missing_fields = [field for field in required_fields if field not in tool]

            if missing_fields:
                print(f"  ✗ {tool.get('name', 'UNKNOWN')}: Missing fields: {missing_fields}")
                all_valid = False
            else:
                # Check input_schema structure
                schema = tool['input_schema']
                if 'type' not in schema or 'properties' not in schema:
                    print(f"  ✗ {tool['name']}: Invalid input_schema")
                    all_valid = False
                else:
                    print(f"  ✓ {tool['name']}: Valid")

        if all_valid:
            print("\n✓ All tool definitions are valid")
        else:
            print("\n✗ Some tool definitions have errors")

        return all_valid

    except Exception as e:
        print(f"\n✗ Failed to validate tools: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_plugin_integration():
    """Test plugin integration with tool list"""
    print("\n" + "=" * 60)
    print("Testing Plugin Integration")
    print("=" * 60)

    try:
        # Simulate what agent.py does
        from plugins.knowledge_work_plugins.finance import get_tools

        base_tools = [
            {"name": "test_tool_1", "description": "Test", "input_schema": {"type": "object", "properties": {}}},
            {"name": "test_tool_2", "description": "Test", "input_schema": {"type": "object", "properties": {}}}
        ]

        plugin_tools = get_tools()
        all_tools = base_tools + plugin_tools

        print(f"\nBase tools: {len(base_tools)}")
        print(f"Plugin tools: {len(plugin_tools)}")
        print(f"Total tools: {len(all_tools)}")

        # Check for name conflicts
        tool_names = [tool['name'] for tool in all_tools]
        duplicates = [name for name in tool_names if tool_names.count(name) > 1]

        if duplicates:
            print(f"\n✗ Found duplicate tool names: {duplicates}")
            return False
        else:
            print("\n✓ No tool name conflicts")
            return True

    except Exception as e:
        print(f"\n✗ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("ERC3 Agent Plugin System Tests")
    print("=" * 60)

    results = []

    # Run tests
    results.append(("Plugin Discovery", test_plugin_discovery()))
    results.append(("Plugin Tools Loading", test_plugin_tools()))
    results.append(("Tool Definitions", test_plugin_tool_definitions()))
    results.append(("Plugin Integration", test_plugin_integration()))

    # Print summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    all_passed = True
    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{status}: {test_name}")
        if not passed:
            all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All tests passed!")
        return 0
    else:
        print("✗ Some tests failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
