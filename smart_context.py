"""
Smart context manager that can automatically find relevant files
"""
import os
from pathlib import Path
import re

class SmartContext:
    """Intelligently select relevant files based on user queries"""
    
    def __init__(self, working_dir=None):
        """
        Initialize smart context
        
        Args:
            working_dir: Root directory to search
        """
        self.working_dir = Path(working_dir) if working_dir else Path.cwd()
        self.ignore_patterns = [
            '__pycache__',
            '.git',
            'node_modules',
            '.venv',
            'venv',
            '.env',
            'build',
            'dist',
            '.pytest_cache',
            '.mypy_cache',
            '*.pyc',
            '*.pyo',
            '*.so',
            '*.dylib',
            '.DS_Store'
        ]
    
    def find_files_by_name(self, pattern):
        """
        Find files matching a name pattern
        
        Args:
            pattern: Filename pattern (can include wildcards)
            
        Returns:
            List of matching file paths
        """
        matches = []
        for path in self.working_dir.rglob(pattern):
            if self._should_ignore(path):
                continue
            if path.is_file():
                matches.append(str(path))
        return matches
    
    def find_files_by_extension(self, extensions):
        """
        Find all files with given extensions
        
        Args:
            extensions: List of extensions (e.g., ['.py', '.js'])
            
        Returns:
            List of matching file paths
        """
        if isinstance(extensions, str):
            extensions = [extensions]
        
        matches = []
        for ext in extensions:
            if not ext.startswith('.'):
                ext = '.' + ext
            
            for path in self.working_dir.rglob(f'*{ext}'):
                if self._should_ignore(path):
                    continue
                if path.is_file():
                    matches.append(str(path))
        
        return matches
    
    def find_related_files(self, filepath):
        """
        Find files related to the given file
        
        Args:
            filepath: Path to file
            
        Returns:
            List of related file paths
        """
        path = Path(filepath)
        related = []
        
        # Find files in the same directory
        if path.parent.exists():
            for sibling in path.parent.iterdir():
                if sibling.is_file() and sibling != path:
                    if not self._should_ignore(sibling):
                        related.append(str(sibling))
        
        # Find test files
        test_patterns = [
            f'test_{path.stem}',
            f'{path.stem}_test',
            path.stem
        ]
        
        for pattern in test_patterns:
            for test_file in self.working_dir.rglob(f'{pattern}*{path.suffix}'):
                if test_file != path and not self._should_ignore(test_file):
                    related.append(str(test_file))
        
        return list(set(related))  # Remove duplicates
    
    def search_in_files(self, search_term):
        """
        Search for files containing a specific term
        
        Args:
            search_term: Term to search for
            
        Returns:
            List of file paths containing the term
        """
        matches = []
        
        # Get all code files
        code_extensions = ['.py', '.js', '.jsx', '.ts', '.tsx', '.java', '.cpp', '.c', '.h', '.go', '.rs', '.rb']
        
        for ext in code_extensions:
            for path in self.working_dir.rglob(f'*{ext}'):
                if self._should_ignore(path):
                    continue
                
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if search_term.lower() in content.lower():
                            matches.append(str(path))
                except:
                    continue
        
        return matches
    
    def find_entry_points(self):
        """
        Find likely entry point files (main.py, index.js, etc.)
        
        Returns:
            List of entry point file paths
        """
        entry_points = []
        
        patterns = [
            'main.py', 'app.py', '__main__.py',
            'index.js', 'index.ts', 'app.js', 'server.js',
            'main.go', 'main.rs', 'Main.java'
        ]
        
        for pattern in patterns:
            for path in self.working_dir.rglob(pattern):
                if not self._should_ignore(path):
                    entry_points.append(str(path))
        
        return entry_points
    
    def find_config_files(self):
        """
        Find configuration files
        
        Returns:
            List of config file paths
        """
        configs = []
        
        patterns = [
            'config.py', 'settings.py', 'config.json', 'config.yaml',
            'package.json', 'requirements.txt', 'Cargo.toml', 'go.mod',
            '.env', '.env.example', 'setup.py', 'pyproject.toml'
        ]
        
        for pattern in patterns:
            for path in self.working_dir.rglob(pattern):
                if not self._should_ignore(path):
                    configs.append(str(path))
        
        return configs
    
    def auto_select_context(self, query):
        """
        Automatically select relevant files based on a user query
        
        Args:
            query: User's question or request
            
        Returns:
            List of relevant file paths
        """
        relevant_files = []
        
        # Extract potential file references from query
        # Look for .py, .js, etc. in the query
        file_pattern = r'(\w+\.(py|js|jsx|ts|tsx|java|cpp|c|h|go|rs|rb))'
        mentioned_files = re.findall(file_pattern, query.lower())
        
        for file_match, _ in mentioned_files:
            found = self.find_files_by_name(file_match)
            relevant_files.extend(found)
        
        # If specific keywords, add relevant files
        keywords = {
            'test': lambda: self.find_files_by_name('test_*.py') + self.find_files_by_name('*_test.py'),
            'config': lambda: self.find_config_files(),
            'main': lambda: self.find_entry_points(),
            'auth': lambda: self.search_in_files('auth'),
            'api': lambda: self.search_in_files('api'),
            'model': lambda: self.search_in_files('model'),
        }
        
        for keyword, finder in keywords.items():
            if keyword in query.lower():
                relevant_files.extend(finder())
        
        # Remove duplicates and limit
        relevant_files = list(set(relevant_files))[:10]  # Max 10 files
        
        return relevant_files
    
    def _should_ignore(self, path):
        """Check if path should be ignored"""
        path_str = str(path)
        
        for pattern in self.ignore_patterns:
            if pattern.startswith('*'):
                if path_str.endswith(pattern[1:]):
                    return True
            elif pattern in path_str:
                return True
        
        return False
    
    def get_project_structure(self, max_depth=3):
        """
        Get a tree representation of the project structure
        
        Args:
            max_depth: Maximum directory depth to show
            
        Returns:
            String representation of project tree
        """
        def build_tree(directory, prefix="", depth=0):
            if depth > max_depth:
                return []
            
            lines = []
            try:
                items = sorted(directory.iterdir(), key=lambda x: (not x.is_dir(), x.name))
                items = [i for i in items if not self._should_ignore(i)]
                
                for i, item in enumerate(items):
                    is_last = i == len(items) - 1
                    current_prefix = "└── " if is_last else "├── "
                    lines.append(prefix + current_prefix + item.name)
                    
                    if item.is_dir() and depth < max_depth:
                        extension_prefix = "    " if is_last else "│   "
                        lines.extend(build_tree(item, prefix + extension_prefix, depth + 1))
            except PermissionError:
                pass
            
            return lines
        
        tree_lines = [str(self.working_dir.name) + "/"]
        tree_lines.extend(build_tree(self.working_dir))
        return "\n".join(tree_lines)