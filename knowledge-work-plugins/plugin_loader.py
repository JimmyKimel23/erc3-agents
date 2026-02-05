"""
Plugin Loader System
Dynamically loads and merges plugin tools into the main agent
"""

import os
import importlib
from typing import List, Dict, Any
from pathlib import Path


class PluginLoader:
    """
    Loads plugins from the knowledge-work-plugins directory
    """

    def __init__(self, base_path: str = None):
        """
        Initialize plugin loader

        Args:
            base_path: Path to plugins directory (defaults to current directory)
        """
        if base_path is None:
            base_path = Path(__file__).parent
        self.base_path = Path(base_path)
        self.loaded_plugins = {}

    def list_available_plugins(self) -> List[str]:
        """
        List all available plugin directories

        Returns:
            List of plugin names
        """
        plugins = []
        if not self.base_path.exists():
            return plugins

        for item in self.base_path.iterdir():
            if item.is_dir() and not item.name.startswith('_'):
                # Check if it has __init__.py or tools.py
                if (item / '__init__.py').exists() or (item / 'tools.py').exists():
                    plugins.append(item.name)

        return sorted(plugins)

    def load_plugin(self, plugin_name: str) -> Dict[str, Any]:
        """
        Load a specific plugin

        Args:
            plugin_name: Name of the plugin directory

        Returns:
            Dictionary with plugin metadata and tools
        """
        if plugin_name in self.loaded_plugins:
            return self.loaded_plugins[plugin_name]

        plugin_path = self.base_path / plugin_name
        if not plugin_path.exists():
            raise ValueError(f"Plugin '{plugin_name}' not found at {plugin_path}")

        # Import the plugin module
        try:
            # Try to import from __init__.py first
            module_name = f"knowledge_work_plugins.{plugin_name}"
            plugin_module = importlib.import_module(module_name)

            # Get tools from the module
            tools = getattr(plugin_module, f"{plugin_name.upper()}_TOOLS", None)
            if tools is None:
                # Try alternate naming
                tools = getattr(plugin_module, "TOOLS", None)

            if tools is None:
                raise ValueError(f"Plugin '{plugin_name}' does not export tools")

            plugin_data = {
                'name': plugin_name,
                'tools': tools,
                'module': plugin_module,
                'path': str(plugin_path)
            }

            self.loaded_plugins[plugin_name] = plugin_data
            return plugin_data

        except ImportError as e:
            raise ImportError(f"Failed to import plugin '{plugin_name}': {e}")

    def load_multiple_plugins(self, plugin_names: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        Load multiple plugins at once

        Args:
            plugin_names: List of plugin names to load

        Returns:
            Dictionary mapping plugin names to their data
        """
        results = {}
        for name in plugin_names:
            try:
                results[name] = self.load_plugin(name)
            except Exception as e:
                print(f"Warning: Failed to load plugin '{name}': {e}")
        return results

    def get_all_tools(self, plugin_names: List[str] = None) -> List[Dict[str, Any]]:
        """
        Get combined list of tools from specified plugins

        Args:
            plugin_names: List of plugin names (loads all if None)

        Returns:
            Combined list of tool definitions
        """
        if plugin_names is None:
            plugin_names = self.list_available_plugins()

        all_tools = []
        for name in plugin_names:
            try:
                plugin_data = self.load_plugin(name)
                tools = plugin_data.get('tools', [])
                all_tools.extend(tools)
            except Exception as e:
                print(f"Warning: Skipping plugin '{name}': {e}")

        return all_tools

    def get_plugin_info(self, plugin_name: str) -> Dict[str, Any]:
        """
        Get information about a plugin

        Args:
            plugin_name: Name of the plugin

        Returns:
            Plugin metadata including tool count
        """
        plugin_data = self.load_plugin(plugin_name)
        tools = plugin_data.get('tools', [])

        return {
            'name': plugin_name,
            'path': plugin_data['path'],
            'tool_count': len(tools),
            'tool_names': [t['name'] for t in tools]
        }


def load_legal_plugins() -> List[Dict[str, Any]]:
    """
    Convenience function to load legal plugins

    Returns:
        List of legal tool definitions
    """
    loader = PluginLoader()
    return loader.get_all_tools(['legal'])


def merge_tools(base_tools: List[Dict[str, Any]],
                plugin_tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Merge plugin tools with base tools, checking for name conflicts

    Args:
        base_tools: Base agent tools
        plugin_tools: Plugin tools to merge

    Returns:
        Combined tool list

    Raises:
        ValueError: If tool name conflicts exist
    """
    base_tool_names = {t['name'] for t in base_tools}
    plugin_tool_names = {t['name'] for t in plugin_tools}

    conflicts = base_tool_names & plugin_tool_names
    if conflicts:
        raise ValueError(f"Tool name conflicts detected: {conflicts}")

    return base_tools + plugin_tools


# Example usage
if __name__ == "__main__":
    loader = PluginLoader()

    print("Available plugins:")
    for plugin in loader.list_available_plugins():
        print(f"  - {plugin}")

    print("\nLoading legal plugin:")
    legal_info = loader.get_plugin_info('legal')
    print(f"  Name: {legal_info['name']}")
    print(f"  Tools: {legal_info['tool_count']}")
    print(f"  Tool names: {', '.join(legal_info['tool_names'][:5])}...")
