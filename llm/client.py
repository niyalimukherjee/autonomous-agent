import json
import requests
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod


class BaseLLMClient(ABC):
    """Base class for LLM clients."""
    
    @abstractmethod
    def generate(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Generate a response from the LLM."""
        pass


class OllamaClient(BaseLLMClient):
    """Client for Ollama LLM."""
    
    def __init__(self, model: str, base_url: str = "http://localhost:11434", **kwargs):
        """Initialize Ollama client."""
        self.model = model
        self.base_url = base_url.rstrip('/')
        self.temperature = kwargs.get('temperature', 0.7)
        self.max_tokens = kwargs.get('max_tokens', 4096)
        self.timeout = kwargs.get('timeout', 120)
    
    def generate(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Generate response using Ollama."""
        url = f"{self.base_url}/api/chat"
        
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": kwargs.get('temperature', self.temperature),
                "num_predict": kwargs.get('max_tokens', self.max_tokens)
            }
        }
        
        try:
            response = requests.post(
                url,
                json=payload,
                timeout=kwargs.get('timeout', self.timeout)
            )
            response.raise_for_status()
            result = response.json()
            return result.get('message', {}).get('content', '')
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Ollama API error: {str(e)}")


class OpenAIClient(BaseLLMClient):
    """Client for OpenAI-compatible APIs."""
    
    def __init__(
        self,
        model: str,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        **kwargs
    ):
        """Initialize OpenAI client."""
        self.model = model
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.temperature = kwargs.get('temperature', 0.7)
        self.max_tokens = kwargs.get('max_tokens', 4096)
        self.timeout = kwargs.get('timeout', 120)
    
    def generate(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Generate response using OpenAI API."""
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": kwargs.get('temperature', self.temperature),
            "max_tokens": kwargs.get('max_tokens', self.max_tokens)
        }
        
        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=kwargs.get('timeout', self.timeout)
            )
            response.raise_for_status()
            result = response.json()
            return result['choices'][0]['message']['content']
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"OpenAI API error: {str(e)}")


class LLMClient:
    """Main LLM client that routes to appropriate provider."""
    
    def __init__(self, provider: str, **config):
        """
        Initialize LLM client.
        
        Args:
            provider: LLM provider ('ollama', 'openai', 'lmstudio', etc.)
            **config: Configuration parameters
        """
        self.provider = provider.lower()
        self.config = config
        
        # Initialize the appropriate client
        if self.provider == 'ollama':
            self.client = OllamaClient(
                model=config.get('model', 'llama3.2'),
                base_url=config.get('base_url', 'http://localhost:11434'),
                temperature=config.get('temperature', 0.7),
                max_tokens=config.get('max_tokens', 4096),
                timeout=config.get('timeout', 120)
            )
        elif self.provider in ['openai', 'lmstudio', 'custom']:
            self.client = OpenAIClient(
                model=config.get('model', 'gpt-3.5-turbo'),
                api_key=config.get('api_key', ''),
                base_url=config.get('base_url', 'https://api.openai.com/v1'),
                temperature=config.get('temperature', 0.7),
                max_tokens=config.get('max_tokens', 4096),
                timeout=config.get('timeout', 120)
            )
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Generate a response from the LLM.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            system_prompt: Optional system prompt to prepend
            **kwargs: Additional generation parameters
            
        Returns:
            Generated text response
        """
        # Prepend system prompt if provided
        if system_prompt:
            messages = [
                {"role": "system", "content": system_prompt},
                *messages
            ]
        
        return self.client.generate(messages, **kwargs)
    
    def chat(self, user_message: str, conversation_history: List[Dict[str, str]] = None, **kwargs) -> str:
        """
        Have a simple chat interaction.
        
        Args:
            user_message: User's message
            conversation_history: Previous conversation messages
            **kwargs: Additional parameters
            
        Returns:
            Assistant's response
        """
        messages = conversation_history or []
        messages.append({"role": "user", "content": user_message})
        
        return self.generate(messages, **kwargs)


def create_llm_client(config: Dict[str, Any]) -> LLMClient:
    """
    Factory function to create LLM client from configuration.
    
    Args:
        config: Configuration dictionary with 'llm' section
        
    Returns:
        Initialized LLM client
    """
    llm_config = config.get('llm', {})
    
    return LLMClient(
        provider=llm_config.get('provider', 'ollama'),
        model=llm_config.get('model', 'llama3.2'),
        base_url=llm_config.get('base_url', 'http://localhost:11434'),
        api_key=llm_config.get('api_key', ''),
        temperature=llm_config.get('temperature', 0.7),
        max_tokens=llm_config.get('max_tokens', 4096),
        timeout=llm_config.get('timeout', 120)
    )


if __name__ == "__main__":
    # Test LLM client
    client = LLMClient(
        provider="ollama",
        model="llama3.2",
        base_url="http://localhost:11434"
    )
    
    response = client.chat("What is the capital of France?")
    print(f"Response: {response}")