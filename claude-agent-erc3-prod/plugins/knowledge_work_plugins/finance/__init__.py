"""
Finance Plugin for ERC3 Agent
Provides financial analysis and budget management tools.
"""

from .tools import get_tools, get_tool_names, FINANCE_TOOLS
from .executor import FinanceToolExecutor

__all__ = ['get_tools', 'get_tool_names', 'FINANCE_TOOLS', 'FinanceToolExecutor']
__version__ = '1.0.0'
