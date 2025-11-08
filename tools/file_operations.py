"""File operations tool for reading and writing files."""

import os
from pathlib import Path
from typing import Dict, Any, List
from tools.base import Tool


class FileOperationsTool(Tool):
    """Tool for file operations (read, write, list)."""
    
    name = "file_operations"
    description = (
        "Perform file operations: read, write, append, list files in directory. "
        "Operations are restricted to the workspace directory for safety."
    )
    parameters = {
        "type": "object",
        "properties": {
            "operation": {
                "type": "string",
                "enum": ["read", "write", "append", "list", "delete"],
                "description": "File operation to perform"
            },
            "path": {
                "type": "string",
                "description": "File or directory path (relative to workspace)"
            },
            "content": {
                "type": "string",
                "description": "Content to write (for write/append operations)"
            }
        },
        "required": ["operation", "path"]
    }
    
    def __init__(
        self,
        workspace_dir: str = "./workspace",
        allowed_extensions: List[str] = None,
        max_file_size: int = 10485760  # 10MB
    ):
        """
        Initialize file operations tool.
        
        Args:
            workspace_dir: Base directory for file operations
            allowed_extensions: List of allowed file extensions
            max_file_size: Maximum file size in bytes
        """
        self.workspace_dir = Path(workspace_dir).resolve()
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        
        self.allowed_extensions = allowed_extensions or [
            '.txt', '.md', '.json', '.csv', '.yaml', '.yml', '.py'
        ]
        self.max_file_size = max_file_size
    
    def execute(
        self,
        operation: str,
        path: str,
        content: str = None,
        **kwargs
    ) -> str:
        """
        Execute file operation.
        
        Args:
            operation: Operation type (read, write, append, list, delete)
            path: File or directory path
            content: Content for write operations
            
        Returns:
            Operation result
        """
        try:
            # Resolve path within workspace
            full_path = self._resolve_path(path)
            
            if operation == "read":
                return self._read_file(full_path)
            elif operation == "write":
                return self._write_file(full_path, content or "")
            elif operation == "append":
                return self._append_file(full_path, content or "")
            elif operation == "list":
                return self._list_directory(full_path)
            elif operation == "delete":
                return self._delete_file(full_path)
            else:
                return f"Error: Unknown operation '{operation}'"
                
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _resolve_path(self, path: str) -> Path:
        """
        Resolve and validate path within workspace.
        
        Args:
            path: Relative path
            
        Returns:
            Resolved absolute path
            
        Raises:
            ValueError: If path is outside workspace
        """
        full_path = (self.workspace_dir / path).resolve()
        
        # Ensure path is within workspace
        if not str(full_path).startswith(str(self.workspace_dir)):
            raise ValueError("Path must be within workspace directory")
        
        return full_path
    
    def _check_extension(self, path: Path) -> None:
        """
        Check if file extension is allowed.
        
        Args:
            path: File path
            
        Raises:
            ValueError: If extension not allowed
        """
        if path.suffix and path.suffix not in self.allowed_extensions:
            raise ValueError(
                f"File extension '{path.suffix}' not allowed. "
                f"Allowed: {', '.join(self.allowed_extensions)}"
            )
    
    def _read_file(self, path: Path) -> str:
        """Read file contents."""
        if not path.exists():
            return f"Error: File not found: {path.name}"
        
        if not path.is_file():
            return f"Error: Path is not a file: {path.name}"
        
        if path.stat().st_size > self.max_file_size:
            return f"Error: File too large (max {self.max_file_size} bytes)"
        
        self._check_extension(path)
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            return f"File: {path.name}\n\n{content}"
        except UnicodeDecodeError:
            return "Error: File is not a text file"
    
    def _write_file(self, path: Path, content: str) -> str:
        """Write content to file."""
        self._check_extension(path)
        
        # Create parent directories
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return f"Successfully wrote to {path.name} ({len(content)} characters)"
    
    def _append_file(self, path: Path, content: str) -> str:
        """Append content to file."""
        self._check_extension(path)
        
        # Create parent directories
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'a', encoding='utf-8') as f:
            f.write(content)
        
        return f"Successfully appended to {path.name} ({len(content)} characters)"
    
    def _list_directory(self, path: Path) -> str:
        """List directory contents."""
        if not path.exists():
            # If path doesn't exist and it's the workspace, create it
            if path == self.workspace_dir:
                path.mkdir(parents=True, exist_ok=True)
                return "Directory created (empty)"
            return f"Error: Directory not found: {path.name}"
        
        if not path.is_dir():
            return f"Error: Path is not a directory: {path.name}"
        
        items = []
        for item in sorted(path.iterdir()):
            item_type = "DIR" if item.is_dir() else "FILE"
            size = item.stat().st_size if item.is_file() else "-"
            items.append(f"  [{item_type}] {item.name} ({size} bytes)" if isinstance(size, int) else f"  [{item_type}] {item.name}")
        
        if not items:
            return f"Directory '{path.name}' is empty"
        
        return f"Contents of '{path.name}':\n" + "\n".join(items)
    
    def _delete_file(self, path: Path) -> str:
        """Delete file."""
        if not path.exists():
            return f"Error: File not found: {path.name}"
        
        if not path.is_file():
            return f"Error: Path is not a file: {path.name}"
        
        self._check_extension(path)
        
        path.unlink()
        return f"Successfully deleted {path.name}"


if __name__ == "__main__":
    # Test the tool
    tool = FileOperationsTool(workspace_dir="./test_workspace")
    
    # Test write
    result = tool.execute(
        operation="write",
        path="test.txt",
        content="Hello, World!\nThis is a test file."
    )
    print(result)
    
    # Test read
    result = tool.execute(operation="read", path="test.txt")
    print(result)
    
    # Test list
    result = tool.execute(operation="list", path=".")
    print(result)
