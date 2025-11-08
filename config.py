"""Configuration management for the autonomous agent framework."""

import os
import yaml
from typing import Dict, Any
from pathlib import Path


class Config:
    """Configuration class for managing agent settings."""
    
    def __init__(self, config_dict: Dict[str, Any]):
        """Initialize configuration from dictionary."""
        self._config = config_dict
        
    def __getattr__(self, name: str) -> Any:
        """Get configuration value by attribute access."""
        if name.startswith('_'):
            return object.__getattribute__(self, name)
        return self._config.get(name)
    
    def __getitem__(self, key: str) -> Any:
        """Get configuration value by key access."""
        return self._config[key]
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value with default."""
        return self._config.get(key, default)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return self._config.copy()


def load_config(config_path: str = "config.yaml") -> Config:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Config object with loaded settings
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        yaml.YAMLError: If config file is invalid
    """
    config_file = Path(config_path)
    
    if not config_file.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}\n"
            "Please copy config.example.yaml to config.yaml and configure it."
        )
    
    with open(config_file, 'r') as f:
        config_dict = yaml.safe_load(f)
    
    # Create necessary directories
    _create_directories(config_dict)
    
    return Config(config_dict)


def load_config_from_dict(config_dict: Dict[str, Any]) -> Config:
    """
    Load configuration from dictionary.
    
    Args:
        config_dict: Configuration dictionary
        
    Returns:
        Config object
    """
    _create_directories(config_dict)
    return Config(config_dict)


def _create_directories(config_dict: Dict[str, Any]) -> None:
    """Create necessary directories from configuration."""
    directories = []
    
    # Memory directory
    if config_dict.get('memory', {}).get('long_term', {}).get('path'):
        directories.append(config_dict['memory']['long_term']['path'])
    
    # Logging directory
    if config_dict.get('logging', {}).get('file'):
        log_dir = Path(config_dict['logging']['file']).parent
        directories.append(str(log_dir))
    
    # Workspace directory
    if config_dict.get('tools', {}).get('file_operations', {}).get('workspace_dir'):
        directories.append(config_dict['tools']['file_operations']['workspace_dir'])
    
    # Create all directories
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)


def get_default_config() -> Config:
    """
    Get default configuration.
    
    Returns:
        Config object with default settings
    """
    default_config = {
        'llm': {
            'provider': 'ollama',
            'model': 'llama3.2',
            'base_url': 'http://localhost:11434',
            'api_key': '',
            'temperature': 0.7,
            'max_tokens': 4096,
            'timeout': 120
        },
        'agent': {
            'name': 'AutonomousAgent',
            'max_iterations': 15,
            'max_thinking_time': 300,
            'reflection_enabled': True,
            'verbose': False
        },
        'memory': {
            'short_term': {
                'enabled': True,
                'max_messages': 20
            },
            'long_term': {
                'enabled': True,
                'type': 'chromadb',
                'path': './data/memory',
                'collection_name': 'agent_memory',
                'embedding_model': 'all-MiniLM-L6-v2',
                'similarity_threshold': 0.7
            }
        },
        'tools': {
            'enabled': ['web_search', 'calculator', 'file_operations'],
            'web_search': {
                'max_results': 5,
                'timeout': 30
            },
            'python_executor': {
                'timeout': 30,
                'allow_imports': ['math', 'datetime', 'json', 're', 'statistics'],
                'deny_imports': ['os', 'sys', 'subprocess'],
                'max_output_length': 10000
            },
            'file_operations': {
                'workspace_dir': './workspace',
                'allowed_extensions': ['.txt', '.md', '.json', '.csv', '.py'],
                'max_file_size': 10485760
            }
        },
        'logging': {
            'level': 'INFO',
            'file': './logs/agent.log',
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            'console_output': True
        },
        'safety': {
            'max_tool_calls_per_iteration': 5,
            'max_total_tool_calls': 50,
            'require_confirmation': False,
            'dangerous_operations': ['file_delete', 'system_command']
        }
    }
    
    return Config(default_config)


if __name__ == "__main__":
    # Test configuration loading
    try:
        config = load_config()
        print("Configuration loaded successfully!")
        print(f"LLM Provider: {config.llm['provider']}")
        print(f"Model: {config.llm['model']}")
    except FileNotFoundError:
        print("Using default configuration")
        config = get_default_config()
        print(f"LLM Provider: {config.llm['provider']}")
