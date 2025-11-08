#!/usr/bin/env python3
"""Command-line interface for the Autonomous Agent Framework."""

import argparse
import sys
from pathlib import Path

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    COLORS_AVAILABLE = True
except ImportError:
    COLORS_AVAILABLE = False

from config import load_config, get_default_config
from agent import AutonomousAgent


def print_colored(text: str, color: str = None):
    """Print colored text if colorama is available."""
    if COLORS_AVAILABLE and color:
        color_code = getattr(Fore, color.upper(), '')
        print(f"{color_code}{text}{Style.RESET_ALL}")
    else:
        print(text)


def print_banner():
    """Print welcome banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║     Autonomous AI Agent Framework                          ║
║     A self-planning, self-executing agent system          ║
╚═══════════════════════════════════════════════════════════╝
"""
    print_colored(banner, 'cyan')


def interactive_mode(agent: AutonomousAgent):
    """Run agent in interactive mode."""
    print_colored("\nInteractive Mode - Type 'exit' or 'quit' to end", 'yellow')
    print_colored("Type 'help' for available commands\n", 'yellow')
    
    while True:
        try:
            # Get user input
            user_input = input(f"{Fore.GREEN if COLORS_AVAILABLE else ''}You: {Style.RESET_ALL if COLORS_AVAILABLE else ''}").strip()
            
            if not user_input:
                continue
            
            # Check for commands
            if user_input.lower() in ['exit', 'quit', 'q']:
                print_colored("\nGoodbye!", 'cyan')
                break
            
            elif user_input.lower() == 'help':
                print_help()
                continue
            
            elif user_input.lower() == 'reset':
                agent.reset()
                print_colored("Agent memory reset", 'yellow')
                continue
            
            elif user_input.lower() == 'tools':
                print_tools(agent)
                continue
            
            elif user_input.lower().startswith('verbose'):
                parts = user_input.split()
                if len(parts) > 1:
                    agent.verbose = parts[1].lower() in ['on', 'true', '1']
                print_colored(f"Verbose mode: {'ON' if agent.verbose else 'OFF'}", 'yellow')
                continue
            
            # Execute task
            print_colored("\nAgent: ", 'blue')
            result = agent.run(user_input)
            print(result)
            print()
            
        except KeyboardInterrupt:
            print_colored("\n\nInterrupted. Type 'exit' to quit.", 'yellow')
        except Exception as e:
            print_colored(f"\nError: {str(e)}", 'red')


def print_help():
    """Print help information."""
    help_text = """
Available Commands:
  help          - Show this help message
  tools         - List available tools
  reset         - Reset agent memory
  verbose on/off- Toggle verbose mode
  exit/quit/q   - Exit the program

To execute a task, just type your request naturally.

Examples:
  > Search for the latest AI news
  > Calculate the compound interest on $10000 at 5% for 10 years
  > Create a file called notes.txt with my ideas
"""
    print_colored(help_text, 'yellow')


def print_tools(agent: AutonomousAgent):
    """Print available tools."""
    tools = agent.tool_registry.list_tools()
    
    print_colored("\nAvailable Tools:", 'yellow')
    for tool_name in tools:
        tool = agent.tool_registry.get(tool_name)
        print(f"  • {tool.name}: {tool.description}")
    print()


def single_task_mode(agent: AutonomousAgent, task: str):
    """Execute a single task."""
    print_colored(f"\nTask: {task}\n", 'yellow')
    result = agent.run(task)
    print_colored("\nResult:", 'green')
    print(result)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Autonomous AI Agent Framework',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python cli.py
  
  # Single task
  python cli.py --task "Find the weather in Paris"
  
  # With custom config
  python cli.py --config my_config.yaml --task "Calculate 2^10"
  
  # Verbose mode
  python cli.py --task "Research quantum computing" --verbose
"""
    )
    
    parser.add_argument(
        '--config', '-c',
        type=str,
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    
    parser.add_argument(
        '--task', '-t',
        type=str,
        help='Task to execute (single-task mode)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )
    
    parser.add_argument(
        '--no-banner',
        action='store_true',
        help='Suppress banner'
    )
    
    args = parser.parse_args()
    
    # Print banner
    if not args.no_banner:
        print_banner()
    
    # Load configuration
    try:
        if Path(args.config).exists():
            config = load_config(args.config)
            print_colored(f"Loaded configuration from {args.config}", 'green')
        else:
            print_colored(f"Config file not found, using defaults", 'yellow')
            config = get_default_config()
    except Exception as e:
        print_colored(f"Error loading config: {str(e)}", 'red')
        print_colored("Using default configuration", 'yellow')
        config = get_default_config()
    
    # Override verbose setting
    if args.verbose:
        config._config['agent']['verbose'] = True
    
    # Initialize agent
    try:
        print_colored("Initializing agent...", 'cyan')
        agent = AutonomousAgent(config.to_dict())
        print_colored("Agent ready!\n", 'green')
    except Exception as e:
        print_colored(f"Error initializing agent: {str(e)}", 'red')
        sys.exit(1)
    
    # Run in appropriate mode
    try:
        if args.task:
            single_task_mode(agent, args.task)
        else:
            interactive_mode(agent)
    except Exception as e:
        print_colored(f"\nFatal error: {str(e)}", 'red')
        sys.exit(1)


if __name__ == "__main__":
    main()
