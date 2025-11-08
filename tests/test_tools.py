"""Tests for tools module."""

import pytest
from tools.calculator import CalculatorTool
from tools.python_executor import PythonExecutorTool
from tools.file_operations import FileOperationsTool
from tools.base import ToolRegistry


class TestCalculatorTool:
    """Tests for calculator tool."""
    
    def test_basic_arithmetic(self):
        """Test basic arithmetic operations."""
        tool = CalculatorTool()
        
        result = tool.execute(expression="2 + 2")
        assert "4" in result
        
        result = tool.execute(expression="10 - 3")
        assert "7" in result
        
        result = tool.execute(expression="5 * 6")
        assert "30" in result
        
        result = tool.execute(expression="15 / 3")
        assert "5" in result
    
    def test_complex_expressions(self):
        """Test complex mathematical expressions."""
        tool = CalculatorTool()
        
        result = tool.execute(expression="(5 + 3) * 2")
        assert "16" in result
        
        result = tool.execute(expression="sqrt(16)")
        assert "4" in result
    
    def test_invalid_expression(self):
        """Test handling of invalid expressions."""
        tool = CalculatorTool()
        
        result = tool.execute(expression="invalid")
        assert "Error" in result


class TestPythonExecutorTool:
    """Tests for Python executor tool."""
    
    def test_simple_execution(self):
        """Test simple code execution."""
        tool = PythonExecutorTool()
        
        code = "print('Hello, World!')"
        result = tool.execute(code=code)
        
        assert "Hello, World!" in result
        assert "Error" not in result
    
    def test_calculations(self):
        """Test code with calculations."""
        tool = PythonExecutorTool()
        
        code = """
result = 5 * 10
print(f"Result: {result}")
"""
        result = tool.execute(code=code)
        
        assert "50" in result
    
    def test_denied_imports(self):
        """Test that denied imports are blocked."""
        tool = PythonExecutorTool()
        
        code = "import os"
        result = tool.execute(code=code)
        
        assert "Error" in result or "restricted" in result.lower()
    
    def test_allowed_imports(self):
        """Test that allowed imports work."""
        tool = PythonExecutorTool()
        
        code = """
import math
print(math.pi)
"""
        result = tool.execute(code=code)
        
        assert "3.14" in result


class TestFileOperationsTool:
    """Tests for file operations tool."""
    
    @pytest.fixture
    def tool(self, tmp_path):
        """Create file operations tool with temp directory."""
        return FileOperationsTool(workspace_dir=str(tmp_path))
    
    def test_write_and_read(self, tool):
        """Test writing and reading files."""
        # Write file
        result = tool.execute(
            operation="write",
            path="test.txt",
            content="Test content"
        )
        assert "Success" in result
        
        # Read file
        result = tool.execute(operation="read", path="test.txt")
        assert "Test content" in result
    
    def test_list_directory(self, tool):
        """Test listing directory contents."""
        # Create some files
        tool.execute(operation="write", path="file1.txt", content="Content 1")
        tool.execute(operation="write", path="file2.txt", content="Content 2")
        
        # List directory
        result = tool.execute(operation="list", path=".")
        assert "file1.txt" in result
        assert "file2.txt" in result
    
    def test_append_file(self, tool):
        """Test appending to files."""
        # Write initial content
        tool.execute(operation="write", path="test.txt", content="Line 1\n")
        
        # Append content
        tool.execute(operation="append", path="test.txt", content="Line 2\n")
        
        # Read file
        result = tool.execute(operation="read", path="test.txt")
        assert "Line 1" in result
        assert "Line 2" in result
    
    def test_invalid_extension(self, tool):
        """Test that invalid extensions are rejected."""
        result = tool.execute(
            operation="write",
            path="test.exe",
            content="Content"
        )
        assert "Error" in result or "not allowed" in result.lower()


class TestToolRegistry:
    """Tests for tool registry."""
    
    def test_register_and_get(self):
        """Test registering and retrieving tools."""
        registry = ToolRegistry()
        tool = CalculatorTool()
        
        registry.register(tool)
        retrieved = registry.get("calculator")
        
        assert retrieved is not None
        assert retrieved.name == "calculator"
    
    def test_list_tools(self):
        """Test listing registered tools."""
        registry = ToolRegistry()
        registry.register(CalculatorTool())
        registry.register(PythonExecutorTool())
        
        tools = registry.list_tools()
        assert "calculator" in tools
        assert "python_executor" in tools
    
    def test_execute_tool(self):
        """Test executing tools through registry."""
        registry = ToolRegistry()
        registry.register(CalculatorTool())
        
        result = registry.execute("calculator", expression="2 + 2")
        assert "4" in result
    
    def test_unregister(self):
        """Test unregistering tools."""
        registry = ToolRegistry()
        registry.register(CalculatorTool())
        
        registry.unregister("calculator")
        assert "calculator" not in registry.list_tools()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
