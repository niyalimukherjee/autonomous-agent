"""Example of creating and using a custom tool."""

from tools.base import Tool
from tools import initialize_tools
from config import get_default_config
from agent import AutonomousAgent


class WeatherTool(Tool):
    """Custom tool for getting weather information (mock implementation)."""
    
    name = "weather"
    description = "Get current weather information for a location"
    parameters = {
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "City name or location"
            },
            "units": {
                "type": "string",
                "enum": ["celsius", "fahrenheit"],
                "description": "Temperature units (default: celsius)",
                "default": "celsius"
            }
        },
        "required": ["location"]
    }
    
    def execute(self, location: str, units: str = "celsius", **kwargs) -> str:
        """
        Execute weather lookup.
        
        Note: This is a mock implementation. In a real tool, you would
        call a weather API like OpenWeatherMap or WeatherAPI.
        
        Args:
            location: Location to get weather for
            units: Temperature units
            
        Returns:
            Weather information
        """
        # Mock weather data
        mock_data = {
            "temperature": 22 if units == "celsius" else 72,
            "condition": "Partly Cloudy",
            "humidity": "65%",
            "wind": "10 km/h"
        }
        
        unit_symbol = "°C" if units == "celsius" else "°F"
        
        result = f"""Weather for {location}:
Temperature: {mock_data['temperature']}{unit_symbol}
Condition: {mock_data['condition']}
Humidity: {mock_data['humidity']}
Wind: {mock_data['wind']}

Note: This is mock data. Integrate a real weather API for actual data.
"""
        return result


class TimezoneTool(Tool):
    """Custom tool for getting timezone information."""
    
    name = "timezone"
    description = "Get current time and timezone information for a location"
    parameters = {
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "City name or timezone"
            }
        },
        "required": ["location"]
    }
    
    def execute(self, location: str, **kwargs) -> str:
        """
        Get timezone information.
        
        Note: Mock implementation.
        
        Args:
            location: Location to get timezone for
            
        Returns:
            Timezone information
        """
        from datetime import datetime
        
        # Mock timezone data
        timezones = {
            "new york": "EST (UTC-5)",
            "london": "GMT (UTC+0)",
            "tokyo": "JST (UTC+9)",
            "sydney": "AEST (UTC+10)",
            "paris": "CET (UTC+1)"
        }
        
        location_lower = location.lower()
        timezone = timezones.get(location_lower, "UTC+0")
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        return f"""Timezone information for {location}:
Timezone: {timezone}
Current local time (approximate): {current_time}

Note: This is mock data. Integrate a real timezone API for accurate data.
"""


def main():
    """Demonstrate custom tool usage."""
    print("="*80)
    print("Custom Tool Example")
    print("="*80)
    
    # Load configuration
    config = get_default_config()
    config._config['agent']['verbose'] = True
    
    # Initialize standard tools
    tool_registry = initialize_tools(config.to_dict())
    
    # Register custom tools
    print("\nRegistering custom tools...")
    tool_registry.register(WeatherTool())
    tool_registry.register(TimezoneTool())
    print(f"Registered tools: {', '.join(tool_registry.list_tools())}\n")
    
    # Create agent with custom tools
    agent = AutonomousAgent(config.to_dict())
    agent.tool_registry = tool_registry  # Replace with our registry
    
    # Example 1: Use weather tool
    print("\n" + "-"*80)
    print("Example 1: Using Weather Tool")
    print("-"*80)
    
    result = agent.run("What's the weather like in Paris?")
    print(f"\nResult: {result}\n")
    
    # Example 2: Use timezone tool
    print("\n" + "-"*80)
    print("Example 2: Using Timezone Tool")
    print("-"*80)
    
    result = agent.run("What time is it in Tokyo?")
    print(f"\nResult: {result}\n")
    
    # Example 3: Combine multiple custom tools
    print("\n" + "-"*80)
    print("Example 3: Combining Tools")
    print("-"*80)
    
    result = agent.run(
        "Tell me the weather and current time in London"
    )
    print(f"\nResult: {result}\n")
    
    print("="*80)
    print("Custom tool example completed!")
    print("="*80)
    print("\nTo create your own tools:")
    print("1. Create a class inheriting from Tool")
    print("2. Define name, description, and parameters")
    print("3. Implement the execute() method")
    print("4. Register with tool_registry.register(YourTool())")


if __name__ == "__main__":
    main()
