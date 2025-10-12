"""
Base tool class for common functionality
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from livekit.agents import function_tool, RunContext
from .common import (
    create_error_response, create_success_response, validate_required_fields,
    safe_file_operation, get_file_path_safe
)


class BaseTool(ABC):
    """Base class for all tools with common functionality."""
    
    def __init__(self, tool_name: str):
        self.tool_name = tool_name
    
    def validate_input(self, data: Dict[str, Any], required_fields: List[str]) -> Optional[Dict[str, Any]]:
        """Validate input data and return error if invalid."""
        error = validate_required_fields(data, required_fields)
        if error:
            return create_error_response(error)
        return None
    
    def handle_file_operation(self, operation, error_message: str) -> Dict[str, Any]:
        """Handle file operations with error handling."""
        return safe_file_operation(operation, error_message)
    
    def get_data_file_path(self, filename: str) -> str:
        """Get data file path safely."""
        return get_file_path_safe(filename)
    
    @abstractmethod
    def process(self, **kwargs) -> Dict[str, Any]:
        """Process the tool logic. Must be implemented by subclasses."""
        pass
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool with error handling."""
        try:
            return self.process(**kwargs)
        except Exception as e:
            return create_error_response(f"Error in {self.tool_name}: {str(e)}")


class CSVTool(BaseTool):
    """Base class for tools that work with CSV files."""
    
    def read_csv_data(self, filename: str) -> Dict[str, Any]:
        """Read CSV data with error handling."""
        def operation():
            from .common import read_csv_file
            file_path = self.get_data_file_path(filename)
            return {"success": True, "data": read_csv_file(file_path), "file_path": file_path}
        
        return self.handle_file_operation(operation, f"{filename} file not found")


class JSONTool(BaseTool):
    """Base class for tools that work with JSON files."""
    
    def read_json_data(self, filename: str) -> Dict[str, Any]:
        """Read JSON data with error handling."""
        def operation():
            from .common import read_json_file
            file_path = self.get_data_file_path(filename)
            return {"data": read_json_file(file_path), "file_path": file_path}
        
        return self.handle_file_operation(operation, f"{filename} file not found")
    
    def write_json_data(self, filename: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Write JSON data with error handling."""
        def operation():
            from .common import write_json_file
            file_path = self.get_data_file_path(filename)
            write_json_file(file_path, data)
            return {"success": True}
        
        return self.handle_file_operation(operation, f"Error writing {filename}")


def create_tool_function(tool_class, **default_kwargs):
    """Create a LiveKit function tool from a tool class."""
    def tool_wrapper(context: RunContext, **kwargs):
        tool = tool_class()
        merged_kwargs = {**default_kwargs, **kwargs}
        return tool.execute(**merged_kwargs)
    
    return function_tool()(tool_wrapper)
