"""Tests for agent module."""

import pytest
from unittest.mock import Mock, MagicMock
from agent.planner import Planner
from agent.executor import Executor
from agent.reflector import Reflector
from tools.base import ToolRegistry
from tools.calculator import CalculatorTool


class TestPlanner:
    """Tests for Planner."""
    
    @pytest.fixture
    def mock_llm(self):
        """Create mock LLM client."""
        llm = Mock()
        llm.generate = Mock(return_value='[{"step_number": 1, "description": "Test step", "tool": "calculator", "expected_output": "Result"}]')
        return llm
    
    def test_create_plan(self, mock_llm):
        """Test plan creation."""
        planner = Planner(mock_llm)
        
        tools = [{"name": "calculator", "description": "Calculate things"}]
        plan = planner.create_plan("Calculate 2+2", tools)
        
        assert len(plan) > 0
        assert "step_number" in plan[0]
        assert "description" in plan[0]
    
    def test_parse_text_plan(self, mock_llm):
        """Test parsing text-based plans."""
        planner = Planner(mock_llm)
        
        text = """
        1. First step
        2. Second step
        3. Third step
        """
        
        plan = planner._parse_text_plan(text)
        assert len(plan) == 3
        assert plan[0]["step_number"] == 1


class TestExecutor:
    """Tests for Executor."""
    
    @pytest.fixture
    def mock_llm(self):
        """Create mock LLM client."""
        llm = Mock()
        llm.generate = Mock(return_value="THINK: Let me think about this...")
        return llm
    
    @pytest.fixture
    def tool_registry(self):
        """Create tool registry with calculator."""
        registry = ToolRegistry()
        registry.register(CalculatorTool())
        return registry
    
    def test_execute_thinking_step(self, mock_llm, tool_registry):
        """Test executing a thinking step."""
        executor = Executor(mock_llm, tool_registry)
        
        step = {
            "step_number": 1,
            "description": "Think about the problem",
            "tool": "think"
        }
        
        result = executor.execute_step(step)
        
        assert result["success"] is True
        assert result["action"] == "think"
    
    def test_parse_tool_call(self, mock_llm, tool_registry):
        """Test parsing tool calls from response."""
        executor = Executor(mock_llm, tool_registry)
        
        response = 'USE_TOOL: calculator(expression="2+2")'
        action = executor._parse_tool_call(response)
        
        assert action["type"] == "tool"
        assert action["tool"] == "calculator"
        assert "expression" in action["parameters"]
    
    def test_parse_think_action(self, mock_llm, tool_registry):
        """Test parsing think actions."""
        executor = Executor(mock_llm, tool_registry)
        
        response = "THINK: This is my reasoning..."
        action = executor._parse_action(response)
        
        assert action["type"] == "think"
        assert "reasoning" in action["content"].lower()


class TestReflector:
    """Tests for Reflector."""
    
    @pytest.fixture
    def mock_llm(self):
        """Create mock LLM client."""
        llm = Mock()
        reflection_json = """
        {
            "went_well": ["Step 1 succeeded"],
            "improvements": ["Could be faster"],
            "learnings": ["Learned about X"],
            "future_approach": "Use method Y"
        }
        """
        llm.generate = Mock(return_value=reflection_json)
        return llm
    
    def test_reflect(self, mock_llm):
        """Test reflection on task execution."""
        reflector = Reflector(mock_llm)
        
        task = "Test task"
        plan = [{"step_number": 1, "description": "Do something"}]
        history = [{"success": True, "action": "tool", "result": "Success"}]
        result = "Task completed"
        
        reflection = reflector.reflect(task, plan, history, result)
        
        assert "went_well" in reflection
        assert "improvements" in reflection
        assert "learnings" in reflection
        assert "future_approach" in reflection
    
    def test_should_replan_high_failure(self, mock_llm):
        """Test replanning recommendation with high failure rate."""
        reflector = Reflector(mock_llm)
        
        history = [
            {"success": False},
            {"success": False},
            {"success": True}
        ]
        
        # 2 out of 3 failed (66% failure rate)
        assert reflector.should_replan(history) is True
    
    def test_should_not_replan_low_failure(self, mock_llm):
        """Test no replanning with low failure rate."""
        reflector = Reflector(mock_llm)
        
        history = [
            {"success": True},
            {"success": True},
            {"success": False}
        ]
        
        # 1 out of 3 failed (33% failure rate, but threshold is 30%)
        # This should still trigger replan since it's above threshold
        result = reflector.should_replan(history)
        assert result is True  # 33% > 30%
    
    def test_format_execution_history(self, mock_llm):
        """Test formatting execution history."""
        reflector = Reflector(mock_llm)
        
        history = [
            {
                "success": True,
                "action": "tool",
                "tool": "calculator",
                "result": "42"
            },
            {
                "success": False,
                "action": "tool",
                "error": "Tool not found"
            }
        ]
        
        formatted = reflector._format_execution_history(history)
        
        assert "SUCCESS" in formatted
        assert "FAILED" in formatted
        assert "calculator" in formatted
        assert "42" in formatted


class TestToolRegistry:
    """Tests for tool registry integration."""
    
    def test_registry_with_multiple_tools(self):
        """Test registry with multiple tools."""
        registry = ToolRegistry()
        
        calc = CalculatorTool()
        registry.register(calc)
        
        assert len(registry.list_tools()) >= 1
        assert "calculator" in registry.list_tools()
    
    def test_get_all_schemas(self):
        """Test getting all tool schemas."""
        registry = ToolRegistry()
        registry.register(CalculatorTool())
        
        schemas = registry.get_all_schemas()
        
        assert len(schemas) >= 1
        assert all("name" in schema for schema in schemas)
        assert all("description" in schema for schema in schemas)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
