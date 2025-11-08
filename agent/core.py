"""Core autonomous agent implementation."""

from typing import Dict, Any, Optional, List
import json
from datetime import datetime

from agent.planner import Planner
from agent.executor import Executor
from agent.reflector import Reflector
from memory.short_term import ShortTermMemory
from memory.long_term import LongTermMemory
from tools import initialize_tools
from llm import create_llm_client


class AutonomousAgent:
    """Main autonomous agent that can plan, execute, and learn."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize autonomous agent.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.agent_config = config.get('agent', {})
        
        # Initialize LLM client
        self.llm_client = create_llm_client(config)
        
        # Initialize tools
        self.tool_registry = initialize_tools(config)
        
        # Initialize memory
        self.short_term_memory = self._init_short_term_memory()
        self.long_term_memory = self._init_long_term_memory()
        
        # Initialize agent components
        self.planner = Planner(self.llm_client)
        self.executor = Executor(self.llm_client, self.tool_registry)
        self.reflector = Reflector(self.llm_client, self.long_term_memory)
        
        # Agent state
        self.max_iterations = self.agent_config.get('max_iterations', 15)
        self.reflection_enabled = self.agent_config.get('reflection_enabled', True)
        self.verbose = self.agent_config.get('verbose', False)
        
        self.current_task = None
        self.current_plan = None
        self.execution_history = []
    
    def _init_short_term_memory(self) -> Optional[ShortTermMemory]:
        """Initialize short-term memory if enabled."""
        memory_config = self.config.get('memory', {}).get('short_term', {})
        
        if memory_config.get('enabled', True):
            return ShortTermMemory(
                max_messages=memory_config.get('max_messages', 20)
            )
        return None
    
    def _init_long_term_memory(self) -> Optional[LongTermMemory]:
        """Initialize long-term memory if enabled."""
        memory_config = self.config.get('memory', {}).get('long_term', {})
        
        if memory_config.get('enabled', True):
            try:
                return LongTermMemory(
                    persist_directory=memory_config.get('path', './data/memory'),
                    collection_name=memory_config.get('collection_name', 'agent_memory'),
                    embedding_model=memory_config.get('embedding_model', 'all-MiniLM-L6-v2'),
                    similarity_threshold=memory_config.get('similarity_threshold', 0.7)
                )
            except Exception as e:
                print(f"Warning: Could not initialize long-term memory: {e}")
                return None
        return None
    
    def run(self, task: str) -> str:
        """
        Run the agent on a task.
        
        Args:
            task: Task description
            
        Returns:
            Final result
        """
        self.current_task = task
        self.execution_history = []
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"STARTING TASK: {task}")
            print(f"{'='*80}\n")
        
        # Add task to short-term memory
        if self.short_term_memory:
            self.short_term_memory.add_message("user", task)
        
        try:
            # Phase 1: Planning
            if self.verbose:
                print("Phase 1: PLANNING")
            
            context = self._get_relevant_context(task)
            self.current_plan = self.planner.create_plan(
                task=task,
                available_tools=self.tool_registry.get_all_schemas(),
                context=context
            )
            
            if self.verbose:
                print(f"Created plan with {len(self.current_plan)} steps:")
                for step in self.current_plan:
                    print(f"  {step['step_number']}. {step['description']} (Tool: {step['tool']})")
                print()
            
            # Phase 2: Execution
            if self.verbose:
                print("Phase 2: EXECUTION")
            
            result = self._execute_plan(self.current_plan)
            
            # Phase 3: Reflection (if enabled)
            if self.reflection_enabled:
                if self.verbose:
                    print("\nPhase 3: REFLECTION")
                
                reflection = self.reflector.reflect(
                    task=task,
                    plan=self.current_plan,
                    execution_history=self.execution_history,
                    final_result=result
                )
                
                if self.verbose:
                    print("Reflection completed:")
                    print(f"  Learnings: {len(reflection.get('learnings', []))}")
            
            # Add result to memory
            if self.short_term_memory:
                self.short_term_memory.add_message("assistant", result)
            
            if self.long_term_memory:
                self.long_term_memory.add(
                    content=f"Task: {task}\nResult: {result}",
                    metadata={"timestamp": datetime.now().isoformat()},
                    memory_type="experience"
                )
            
            if self.verbose:
                print(f"\n{'='*80}")
                print("TASK COMPLETED")
                print(f"{'='*80}\n")
            
            return result
            
        except Exception as e:
            error_msg = f"Error executing task: {str(e)}"
            if self.verbose:
                print(f"\n{'='*80}")
                print(f"ERROR: {error_msg}")
                print(f"{'='*80}\n")
            return error_msg
    
    def _execute_plan(self, plan: List[Dict[str, Any]]) -> str:
        """
        Execute the plan.
        
        Args:
            plan: List of plan steps
            
        Returns:
            Final result
        """
        results = []
        context = ""
        
        for i, step in enumerate(plan):
            if i >= self.max_iterations:
                if self.verbose:
                    print(f"Reached maximum iterations ({self.max_iterations})")
                break
            
            if self.verbose:
                print(f"\nExecuting Step {step['step_number']}: {step['description']}")
            
            # Execute step
            step_result = self.executor.execute_step(step, context)
            self.execution_history.append(step_result)
            
            if step_result.get('success'):
                # Get result content
                if 'result' in step_result:
                    content = step_result['result']
                elif 'content' in step_result:
                    content = step_result['content']
                else:
                    content = "Step completed"
                
                results.append(content)
                context += f"\nStep {step['step_number']} result: {content}"
                
                if self.verbose:
                    display_content = content if len(content) <= 200 else content[:200] + "..."
                    print(f"  ✓ Success: {display_content}")
                
                # Check if this is a final answer
                if step_result.get('action') == 'answer':
                    if self.verbose:
                        print("  Final answer provided")
                    return content
            
            else:
                error = step_result.get('error', 'Unknown error')
                if self.verbose:
                    print(f"  ✗ Failed: {error}")
                
                # Check if we should replan
                if self.reflector.should_replan(self.execution_history):
                    if self.verbose:
                        print("  Replanning due to failures...")
                    
                    remaining_plan = self.planner.replan(
                        original_task=self.current_task,
                        original_plan=self.current_plan,
                        completed_steps=self.execution_history,
                        current_situation=f"Failed at step {step['step_number']}: {error}",
                        available_tools=self.tool_registry.get_all_schemas()
                    )
                    
                    # Execute remaining plan
                    return self._execute_plan(remaining_plan)
        
        # Compile final result
        if results:
            return "\n\n".join(results)
        else:
            return "Task completed but no specific results to report"
    
    def _get_relevant_context(self, task: str) -> str:
        """
        Get relevant context from memory for the task.
        
        Args:
            task: Task description
            
        Returns:
            Relevant context string
        """
        context_parts = []
        
        # Get from short-term memory
        if self.short_term_memory and len(self.short_term_memory) > 0:
            recent_context = self.short_term_memory.get_context_string(last_n=5)
            if recent_context:
                context_parts.append(f"Recent conversation:\n{recent_context}")
        
        # Get from long-term memory
        if self.long_term_memory:
            relevant_memories = self.long_term_memory.search(task, n_results=3)
            if relevant_memories:
                memory_texts = [m['content'] for m in relevant_memories]
                context_parts.append(f"Relevant past experiences:\n" + "\n".join(memory_texts))
        
        return "\n\n".join(context_parts) if context_parts else ""
    
    def chat(self, message: str) -> str:
        """
        Have a conversational interaction.
        
        Args:
            message: User message
            
        Returns:
            Agent response
        """
        # For simple chat, use direct LLM without full agent pipeline
        if self.short_term_memory:
            history = self.short_term_memory.get_conversation_history()
            response = self.llm_client.chat(message, history)
            
            self.short_term_memory.add_message("user", message)
            self.short_term_memory.add_message("assistant", response)
            
            return response
        else:
            return self.llm_client.chat(message)
    
    def reset(self) -> None:
        """Reset agent state."""
        if self.short_term_memory:
            self.short_term_memory.clear()
        
        self.current_task = None
        self.current_plan = None
        self.execution_history = []


if __name__ == "__main__":
    # Test the agent
    from config import get_default_config
    
    config = get_default_config()
    config._config['agent']['verbose'] = True
    
    agent = AutonomousAgent(config.to_dict())
    
    # Run a test task
    result = agent.run("Calculate 15% of 250 and explain the result")
    
    print("\nFinal Result:")
    print(result)
