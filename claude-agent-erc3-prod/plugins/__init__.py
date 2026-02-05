"""
Plugin system for ERC3 Agent
Dynamically loads and manages plugins.
"""

import os
import json
import importlib
from pathlib import Path
from typing import List, Dict, Any, Optional


class PluginLoader:
    """Loads and manages agent plugins."""

    def __init__(self, plugins_dir: Optional[str] = None):
        """
        Initialize plugin loader.

        Args:
            plugins_dir: Path to plugins directory. If None, uses default.
        """
        if plugins_dir is None:
            current_dir = Path(__file__).parent
            self.plugins_dir = current_dir
        else:
            self.plugins_dir = Path(plugins_dir)

        self.loaded_plugins = {}
        self.plugin_tools = []
        self.plugin_executors = {}

    def discover_plugins(self) -> List[Dict[str, Any]]:
        """
        Discover all available plugins.

        Returns:
            List of plugin metadata dictionaries
        """
        plugins = []

        if not self.plugins_dir.exists():
            return plugins

        # Walk through plugin directories
        for category_dir in self.plugins_dir.iterdir():
            if not category_dir.is_dir() or category_dir.name.startswith('_'):
                continue

            for plugin_dir in category_dir.iterdir():
                if not plugin_dir.is_dir() or plugin_dir.name.startswith('_'):
                    continue

                plugin_manifest = plugin_dir / "plugin.json"
                if plugin_manifest.exists():
                    try:
                        with open(plugin_manifest, 'r') as f:
                            manifest = json.load(f)
                            manifest['path'] = str(plugin_dir)
                            manifest['category'] = category_dir.name
                            manifest['full_name'] = f"{category_dir.name}/{plugin_dir.name}"
                            plugins.append(manifest)
                    except Exception as e:
                        print(f"Warning: Failed to load plugin manifest from {plugin_manifest}: {e}")

        return plugins

    def load_plugin(self, plugin_path: str, base_executor=None) -> bool:
        """
        Load a specific plugin.

        Args:
            plugin_path: Path to the plugin directory or full plugin name (e.g., 'knowledge-work-plugins/finance')
            base_executor: Base tool executor for plugin tools that need it

        Returns:
            True if loaded successfully, False otherwise
        """
        try:
            # If plugin_path is a full name like 'knowledge-work-plugins/finance', convert to path
            if '/' in plugin_path:
                parts = plugin_path.split('/')
                plugin_dir = self.plugins_dir / parts[0] / parts[1]
            else:
                plugin_dir = Path(plugin_path)

            if not plugin_dir.exists():
                print(f"Error: Plugin directory not found: {plugin_dir}")
                return False

            # Load plugin manifest
            manifest_path = plugin_dir / "plugin.json"
            if not manifest_path.exists():
                print(f"Error: Plugin manifest not found: {manifest_path}")
                return False

            with open(manifest_path, 'r') as f:
                manifest = json.load(f)

            plugin_name = manifest.get('name')
            full_name = manifest.get('full_name', plugin_name)

            # Import plugin module
            # Convert path to module name: plugins/knowledge-work-plugins/finance -> plugins.knowledge_work_plugins.finance
            relative_path = plugin_dir.relative_to(self.plugins_dir.parent)
            module_name = str(relative_path).replace('/', '.').replace('-', '_')

            plugin_module = importlib.import_module(module_name)

            # Get tools from plugin
            if hasattr(plugin_module, 'get_tools'):
                tools = plugin_module.get_tools()
                self.plugin_tools.extend(tools)
            else:
                print(f"Warning: Plugin {plugin_name} has no get_tools() function")

            # Get executor if available
            if hasattr(plugin_module, 'FinanceToolExecutor'):
                # Create executor instance
                executor_class = getattr(plugin_module, 'FinanceToolExecutor')
                self.plugin_executors[plugin_name] = executor_class(base_executor)
            elif hasattr(plugin_module, 'PluginExecutor'):
                executor_class = getattr(plugin_module, 'PluginExecutor')
                self.plugin_executors[plugin_name] = executor_class(base_executor)

            # Mark as loaded
            self.loaded_plugins[full_name] = {
                'manifest': manifest,
                'module': plugin_module,
                'path': str(plugin_dir)
            }

            print(f"Successfully loaded plugin: {full_name} (version {manifest.get('version', '1.0.0')})")
            return True

        except Exception as e:
            print(f"Error loading plugin from {plugin_path}: {e}")
            import traceback
            traceback.print_exc()
            return False

    def load_all_plugins(self, base_executor=None) -> int:
        """
        Load all discovered plugins.

        Args:
            base_executor: Base tool executor for plugin tools

        Returns:
            Number of successfully loaded plugins
        """
        plugins = self.discover_plugins()
        loaded_count = 0

        for plugin in plugins:
            # Check if enabled by default
            enabled = plugin.get('metadata', {}).get('enabled_by_default', True)
            if enabled:
                if self.load_plugin(plugin['path'], base_executor):
                    loaded_count += 1

        return loaded_count

    def get_plugin_tools(self) -> List[Dict[str, Any]]:
        """
        Get all tools from loaded plugins.

        Returns:
            List of tool definitions
        """
        return self.plugin_tools

    def get_plugin_executor(self, plugin_name: str):
        """
        Get executor for a specific plugin.

        Args:
            plugin_name: Name of the plugin

        Returns:
            Plugin executor instance or None
        """
        return self.plugin_executors.get(plugin_name)

    def execute_plugin_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Execute a plugin tool.

        Args:
            tool_name: Name of the tool to execute
            tool_input: Tool input parameters

        Returns:
            Tool execution result or None if tool not found
        """
        # Find which plugin owns this tool
        for plugin_name, executor in self.plugin_executors.items():
            if hasattr(executor, 'execute'):
                try:
                    result = executor.execute(tool_name, tool_input)
                    if result and 'error' not in result or (result and result.get('error', '').startswith('Finance tool')):
                        # If no error or tool-specific error, this executor handled it
                        if 'error' in result and 'not implemented' in result['error']:
                            continue
                        return result
                except:
                    continue

        return None

    def get_loaded_plugins(self) -> Dict[str, Dict[str, Any]]:
        """
        Get information about all loaded plugins.

        Returns:
            Dictionary of loaded plugins with their metadata
        """
        return self.loaded_plugins

    def is_plugin_tool(self, tool_name: str) -> bool:
        """
        Check if a tool is from a plugin.

        Args:
            tool_name: Name of the tool

        Returns:
            True if tool is from a plugin
        """
        plugin_tool_names = [tool['name'] for tool in self.plugin_tools]
        return tool_name in plugin_tool_names


def create_plugin_loader(plugins_dir: Optional[str] = None) -> PluginLoader:
    """
    Create and return a plugin loader instance.

    Args:
        plugins_dir: Path to plugins directory

    Returns:
        PluginLoader instance
    """
    return PluginLoader(plugins_dir)
