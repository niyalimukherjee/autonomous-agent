"""Calculator tool for mathematical operations."""

from typing import Dict, Any
from tools.base import Tool
import re
import math

try:
    import sympy
    SYMPY_AVAILABLE = True
except ImportError:
    SYMPY_AVAILABLE = False


class CalculatorTool(Tool):
    """Tool for performing mathematical calculations."""
    
    name = "calculator"
    description = (
        "Evaluate mathematical expressions and perform calculations. "
        "Supports basic arithmetic, trigonometry, logarithms, and more. "
        "Example: '2 + 2', 'sqrt(16)', 'sin(pi/2)', 'log(100, 10)'"
    )
    parameters = {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "Mathematical expression to evaluate"
            }
        },
        "required": ["expression"]
    }
    
    def __init__(self):
        """Initialize calculator tool."""
        # Safe math functions
        self.safe_functions = {
            'abs': abs,
            'round': round,
            'min': min,
            'max': max,
            'sum': sum,
            'pow': pow,
            # Math module functions
            'sqrt': math.sqrt,
            'sin': math.sin,
            'cos': math.cos,
            'tan': math.tan,
            'asin': math.asin,
            'acos': math.acos,
            'atan': math.atan,
            'log': math.log,
            'log10': math.log10,
            'exp': math.exp,
            'floor': math.floor,
            'ceil': math.ceil,
            'pi': math.pi,
            'e': math.e,
        }
    
    def execute(self, expression: str, **kwargs) -> str:
        """
        Execute mathematical calculation.
        
        Args:
            expression: Mathematical expression to evaluate
            
        Returns:
            Calculation result or error message
        """
        if not expression:
            return "Error: Expression cannot be empty"
        
        try:
            # Try sympy first if available (more powerful)
            if SYMPY_AVAILABLE:
                result = self._evaluate_with_sympy(expression)
            else:
                result = self._evaluate_safe(expression)
            
            return f"Result: {result}"
            
        except Exception as e:
            return f"Error evaluating expression: {str(e)}"
    
    def _evaluate_with_sympy(self, expression: str) -> float:
        """
        Evaluate expression using sympy.
        
        Args:
            expression: Mathematical expression
            
        Returns:
            Evaluation result
        """
        # Replace common patterns
        expression = expression.replace('^', '**')
        
        try:
            result = sympy.sympify(expression)
            # Try to get numerical value
            if result.is_number:
                return float(result.evalf())
            return result
        except Exception:
            # Fallback to safe eval
            return self._evaluate_safe(expression)
    
    def _evaluate_safe(self, expression: str) -> float:
        """
        Safely evaluate expression using restricted eval.
        
        Args:
            expression: Mathematical expression
            
        Returns:
            Evaluation result
        """
        # Replace common patterns
        expression = expression.replace('^', '**')
        
        # Check for dangerous patterns
        dangerous_patterns = [
            '__', 'import', 'exec', 'eval', 'compile', 
            'open', 'file', 'input', 'raw_input'
        ]
        
        for pattern in dangerous_patterns:
            if pattern in expression.lower():
                raise ValueError(f"Forbidden pattern detected: {pattern}")
        
        # Evaluate with restricted namespace
        result = eval(expression, {"__builtins__": {}}, self.safe_functions)
        
        return result


if __name__ == "__main__":
    # Test the tool
    tool = CalculatorTool()
    
    test_expressions = [
        "2 + 2",
        "sqrt(16)",
        "sin(pi/2)",
        "log(100, 10)",
        "pow(2, 10)",
        "(5 + 3) * 2 - 4 / 2"
    ]
    
    for expr in test_expressions:
        result = tool.execute(expression=expr)
        print(f"{expr} = {result}")
