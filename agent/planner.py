"""Planner module for task planning and decomposition."""

from typing import List, Dict, Any
import json


class Planner:
    """Plans and decomposes tasks into actionable steps."""
    
    PLANNING_PROMPT = """You are an AI planning agent. Your job is to break down complex tasks into clear, actionable steps.

Given a task, create a detailed plan with specific steps. Each step should:
1. Be concrete and actionable
2. Specify which tool to use (if any)
3. Be ordered logically
4. Build upon previous steps

Available tools:
{tools}

Task: {task}

Current context:
{context}

Please provide a plan as a JSON array of steps. Each step should have:
- "step_number": integer
- "description": string describing the step
- "tool": tool name to use (or "think" if just reasoning)
- "expected_output": what this step should produce

Example format:
[
  {{"step_number": 1, "description": "Search for X", "tool": "web_search", "expected_output": "Search results about X"}},
  {{"step_number": 2, "description": "Analyze results", "tool": "think", "expected_output": "Understanding of X"}}
]

Your plan:"""
    
    def __init__(self, llm_client):
        """
        Initialize planner.
        
        Args:
            llm_client: LLM client for generating plans
        """
        self.llm_client = llm_client
    
    def create_plan(
        self,
        task: str,
        available_tools: List[Dict[str, Any]],
        context: str = ""
    ) -> List[Dict[str, Any]]:
        """
        Create a plan for the given task.
        
        Args:
            task: Task description
            available_tools: List of available tool schemas
            context: Additional context
            
        Returns:
            List of plan steps
        """
        # Format tools for prompt
        tools_str = "\n".join([
            f"- {tool['name']}: {tool['description']}"
            for tool in available_tools
        ])
        
        # Create planning prompt
        prompt = self.PLANNING_PROMPT.format(
            tools=tools_str,
            task=task,
            context=context or "No additional context"
        )
        
        try:
            # Get plan from LLM
            response = self.llm_client.generate(
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3  # Lower temperature for more consistent planning
            )
            
            # Extract JSON from response
            plan = self._extract_plan(response)
            
            return plan
            
        except Exception as e:
            # Fallback: create simple single-step plan
            return [{
                "step_number": 1,
                "description": task,
                "tool": "think",
                "expected_output": "Task completion"
            }]
    
    def _extract_plan(self, response: str) -> List[Dict[str, Any]]:
        """
        Extract plan from LLM response.
        
        Args:
            response: LLM response containing plan
            
        Returns:
            List of plan steps
        """
        # Try to find JSON in the response
        try:
            # Look for JSON array
            start_idx = response.find('[')
            end_idx = response.rfind(']')
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx + 1]
                plan = json.loads(json_str)
                
                # Validate plan structure
                if isinstance(plan, list) and all(isinstance(step, dict) for step in plan):
                    return plan
        
        except json.JSONDecodeError:
            pass
        
        # Fallback: try to parse as text
        return self._parse_text_plan(response)
    
    def _parse_text_plan(self, text: str) -> List[Dict[str, Any]]:
        """
        Parse plan from text format.
        
        Args:
            text: Plan in text format
            
        Returns:
            List of plan steps
        """
        lines = text.strip().split('\n')
        plan = []
        step_number = 1
        
        for line in lines:
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                # Remove numbering and bullets
                description = line.lstrip('0123456789.-•) ').strip()
                
                if description:
                    plan.append({
                        "step_number": step_number,
                        "description": description,
                        "tool": "think",
                        "expected_output": "Step completion"
                    })
                    step_number += 1
        
        # If no steps found, create single step
        if not plan:
            plan = [{
                "step_number": 1,
                "description": text[:200],  # Use first 200 chars
                "tool": "think",
                "expected_output": "Task completion"
            }]
        
        return plan
    
    def replan(
        self,
        original_task: str,
        original_plan: List[Dict[str, Any]],
        completed_steps: List[Dict[str, Any]],
        current_situation: str,
        available_tools: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Create a new plan based on current progress.
        
        Args:
            original_task: Original task
            original_plan: Original plan
            completed_steps: Steps completed so far
            current_situation: Description of current situation
            available_tools: Available tools
            
        Returns:
            New plan for remaining work
        """
        context = f"""
Original task: {original_task}

Completed steps:
{json.dumps(completed_steps, indent=2)}

Current situation:
{current_situation}

Please create a new plan for the remaining work.
"""
        
        return self.create_plan(original_task, available_tools, context)


if __name__ == "__main__":
    # Test planner (requires LLM client)
    from llm import LLMClient
    
    client = LLMClient(provider="ollama", model="llama3.2")
    planner = Planner(client)
    
    tools = [
        {"name": "web_search", "description": "Search the web"},
        {"name": "calculator", "description": "Perform calculations"}
    ]
    
    plan = planner.create_plan(
        task="Find the current price of Bitcoin and calculate how much 0.5 BTC is worth in USD",
        available_tools=tools
    )
    
    print("Generated plan:")
    for step in plan:
        print(f"{step['step_number']}. {step['description']} (Tool: {step['tool']})")
