"""Basic usage example for the Autonomous Agent Framework."""

from config import get_default_config
from agent import AutonomousAgent


def main():
    """Demonstrate basic agent usage."""
    print("="*80)
    print("Basic Usage Example")
    print("="*80)
    
    # Load configuration
    config = get_default_config()
    config._config['agent']['verbose'] = True
    
    # Create agent
    print("\nInitializing agent...")
    agent = AutonomousAgent(config.to_dict())
    print("Agent ready!\n")
    
    # Example 1: Simple calculation
    print("\n" + "-"*80)
    print("Example 1: Simple Calculation")
    print("-"*80)
    
    result = agent.run("Calculate 15% of 250")
    print(f"\nResult: {result}\n")
    
    # Example 2: Multi-step task
    print("\n" + "-"*80)
    print("Example 2: Multi-step Task")
    print("-"*80)
    
    result = agent.run(
        "Calculate the area of a circle with radius 10, "
        "then calculate what percentage that is of a square with side length 20"
    )
    print(f"\nResult: {result}\n")
    
    # Example 3: Using file operations
    print("\n" + "-"*80)
    print("Example 3: File Operations")
    print("-"*80)
    
    result = agent.run(
        "Create a file called example.txt with the content: "
        "'Hello from the Autonomous Agent Framework!'"
    )
    print(f"\nResult: {result}\n")
    
    # Example 4: Information retrieval (if web search available)
    print("\n" + "-"*80)
    print("Example 4: Web Search (if available)")
    print("-"*80)
    
    try:
        result = agent.run("What is the capital of France and what is it famous for?")
        print(f"\nResult: {result}\n")
    except Exception as e:
        print(f"\nWeb search not available: {e}\n")
    
    print("="*80)
    print("Examples completed!")
    print("="*80)


if __name__ == "__main__":
    main()
