"""Web search tool using DuckDuckGo."""

from typing import Dict, Any
from tools.base import Tool

try:
    from duckduckgo_search import DDGS
    DDGS_AVAILABLE = True
except ImportError:
    DDGS_AVAILABLE = False


class WebSearchTool(Tool):
    """Tool for searching the web using DuckDuckGo."""
    
    name = "web_search"
    description = "Search the web for information using DuckDuckGo. Returns relevant search results."
    parameters = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query"
            },
            "max_results": {
                "type": "integer",
                "description": "Maximum number of results to return (default: 5)",
                "default": 5
            }
        },
        "required": ["query"]
    }
    
    def __init__(self, max_results: int = 5, timeout: int = 30):
        """
        Initialize web search tool.
        
        Args:
            max_results: Maximum number of results to return
            timeout: Request timeout in seconds
        """
        self.max_results = max_results
        self.timeout = timeout
        
        if not DDGS_AVAILABLE:
            raise ImportError(
                "duckduckgo-search is not installed. "
                "Install it with: pip install duckduckgo-search"
            )
    
    def execute(self, query: str, max_results: int = None, **kwargs) -> str:
        """
        Execute web search.
        
        Args:
            query: Search query
            max_results: Maximum number of results (overrides default)
            
        Returns:
            Formatted search results
        """
        if not query:
            return "Error: Search query cannot be empty"
        
        max_results = max_results or self.max_results
        
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
            
            if not results:
                return f"No results found for query: {query}"
            
            # Format results
            formatted_results = [f"Search Results for '{query}':\n"]
            
            for i, result in enumerate(results, 1):
                title = result.get('title', 'No title')
                snippet = result.get('body', 'No description')
                url = result.get('href', 'No URL')
                
                formatted_results.append(
                    f"\n{i}. {title}\n"
                    f"   URL: {url}\n"
                    f"   {snippet}\n"
                )
            
            return "".join(formatted_results)
            
        except Exception as e:
            return f"Error performing web search: {str(e)}"


if __name__ == "__main__":
    # Test the tool
    tool = WebSearchTool()
    result = tool.execute(query="artificial intelligence latest news")
    print(result)
