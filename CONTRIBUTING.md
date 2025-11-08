# Contributing to Autonomous Agent Framework

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Code of Conduct

Be respectful, inclusive, and constructive in all interactions.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in Issues
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (OS, Python version, etc.)
   - Relevant logs or error messages

### Suggesting Features

1. Check if the feature has been suggested in Issues or Discussions
2. Create a new issue with:
   - Clear description of the feature
   - Use cases and benefits
   - Possible implementation approach (optional)

### Contributing Code

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/autonomous-agent-framework.git
   cd autonomous-agent-framework
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -e ".[dev]"
   ```

4. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

5. **Make your changes**
   - Write clear, documented code
   - Follow existing code style
   - Add tests for new functionality
   - Update documentation as needed

6. **Run tests**
   ```bash
   pytest
   pytest --cov=agent --cov=tools --cov=memory
   ```

7. **Format code**
   ```bash
   black .
   flake8 .
   ```

8. **Commit changes**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   ```

   Use conventional commits:
   - `feat:` - New feature
   - `fix:` - Bug fix
   - `docs:` - Documentation
   - `test:` - Tests
   - `refactor:` - Code refactoring
   - `style:` - Formatting
   - `chore:` - Maintenance

9. **Push and create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```
   Then create a PR on GitHub

## Development Guidelines

### Code Style

- Follow PEP 8 guidelines
- Use type hints where applicable
- Write docstrings for all public functions/classes
- Keep functions focused and single-purpose
- Maximum line length: 100 characters

### Testing

- Write tests for all new functionality
- Maintain test coverage above 80%
- Use pytest fixtures for common setup
- Mock external dependencies
- Test both success and failure cases

### Documentation

- Update README.md for major changes
- Add docstrings with Args, Returns, Raises sections
- Include examples in docstrings when helpful
- Update example scripts if needed

### Creating New Tools

When creating a new tool:

1. Inherit from `Tool` base class
2. Define `name`, `description`, and `parameters`
3. Implement `execute()` method
4. Add error handling
5. Write tests
6. Document usage

Example:
```python
from tools.base import Tool

class MyTool(Tool):
    name = "my_tool"
    description = "Description of what the tool does"
    parameters = {
        "type": "object",
        "properties": {
            "param1": {
                "type": "string",
                "description": "Parameter description"
            }
        },
        "required": ["param1"]
    }
    
    def execute(self, param1: str, **kwargs) -> str:
        """Execute the tool."""
        try:
            # Tool logic here
            return "Result"
        except Exception as e:
            return f"Error: {str(e)}"
```

## Project Structure

```
autonomous-agent-framework/
├── agent/          # Core agent logic
├── memory/         # Memory systems
├── tools/          # Tool implementations
├── llm/            # LLM client
├── utils/          # Utilities
├── examples/       # Example scripts
├── tests/          # Test suite
└── docs/           # Documentation
```

## Questions?

- Open a Discussion on GitHub
- Check existing Issues
- Review the documentation

Thank you for contributing!
