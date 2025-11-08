"""Wikipedia search and content retrieval tool."""

from typing import Dict, Any
from tools.base import Tool

try:
    import wikipedia
    WIKIPEDIA_AVAILABLE = True
except ImportError:
    WIKIPEDIA_AVAILABLE = False


class WikipediaTool(Tool):
    """Tool for searching and retrieving Wikipedia content."""
    
    name = "wikipedia"
    description = (
        "Search Wikipedia and retrieve article content. "
        "Useful for getting factual information about topics, people, places, and concepts."
    )
    parameters = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Search query or article title"
            },
            "sentences": {
                "type": "integer",
                "description": "Number of sentences to return (default: 5)",
                "default": 5
            }
        },
        "required": ["query"]
    }
    
    def __init__(self, default_sentences: int = 5):
        """
        Initialize Wikipedia tool.
        
        Args:
            default_sentences: Default number of sentences to return
        """
        self.default_sentences = default_sentences
        
        if not WIKIPEDIA_AVAILABLE:
            raise ImportError(
                "wikipedia package is not installed. "
                "Install it with: pip install wikipedia"
            )
    
    def execute(self, query: str, sentences: int = None, **kwargs) -> str:
        """
        Execute Wikipedia search.
        
        Args:
            query: Search query
            sentences: Number of sentences to return
            
        Returns:
            Wikipedia content or error message
        """
        if not query:
            return "Error: Query cannot be empty"
        
        sentences = sentences or self.default_sentences
        
        try:
            # Search for the page
            search_results = wikipedia.search(query, results=3)
            
            if not search_results:
                return f"No Wikipedia articles found for: {query}"
            
            # Try to get the first result
            try:
                page = wikipedia.page(search_results[0], auto_suggest=False)
                
                # Get summary
                summary = wikipedia.summary(search_results[0], sentences=sentences, auto_suggest=False)
                
                result = [
                    f"Wikipedia: {page.title}",
                    f"URL: {page.url}",
                    f"\nSummary:",
                    summary
                ]
                
                # Add related searches if available
                if len(search_results) > 1:
                    result.append(f"\nRelated articles: {', '.join(search_results[1:])}")
                
                return "\n".join(result)
                
            except wikipedia.exceptions.DisambiguationError as e:
                # If disambiguation page, show options
                options = e.options[:5]  # Show first 5 options
                return (
                    f"'{query}' is ambiguous. Please be more specific.\n"
                    f"Possible options:\n" + "\n".join(f"  - {opt}" for opt in options)
                )
            
            except wikipedia.exceptions.PageError:
                return f"Wikipedia page not found for: {query}"
                
        except Exception as e:
            return f"Error accessing Wikipedia: {str(e)}"


if __name__ == "__main__":
    # Test the tool
    tool = WikipediaTool()
    
    # Test successful search
    result = tool.execute(query="Artificial Intelligence", sentences=3)
    print(result)
    print("\n" + "="*80 + "\n")
    
    # Test ambiguous search
    result = tool.execute(query="Python")
    print(result)
