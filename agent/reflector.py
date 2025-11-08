"""Reflector module for agent self-reflection and learning."""

from typing import Dict, Any, List
import json


class Reflector:
    """Enables agent to reflect on performance and learn from experience."""
    
    REFLECTION_PROMPT = """You are an AI reflector. Analyze the agent's performance on a task.

Original Task: {task}

Plan that was created:
{plan}

Steps executed:
{execution_history}

Final result: {result}

Please reflect on:
1. What went well?
2. What could be improved?
3. What did we learn?
4. How should we approach similar tasks in the future?

Provide your reflection as JSON:
{{
  "went_well": ["point 1", "point 2"],
  "improvements": ["improvement 1", "improvement 2"],
  "learnings": ["learning 1", "learning 2"],
  "future_approach": "description of approach"
}}

Your reflection:"""
    
    def __init__(self, llm_client, long_term_memory=None):
        """
        Initialize reflector.
        
        Args:
            llm_client: LLM client for reflection
            long_term_memory: Optional long-term memory for storing learnings
        """
        self.llm_client = llm_client
        self.long_term_memory = long_term_memory
    
    def reflect(
        self,
        task: str,
        plan: List[Dict[str, Any]],
        execution_history: List[Dict[str, Any]],
        final_result: str
    ) -> Dict[str, Any]:
        """
        Reflect on task execution.
        
        Args:
            task: Original task
            plan: Plan that was created
            execution_history: History of executed steps
            final_result: Final result or outcome
            
        Returns:
            Reflection dictionary
        """
        # Format plan and history for prompt
        plan_str = json.dumps(plan, indent=2)
        history_str = self._format_execution_history(execution_history)
        
        # Create reflection prompt
        prompt = self.REFLECTION_PROMPT.format(
            task=task,
            plan=plan_str,
            execution_history=history_str,
            result=final_result
        )
        
        try:
            # Get reflection from LLM
            response = self.llm_client.generate(
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5
            )
            
            # Parse reflection
            reflection = self._parse_reflection(response)
            
            # Store learnings in long-term memory if available
            if self.long_term_memory and reflection.get('learnings'):
                for learning in reflection['learnings']:
                    self.long_term_memory.add(
                        content=learning,
                        metadata={"task": task, "type": "learning"},
                        memory_type="learning"
                    )
            
            return reflection
            
        except Exception as e:
            return {
                'error': str(e),
                'went_well': [],
                'improvements': [],
                'learnings': [],
                'future_approach': ''
            }
    
    def _format_execution_history(self, history: List[Dict[str, Any]]) -> str:
        """
        Format execution history for readability.
        
        Args:
            history: Execution history
            
        Returns:
            Formatted string
        """
        formatted = []
        
        for i, step_result in enumerate(history, 1):
            step_info = f"Step {i}:"
            
            if step_result.get('success'):
                step_info += " ✓ SUCCESS"
            else:
                step_info += " ✗ FAILED"
            
            step_info += f"\n  Action: {step_result.get('action', 'unknown')}"
            
            if 'tool' in step_result:
                step_info += f"\n  Tool: {step_result['tool']}"
            
            if 'result' in step_result:
                result = step_result['result']
                if len(result) > 200:
                    result = result[:200] + "..."
                step_info += f"\n  Result: {result}"
            
            if 'error' in step_result:
                step_info += f"\n  Error: {step_result['error']}"
            
            formatted.append(step_info)
        
        return "\n\n".join(formatted)
    
    def _parse_reflection(self, response: str) -> Dict[str, Any]:
        """
        Parse reflection from LLM response.
        
        Args:
            response: LLM response
            
        Returns:
            Reflection dictionary
        """
        try:
            # Try to find JSON in response
            start_idx = response.find('{')
            end_idx = response.rfind('}')
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx + 1]
                reflection = json.loads(json_str)
                
                # Validate structure
                required_keys = ['went_well', 'improvements', 'learnings', 'future_approach']
                if all(key in reflection for key in required_keys):
                    return reflection
        
        except json.JSONDecodeError:
            pass
        
        # Fallback: parse as text
        return self._parse_text_reflection(response)
    
    def _parse_text_reflection(self, text: str) -> Dict[str, Any]:
        """
        Parse reflection from text format.
        
        Args:
            text: Reflection text
            
        Returns:
            Reflection dictionary
        """
        reflection = {
            'went_well': [],
            'improvements': [],
            'learnings': [],
            'future_approach': ''
        }
        
        # Simple text parsing
        lines = text.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            line_lower = line.lower()
            
            if 'went well' in line_lower:
                current_section = 'went_well'
            elif 'improvement' in line_lower or 'could be better' in line_lower:
                current_section = 'improvements'
            elif 'learning' in line_lower or 'learned' in line_lower:
                current_section = 'learnings'
            elif 'future' in line_lower or 'approach' in line_lower:
                current_section = 'future_approach'
            elif line and current_section:
                # Add to current section
                if current_section == 'future_approach':
                    reflection[current_section] += line + ' '
                else:
                    # Remove bullet points and add
                    clean_line = line.lstrip('-•* ').strip()
                    if clean_line:
                        reflection[current_section].append(clean_line)
        
        reflection['future_approach'] = reflection['future_approach'].strip()
        
        return reflection
    
    def should_replan(self, execution_history: List[Dict[str, Any]]) -> bool:
        """
        Determine if replanning is needed based on execution history.
        
        Args:
            execution_history: History of executed steps
            
        Returns:
            True if replanning recommended, False otherwise
        """
        # Count failures
        failures = sum(1 for step in execution_history if not step.get('success', True))
        
        # Replan if more than 30% of steps failed
        failure_rate = failures / len(execution_history) if execution_history else 0
        
        return failure_rate > 0.3


if __name__ == "__main__":
    # Test reflector (requires LLM client)
    from llm import LLMClient
    
    client = LLMClient(provider="ollama", model="llama3.2")
    reflector = Reflector(client)
    
    # Mock execution history
    task = "Calculate compound interest on $10000"
    plan = [
        {"step_number": 1, "description": "Use calculator", "tool": "calculator"}
    ]
    history = [
        {
            "success": True,
            "action": "tool",
            "tool": "calculator",
            "result": "Result: 16105.10"
        }
    ]
    result = "Successfully calculated: $16,105.10"
    
    reflection = reflector.reflect(task, plan, history, result)
    
    print("Reflection:")
    print(json.dumps(reflection, indent=2))
