"""
Context manager for handling file context
"""
from pathlib import Path

class ContextManager:
    """Manages file context for the assistant"""
    
    def __init__(self):
        """Initialize context manager"""
        self.files = {}  # filepath -> content
    
    def add_file(self, filepath):
        """
        Add a file to context
        
        Args:
            filepath: Path to file to add
        """
        path = Path(filepath)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        if not path.is_file():
            raise ValueError(f"Not a file: {filepath}")
        
        # Read file content
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            # Try with latin-1 encoding for binary files
            with open(path, 'r', encoding='latin-1') as f:
                content = f.read()
        
        # Store with relative or absolute path
        self.files[str(path)] = content
    
    def remove_file(self, filepath):
        """Remove a file from context"""
        if filepath in self.files:
            del self.files[filepath]
    
    def clear(self):
        """Clear all context"""
        self.files = {}
    
    def get_files(self):
        """Get list of files in context"""
        return list(self.files.keys())
    
    def get_context_text(self):
        """
        Get formatted context text for prompt
        
        Returns:
            Formatted string with all file contents
        """
        if not self.files:
            return ""
        
        context_parts = []
        for filepath, content in self.files.items():
            context_parts.append(f"File: {filepath}")
            context_parts.append("```")
            context_parts.append(content)
            context_parts.append("```")
            context_parts.append("")
        
        return "\n".join(context_parts)
    
    def get_context_size(self):
        """Get total size of context in characters"""
        return sum(len(content) for content in self.files.values())