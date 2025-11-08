"""Logging utilities for the autonomous agent framework."""

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    console_output: bool = True,
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    Set up logging configuration.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path for logging
        console_output: Whether to output to console
        format_string: Custom format string
        
    Returns:
        Configured logger instance
    """
    # Create logger
    logger = logging.getLogger("autonomous_agent")
    logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Default format
    if format_string is None:
        format_string = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    formatter = logging.Formatter(format_string)
    
    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, level.upper()))
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        # Create log directory if needed
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(getattr(logging, level.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str = "autonomous_agent") -> logging.Logger:
    """
    Get a logger instance.
    
    Args:
        name: Logger name
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class AgentLogger:
    """Custom logger for agent operations."""
    
    def __init__(self, name: str = "agent", config: dict = None):
        """
        Initialize agent logger.
        
        Args:
            name: Logger name
            config: Logging configuration dictionary
        """
        config = config or {}
        
        self.logger = setup_logging(
            level=config.get('level', 'INFO'),
            log_file=config.get('file'),
            console_output=config.get('console_output', True),
            format_string=config.get('format')
        )
        
        self.name = name
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self.logger.debug(f"[{self.name}] {message}", **kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self.logger.info(f"[{self.name}] {message}", **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self.logger.warning(f"[{self.name}] {message}", **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        self.logger.error(f"[{self.name}] {message}", **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        self.logger.critical(f"[{self.name}] {message}", **kwargs)
    
    def log_tool_call(self, tool_name: str, parameters: dict, result: str):
        """Log a tool call."""
        self.info(f"Tool call: {tool_name} with {parameters}")
        self.debug(f"Tool result: {result[:200]}..." if len(result) > 200 else f"Tool result: {result}")
    
    def log_plan(self, plan: list):
        """Log an agent plan."""
        self.info(f"Created plan with {len(plan)} steps")
        for step in plan:
            self.debug(f"  Step {step.get('step_number')}: {step.get('description')}")
    
    def log_execution(self, step_number: int, success: bool, details: str = ""):
        """Log step execution."""
        status = "SUCCESS" if success else "FAILED"
        self.info(f"Step {step_number}: {status}")
        if details:
            self.debug(f"  Details: {details}")
    
    def log_reflection(self, reflection: dict):
        """Log agent reflection."""
        self.info("Reflection completed")
        
        if reflection.get('learnings'):
            self.debug(f"Learnings: {len(reflection['learnings'])}")
            for learning in reflection['learnings']:
                self.debug(f"  - {learning}")


if __name__ == "__main__":
    # Test logging
    logger = AgentLogger("test_agent", {
        'level': 'DEBUG',
        'console_output': True
    })
    
    logger.info("Agent initialized")
    logger.debug("This is a debug message")
    logger.warning("This is a warning")
    
    logger.log_tool_call("calculator", {"expression": "2+2"}, "4")
    logger.log_plan([
        {"step_number": 1, "description": "Calculate result"},
        {"step_number": 2, "description": "Format output"}
    ])
