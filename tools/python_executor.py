"""Python code executor tool with safety restrictions."""

from typing import Dict, Any, List
from tools.base import Tool
import sys
from io import StringIO
import contextlib


class PythonExecutorTool(Tool):
    """Tool for executing Python code in a restricted environment."""
    
    name = "python_executor"
    description = (
        "Execute Python code safely. Useful for data processing, calculations, "
        "and algorithmic tasks. Code runs in a restricted environment. "
        "Returns the output and any printed results."
    )
    parameters = {
        "type": "object",
        "properties": {
            "code": {
                "type": "string",
                "description": "Python code to execute"
            }
        },
        "required": ["code"]
    }
    
    def __init__(
        self,
        timeout: int = 30,
        allow_imports: List[str] = None,
        deny_imports: List[str] = None,
        max_output_length: int = 10000
    ):
        """
        Initialize Python executor.
        
        Args:
            timeout: Execution timeout in seconds
            allow_imports: List of allowed import modules
            deny_imports: List of denied import modules
            max_output_length: Maximum output length
        """
        self.timeout = timeout
        self.allow_imports = allow_imports or [
            'math', 'datetime', 'json', 're', 'statistics',
            'random', 'collections', 'itertools', 'functools'
        ]
        self.deny_imports = deny_imports or [
            'os', 'sys', 'subprocess', 'eval', 'exec',
            'compile', '__import__', 'open', 'file'
        ]
        self.max_output_length = max_output_length
    
    def execute(self, code: str, **kwargs) -> str:
        """
        Execute Python code safely.
        
        Args:
            code: Python code to execute
            
        Returns:
            Execution output and results
        """
        if not code:
            return "Error: Code cannot be empty"
        
        # Check for dangerous patterns
        if not self._is_safe_code(code):
            return "Error: Code contains restricted operations or imports"
        
        try:
            # Capture stdout
            output_buffer = StringIO()
            
            with contextlib.redirect_stdout(output_buffer):
                # Create restricted namespace
                namespace = self._create_safe_namespace()
                
                # Execute code
                exec(code, namespace)
            
            output = output_buffer.getvalue()
            
            # Truncate if too long
            if len(output) > self.max_output_length:
                output = output[:self.max_output_length] + "\n... (output truncated)"
            
            if not output:
                output = "Code executed successfully (no output)"
            
            return f"Execution Output:\n{output}"
            
        except Exception as e:
            return f"Execution Error: {type(e).__name__}: {str(e)}"
    
    def _is_safe_code(self, code: str) -> bool:
        """
        Check if code is safe to execute.
        
        Args:
            code: Code to check
            
        Returns:
            True if safe, False otherwise
        """
        code_lower = code.lower()
        
        # Check for denied imports
        for denied in self.deny_imports:
            if f"import {denied}" in code_lower or f"from {denied}" in code_lower:
                return False
        
        # Check for dangerous built-ins
        dangerous_builtins = [
            'eval', 'exec', 'compile', '__import__',
            'open', 'input', 'file'
        ]
        
        for builtin in dangerous_builtins:
            if builtin in code_lower:
                return False
        
        return True
    
    def _create_safe_namespace(self) -> Dict[str, Any]:
        """
        Create a safe namespace for code execution.
        
        Returns:
            Safe namespace dictionary
        """
        namespace = {
            '__builtins__': {
                # Safe built-ins
                'abs': abs,
                'all': all,
                'any': any,
                'bool': bool,
                'dict': dict,
                'enumerate': enumerate,
                'filter': filter,
                'float': float,
                'int': int,
                'len': len,
                'list': list,
                'map': map,
                'max': max,
                'min': min,
                'pow': pow,
                'range': range,
                'reversed': reversed,
                'round': round,
                'set': set,
                'sorted': sorted,
                'str': str,
                'sum': sum,
                'tuple': tuple,
                'zip': zip,
                'print': print,
            }
        }
        
        # Add allowed modules
        for module_name in self.allow_imports:
            try:
                namespace[module_name] = __import__(module_name)
            except ImportError:
                pass
        
        return namespace


if __name__ == "__main__":
    # Test the tool
    tool = PythonExecutorTool()
    
    test_code = """
import math

# Calculate factorial
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)

result = factorial(5)
print(f"Factorial of 5 is: {result}")

# Calculate circle area
radius = 10
area = math.pi * radius ** 2
print(f"Area of circle with radius {radius}: {area:.2f}")
"""
    
    result = tool.execute(code=test_code)
    print(result)
