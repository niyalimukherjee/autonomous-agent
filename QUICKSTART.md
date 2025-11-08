# Quick Start Guide

Get started with the Autonomous Agent Framework in minutes!

## Installation

### 1. Prerequisites

Ensure you have:
- Python 3.9 or higher
- pip package manager

### 2. Clone the Repository

```bash
git clone https://github.com/yourusername/autonomous-agent-framework.git
cd autonomous-agent-framework
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Ollama (Local LLM)

Download and install Ollama from [https://ollama.ai](https://ollama.ai)

```bash
# Pull a model
ollama pull llama3.2

# Verify it's working
ollama list
```

### 5. Configure the Agent

```bash
cp config.example.yaml config.yaml
```

Edit `config.yaml` if needed (defaults work with Ollama).

## Your First Agent

### Option 1: Interactive CLI

```bash
python cli.py
```

Try these commands:
```
> Calculate 15% of 250
> Search for the latest AI news (requires internet)
> Create a file called test.txt with "Hello World"
> help
```

### Option 2: Python Script

Create `my_agent.py`:

```python
from config import load_config
from agent import AutonomousAgent

# Load configuration
config = load_config()

# Create agent
agent = AutonomousAgent(config.to_dict())

# Run a task
result = agent.run("Calculate the area of a circle with radius 10")
print(result)
```

Run it:
```bash
python my_agent.py
```

## Common Tasks

### Simple Calculation

```python
agent.run("Calculate compound interest on $5000 at 4% for 5 years")
```

### Web Search

```python
agent.run("Search for the top 3 programming languages in 2024")
```

### File Operations

```python
agent.run("Create a to-do list file with 5 tasks")
```

### Multi-Step Task

```python
agent.run("""
1. Calculate the area of a square with side 5
2. Calculate the area of a circle with radius 5
3. Determine which is larger and by how much
""")
```

## Creating a Custom Tool

```python
from tools.base import Tool

class GreetingTool(Tool):
    name = "greeting"
    description = "Generate a personalized greeting"
    parameters = {
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "Person's name"}
        },
        "required": ["name"]
    }
    
    def execute(self, name: str, **kwargs) -> str:
        return f"Hello, {name}! Welcome to the Agent Framework!"

# Register and use
from tools import initialize_tools
from config import load_config

config = load_config()
tool_registry = initialize_tools(config.to_dict())
tool_registry.register(GreetingTool())

agent = AutonomousAgent(config.to_dict())
agent.tool_registry = tool_registry

result = agent.run("Greet Alice")
```

## Configuration Options

Key settings in `config.yaml`:

```yaml
llm:
  provider: "ollama"        # or "openai", "lmstudio"
  model: "llama3.2"         # model name
  temperature: 0.7          # creativity (0-1)

agent:
  max_iterations: 15        # max steps per task
  reflection_enabled: true  # learn from experience
  verbose: true             # detailed output

tools:
  enabled:                  # active tools
    - web_search
    - calculator
    - python_executor
    - file_operations
```

## Troubleshooting

### "Connection refused" error

- Ensure Ollama is running: `ollama serve`
- Check the base_url in config.yaml matches Ollama's URL

### "Module not found" error

- Install all dependencies: `pip install -r requirements.txt`
- Ensure you're in the project directory

### Tools not working

- Check `tools.enabled` in config.yaml
- Some tools require additional packages (see requirements.txt)

### Out of memory

- Use a smaller model: `ollama pull llama3.2:1b`
- Reduce `max_iterations` in config.yaml

## Next Steps

- Explore `examples/` directory for more examples
- Read the full README.md for detailed documentation
- Check out CONTRIBUTING.md to contribute
- Join our discussions on GitHub

## Need Help?

- GitHub Issues: Report bugs or request features
- Discussions: Ask questions and share ideas
- Documentation: Full docs in the wiki

Happy building! 🚀
