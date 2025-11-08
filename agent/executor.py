"""Executor module for executing actions and using tools."""

from typing import Dict, Any, List, Optional
import json
import re


class Executor:
    """Executes planned actions and manages tool usage."""
    
    ACTION_PROMPT = """You are an AI action executor. Execute the current step of the plan.

Current step: {step}

Available tools:
{tools}

Context from previous steps:
{context}

To execute this step, you can either:
1. Use a tool by responding with: USE_TOOL: tool_name(param1="value1", param2="value2")
2. Think through the step by responding with: THINK: your reasoning
3. Provide a final answer by responding with: ANSWER: your answer

Your response:"""
    
    TOOL_PARSING_PROMPT = """Extract the tool call from this response:

Response: {response}

If there's a tool call, provide it in JSON format:
{{"tool": "tool_name", "parameters": {{"param1": "value1"}}}}

If no tool call, respond with:
{{"action": "think", "content": "reasoning content"}}

Your extraction:"""
    
    def __init__(self, llm_client, tool_registry):
        """
        Initialize executor.
        
        Args:
            llm_client: LLM client for decision making
            tool_registry: Registry of available tools
        """
        self.llm_client = llm_client
        self.tool_registry = tool_registry
    
    def execute_step(
        self,
        step: Dict[str, Any],
        context: str = "",
        max_retries: int = 2
    ) -> Dict[str, Any]:
        """
        Execute a single plan step.
        
        Args:
            step: Step dictionary with description and tool
            context: Context from previous steps
            max_retries: Maximum number of retry attempts
            
        Returns:
            Execution result dictionary
        """
        step_description = step.get('description', '')
        suggested_tool = step.get('tool', '')
        
        # If tool is "think", just use LLM reasoning
        if suggested_tool == "think":
            return self._execute_thinking(step_description, context)
        
        # Otherwise, try to execute with a tool
        for attempt in range(max_retries + 1):
            try:
                result = self._execute_with_tool(step_description, suggested_tool, context)
                
                if result['success']:
                    return result
                
                # If failed and not last attempt, try again
                if attempt < max_retries:
                    context += f"\nPrevious attempt failed: {result.get('error', 'Unknown error')}"
                
            except Exception as e:
                if attempt == max_retries:
                    return {
                        'success': False,
                        'error': str(e),
                        'step': step_description
                    }
        
        return {
            'success': False,
            'error': 'Max retries exceeded',
            'step': step_description
        }
    
    def _execute_thinking(self, step: str, context: str) -> Dict[str, Any]:
        """
        Execute a thinking step (no tool).
        
        Args:
            step: Step description
            context: Context
            
        Returns:
            Result dictionary
        """
        prompt = f"""Think through this step:

Step: {step}

Context: {context or 'No previous context'}

Provide your reasoning and conclusions:"""
        
        try:
            response = self.llm_client.generate(
                messages=[{"role": "user", "content": prompt}]
            )
            
            return {
                'success': True,
                'action': 'think',
                'content': response,
                'step': step
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'step': step
            }
    
    def _execute_with_tool(
        self,
        step: str,
        suggested_tool: str,
        context: str
    ) -> Dict[str, Any]:
        """
        Execute step using a tool.
        
        Args:
            step: Step description
            suggested_tool: Suggested tool name
            context: Context
            
        Returns:
            Result dictionary
        """
        # Get available tools
        tools_schemas = self.tool_registry.get_all_schemas()
        tools_str = "\n".join([
            f"- {tool['name']}: {tool['description']}"
            for tool in tools_schemas
        ])
        
        # Generate action plan
        prompt = self.ACTION_PROMPT.format(
            step=step,
            tools=tools_str,
            context=context or "No previous context"
        )
        
        response = self.llm_client.generate(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
        # Parse the response
        action = self._parse_action(response)
        
        if action['type'] == 'tool':
            # Execute tool
            tool_name = action['tool']
            parameters = action['parameters']
            
            try:
                tool_result = self.tool_registry.execute(tool_name, **parameters)
                
                return {
                    'success': True,
                    'action': 'tool',
                    'tool': tool_name,
                    'parameters': parameters,
                    'result': tool_result,
                    'step': step
                }
                
            except Exception as e:
                return {
                    'success': False,
                    'error': f"Tool execution failed: {str(e)}",
                    'tool': tool_name,
                    'step': step
                }
        
        elif action['type'] == 'think':
            return {
                'success': True,
                'action': 'think',
                'content': action['content'],
                'step': step
            }
        
        else:  # answer
            return {
                'success': True,
                'action': 'answer',
                'content': action['content'],
                'step': step
            }
    
    def _parse_action(self, response: str) -> Dict[str, Any]:
        """
        Parse action from LLM response.
        
        Args:
            response: LLM response
            
        Returns:
            Parsed action dictionary
        """
        response_upper = response.upper()
        
        # Check for USE_TOOL
        if 'USE_TOOL:' in response_upper:
            return self._parse_tool_call(response)
        
        # Check for THINK
        elif 'THINK:' in response_upper:
            content = re.split(r'THINK:', response, flags=re.IGNORECASE)[1].strip()
            return {'type': 'think', 'content': content}
        
        # Check for ANSWER
        elif 'ANSWER:' in response_upper:
            content = re.split(r'ANSWER:', response, flags=re.IGNORECASE)[1].strip()
            return {'type': 'answer', 'content': content}
        
        # Default: treat as thinking
        return {'type': 'think', 'content': response}
    
    def _parse_tool_call(self, response: str) -> Dict[str, Any]:
        """
        Parse tool call from response.
        
        Args:
            response: Response containing tool call
            
        Returns:
            Tool action dictionary
        """
        # Extract tool call
        match = re.search(r'USE_TOOL:\s*(\w+)\((.*?)\)', response, re.IGNORECASE | re.DOTALL)
        
        if match:
            tool_name = match.group(1)
            params_str = match.group(2)
            
            # Parse parameters
            parameters = {}
            if params_str.strip():
                # Simple parameter parsing
                param_matches = re.findall(r'(\w+)\s*=\s*["\']([^"\']*)["\']', params_str)
                for param_name, param_value in param_matches:
                    parameters[param_name] = param_value
            
            return {
                'type': 'tool',
                'tool': tool_name,
                'parameters': parameters
            }
        
        # Fallback: treat as thinking
        return {'type': 'think', 'content': response}


if __name__ == "__main__":
    # Test executor (requires LLM client and tools)
    from llm import LLMClient
    from tools import initialize_tools, ToolRegistry
    from config import get_default_config
    
    config = get_default_config()
    client = LLMClient(provider="ollama", model="llama3.2")
    tools = initialize_tools(config.to_dict())
    
    executor = Executor(client, tools)
    
    # Test execution
    step = {
        "step_number": 1,
        "description": "Calculate 25 * 4",
        "tool": "calculator"
    }
    
    result = executor.execute_step(step)
    print("Execution result:")
    print(json.dumps(result, indent=2))
