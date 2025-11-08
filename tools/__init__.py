"""Tools module for the autonomous agent framework."""

from tools.base import Tool, ToolRegistry, tool_registry
from tools.calculator import CalculatorTool
from tools.web_search import WebSearchTool
from tools.python_executor import PythonExecutorTool
from tools.file_operations import FileOperationsTool
from tools.wikipedia import WikipediaTool


def initialize_tools(config: dict) -> ToolRegistry:
    """
    Initialize and register tools based on configuration.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        ToolRegistry with initialized tools
    """
    registry = ToolRegistry()
    
    tools_config = config.get('tools', {})
    enabled_tools = tools_config.get('enabled', [])
    
    # Initialize calculator
    if 'calculator' in enabled_tools:
        try:
            registry.register(CalculatorTool())
        except Exception as e:
            print(f"Warning: Could not initialize calculator tool: {e}")
    
    # Initialize web search
    if 'web_search' in enabled_tools:
        try:
            web_config = tools_config.get('web_search', {})
            registry.register(WebSearchTool(
                max_results=web_config.get('max_results', 5),
                timeout=web_config.get('timeout', 30)
            ))
        except Exception as e:
            print(f"Warning: Could not initialize web search tool: {e}")
    
    # Initialize Python executor
    if 'python_executor' in enabled_tools:
        try:
            py_config = tools_config.get('python_executor', {})
            registry.register(PythonExecutorTool(
                timeout=py_config.get('timeout', 30),
                allow_imports=py_config.get('allow_imports'),
                deny_imports=py_config.get('deny_imports'),
                max_output_length=py_config.get('max_output_length', 10000)
            ))
        except Exception as e:
            print(f"Warning: Could not initialize Python executor tool: {e}")
    
    # Initialize file operations
    if 'file_operations' in enabled_tools:
        try:
            file_config = tools_config.get('file_operations', {})
            registry.register(FileOperationsTool(
                workspace_dir=file_config.get('workspace_dir', './workspace'),
                allowed_extensions=file_config.get('allowed_extensions'),
                max_file_size=file_config.get('max_file_size', 10485760)
            ))
        except Exception as e:
            print(f"Warning: Could not initialize file operations tool: {e}")
    
    # Initialize Wikipedia
    if 'wikipedia' in enabled_tools:
        try:
            registry.register(WikipediaTool())
        except Exception as e:
            print(f"Warning: Could not initialize Wikipedia tool: {e}")
    
    return registry


__all__ = [
    'Tool',
    'ToolRegistry',
    'tool_registry',
    'CalculatorTool',
    'WebSearchTool',
    'PythonExecutorTool',
    'FileOperationsTool',
    'WikipediaTool',
    'initialize_tools'
]
