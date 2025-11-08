"""Advanced agent example demonstrating memory and reflection."""

from config import get_default_config
from agent import AutonomousAgent
import time


def main():
    """Demonstrate advanced agent features."""
    print("="*80)
    print("Advanced Agent Example")
    print("="*80)
    
    # Configure agent with all features enabled
    config = get_default_config()
    config._config['agent']['verbose'] = False  # Less verbose for this example
    config._config['agent']['reflection_enabled'] = True
    config._config['memory']['short_term']['enabled'] = True
    config._config['memory']['long_term']['enabled'] = True
    
    print("\nInitializing agent with memory and reflection...")
    agent = AutonomousAgent(config.to_dict())
    print("Agent ready!\n")
    
    # Example 1: Conversational memory
    print("\n" + "-"*80)
    print("Example 1: Short-term Memory (Conversation)")
    print("-"*80)
    
    print("\nFirst interaction:")
    result1 = agent.chat("My name is Alice and I love programming")
    print(f"Agent: {result1}")
    
    time.sleep(1)
    
    print("\nSecond interaction (should remember name):")
    result2 = agent.chat("What's my name?")
    print(f"Agent: {result2}")
    
    time.sleep(1)
    
    print("\nThird interaction (should remember interest):")
    result3 = agent.chat("What do I love doing?")
    print(f"Agent: {result3}")
    
    # Example 2: Task execution with reflection
    print("\n" + "-"*80)
    print("Example 2: Task Execution with Reflection")
    print("-"*80)
    
    print("\nExecuting task with reflection enabled...")
    agent.verbose = True  # Enable verbose for this task
    
    result = agent.run(
        "Calculate the factorial of 5 and explain what a factorial is"
    )
    
    agent.verbose = False
    print(f"\nTask Result: {result}")
    
    # Example 3: Long-term memory
    print("\n" + "-"*80)
    print("Example 3: Long-term Memory")
    print("-"*80)
    
    if agent.long_term_memory:
        print("\nAdding learnings to long-term memory...")
        
        # Add some learnings
        agent.long_term_memory.add(
            "Python is a high-level programming language",
            metadata={"topic": "programming"},
            memory_type="knowledge"
        )
        
        agent.long_term_memory.add(
            "Machine learning models learn from data patterns",
            metadata={"topic": "AI"},
            memory_type="knowledge"
        )
        
        agent.long_term_memory.add(
            "The user prefers detailed explanations with examples",
            metadata={"type": "preference"},
            memory_type="preference"
        )
        
        print(f"Total memories stored: {len(agent.long_term_memory)}")
        
        # Search memories
        print("\nSearching for 'programming language':")
        results = agent.long_term_memory.search("programming language", n_results=2)
        for result in results:
            print(f"  - {result['content']} (similarity: {result['similarity']:.2f})")
        
        print("\nSearching for 'AI and learning':")
        results = agent.long_term_memory.search("AI and learning", n_results=2)
        for result in results:
            print(f"  - {result['content']} (similarity: {result['similarity']:.2f})")
    
    else:
        print("\nLong-term memory not available")
    
    # Example 4: Complex multi-step task
    print("\n" + "-"*80)
    print("Example 4: Complex Multi-step Task")
    print("-"*80)
    
    print("\nExecuting complex task...")
    agent.verbose = True
    
    result = agent.run("""
    Perform the following analysis:
    1. Calculate 20% of 500
    2. Then add 50 to that result
    3. Finally, calculate what percentage the final result is of 1000
    4. Explain each step clearly
    """)
    
    print(f"\nFinal Result:\n{result}")
    
    # Example 5: Memory persistence
    print("\n" + "-"*80)
    print("Example 5: Memory State")
    print("-"*80)
    
    if agent.short_term_memory:
        print(f"\nShort-term memory: {len(agent.short_term_memory)} messages")
        print("\nRecent conversation:")
        context = agent.short_term_memory.get_context_string(last_n=3)
        print(context)
    
    if agent.long_term_memory:
        print(f"\nLong-term memory: {len(agent.long_term_memory)} memories")
        all_memories = agent.long_term_memory.get_all_memories(limit=10)
        print("\nStored memories:")
        for mem in all_memories[:5]:  # Show first 5
            content = mem['content']
            if len(content) > 80:
                content = content[:80] + "..."
            print(f"  - {content}")
    
    print("\n" + "="*80)
    print("Advanced example completed!")
    print("="*80)
    
    print("\nKey Features Demonstrated:")
    print("✓ Short-term conversational memory")
    print("✓ Long-term semantic memory with vector search")
    print("✓ Task reflection and learning")
    print("✓ Multi-step planning and execution")
    print("✓ Memory persistence across sessions")


if __name__ == "__main__":
    main()
