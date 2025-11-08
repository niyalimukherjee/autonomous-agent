# Autonomous AI Agent Framework

A powerful, open-source framework for building autonomous AI agents that can plan, execute multi-step tasks, use tools, maintain memory, and learn from experience.

## Features

- 🤖 **Autonomous Planning**: Agents break down complex tasks into actionable steps
- 🛠️ **Tool System**: Extensible tool framework with built-in tools (web search, calculator, file operations, etc.)
- 🧠 **Memory Management**: Short-term (conversation) and long-term (vector DB) memory
- 🔄 **Self-Reflection**: Agents analyze their performance and learn from mistakes
- 📊 **Execution Tracking**: Monitor agent decisions and actions in real-time
- 🎯 **Goal-Oriented**: Agents persist until tasks are completed or determine impossibility
- 🔌 **LLM Agnostic**: Works with any OpenAI-compatible API (Ollama, LM Studio, OpenAI, etc.)

## Architecture

```
┌─────────────────────────────────────────┐
│           User Query                     │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│         Agent Controller                 │
│  ┌──────────┐  ┌──────────┐             │
│  │ Planner  │  │ Executor │             │
│  └──────────┘  └──────────┘             │
└─────────────────┬───────────────────────┘
                  │
        ┌─────────┴─────────┐
        ▼                   ▼
┌──────────────┐    ┌──────────────┐
│   Memory     │    │   Tools      │
│ - Short-term │    │ - Web Search │
│ - Long-term  │    │ - Calculator │
│   (Vector DB)│    │ - File Ops   │
└──────────────┘    │ - Python Exec│
                    │ - Custom...  │
                    └──────────────┘
```

## Installation

### Prerequisites

- Python 3.9+
- Ollama (for local LLM) or access to OpenAI-compatible API

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/autonomous-agent-framework.git
cd autonomous-agent-framework
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up Ollama (for local LLMs):
```bash
# Install Ollama from https://ollama.ai
ollama pull llama3.2  # or any other model
```

4. Configure the agent:
```bash
cp config.example.yaml config.yaml
# Edit config.yaml with your settings
```

## Quick Start

### Basic Usage

```python
from agent import AutonomousAgent
from config import load_config

# Load configuration
config = load_config("config.yaml")

# Create agent
agent = AutonomousAgent(config)

# Run a task
result = agent.run("Find the latest news about AI and summarize the top 3 stories")

print(result)
```

### CLI Usage

```bash
# Interactive mode
python cli.py

# Single task
python cli.py --task "Calculate the compound interest on $10000 at 5% for 10 years"

# With verbose output
python cli.py --task "Research quantum computing" --verbose
```

## Configuration

Edit `config.yaml` to customize:

```yaml
llm:
  provider: "ollama"  # or "openai", "lmstudio"
  model: "llama3.2"
  base_url: "http://localhost:11434"
  temperature: 0.7

agent:
  max_iterations: 10
  reflection_enabled: true
  memory:
    short_term_size: 20
    long_term_enabled: true
    vector_db_path: "./data/memory"

tools:
  enabled:
    - web_search
    - calculator
    - python_executor
    - file_operations
```

## Available Tools

### Built-in Tools

1. **Web Search**: Search the internet using DuckDuckGo
2. **Calculator**: Evaluate mathematical expressions
3. **Python Executor**: Run Python code safely in a sandbox
4. **File Operations**: Read, write, and manage files
5. **Weather**: Get weather information
6. **Wikipedia**: Search and retrieve Wikipedia content

### Creating Custom Tools

```python
from tools.base import Tool

class MyCustomTool(Tool):
    name = "my_tool"
    description = "Description of what this tool does"
    
    def execute(self, **kwargs):
        # Your tool logic here
        return result
```

Register in `tools/__init__.py`:
```python
from tools.my_tool import MyCustomTool

AVAILABLE_TOOLS = {
    "my_tool": MyCustomTool(),
    # ... other tools
}
```

## Examples

### Example 1: Research Task
```python
agent.run("""
Research the top 5 programming languages in 2024,
compare their features, and create a markdown report
""")
```

### Example 2: Data Analysis
```python
agent.run("""
Download the CSV from [URL], analyze the data,
calculate summary statistics, and create visualizations
""")
```

### Example 3: Multi-Step Planning
```python
agent.run("""
1. Find the current price of Bitcoin
2. Calculate a 30-day moving average
3. Determine if now is a good time to buy based on technical indicators
""")
```

## Project Structure

```
autonomous-agent-framework/
├── agent/
│   ├── __init__.py
│   ├── core.py           # Main agent logic
│   ├── planner.py        # Task planning
│   ├── executor.py       # Action execution
│   └── reflector.py      # Self-reflection
├── memory/
│   ├── __init__.py
│   ├── short_term.py     # Conversation memory
│   └── long_term.py      # Vector database memory
├── tools/
│   ├── __init__.py
│   ├── base.py           # Base tool class
│   ├── web_search.py
│   ├── calculator.py
│   ├── python_executor.py
│   └── file_operations.py
├── llm/
│   ├── __init__.py
│   └── client.py         # LLM client wrapper
├── utils/
│   ├── __init__.py
│   └── logging.py
├── tests/
│   ├── test_agent.py
│   ├── test_tools.py
│   └── test_memory.py
├── examples/
│   ├── basic_usage.py
│   ├── custom_tool.py
│   └── advanced_agent.py
├── cli.py                # CLI interface
├── config.py             # Configuration loader
├── config.example.yaml   # Example configuration
├── requirements.txt
└── README.md
```

## Advanced Features

### Memory System

The framework includes two types of memory:

- **Short-term Memory**: Recent conversation history
- **Long-term Memory**: Semantic memory using ChromaDB for retrieval

### Self-Reflection

Agents can reflect on their performance:
```python
agent = AutonomousAgent(config, reflection_enabled=True)
# Agent will analyze its actions and improve over time
```

### Custom LLM Integration

```python
from llm.client import LLMClient

# Use any OpenAI-compatible API
client = LLMClient(
    provider="custom",
    base_url="https://your-api-endpoint.com",
    api_key="your-key"
)
```

## Testing

Run tests:
```bash
# All tests
pytest

# Specific test file
pytest tests/test_agent.py

# With coverage
pytest --cov=agent --cov=tools --cov=memory
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Roadmap

- [ ] Multi-agent collaboration
- [ ] Web UI dashboard
- [ ] More built-in tools
- [ ] Fine-tuning support
- [ ] Cloud deployment templates
- [ ] Agent marketplace

## License

MIT License - see LICENSE file for details

## Acknowledgments

- Built with [LangChain](https://github.com/langchain-ai/langchain) concepts
- Inspired by AutoGPT, BabyAGI, and other autonomous agent projects
- Uses [ChromaDB](https://www.trychroma.com/) for vector storage

## Support

- 📖 [Documentation](https://github.com/yourusername/autonomous-agent-framework/wiki)
- 💬 [Discussions](https://github.com/yourusername/autonomous-agent-framework/discussions)
- 🐛 [Issues](https://github.com/yourusername/autonomous-agent-framework/issues)
