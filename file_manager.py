"""
File manager for reading, writing, and managing code files
"""
import os
import shutil
from pathlib import Path
from datetime import datetime
import difflib

class FileManager:
    """Manages file operations including reading, writing, and backups"""
    
    def __init__(self, backup_dir=".ai-assistant-backups"):
        """
        Initialize file manager
        
        Args:
            backup_dir: Directory to store backups (relative to working dir)
        """
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
    
    def read_file(self, filepath):
        """
        Read file content
        
        Args:
            filepath: Path to file
            
        Returns:
            File content as string
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            with open(path, 'r', encoding='latin-1') as f:
                return f.read()
    
    def write_file(self, filepath, content):
        """
        Write content to file
        
        Args:
            filepath: Path to file
            content: Content to write
        """
        path = Path(filepath)
        
        # Create parent directories if they don't exist
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def backup_file(self, filepath):
        """
        Create a backup of a file
        
        Args:
            filepath: Path to file to backup
            
        Returns:
            Path to backup file
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Cannot backup non-existent file: {filepath}")
        
        # Create backup filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{path.stem}_{timestamp}{path.suffix}"
        backup_path = self.backup_dir / backup_name
        
        # Copy file to backup
        shutil.copy2(path, backup_path)
        
        return backup_path
    
    def show_diff(self, filepath, new_content):
        """
        Show diff between current file and new content
        
        Args:
            filepath: Path to file
            new_content: New content to compare
            
        Returns:
            Diff string
        """
        try:
            old_content = self.read_file(filepath)
        except FileNotFoundError:
            old_content = ""
        
        old_lines = old_content.splitlines(keepends=True)
        new_lines = new_content.splitlines(keepends=True)
        
        diff = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{filepath}",
            tofile=f"b/{filepath}",
            lineterm=""
        )
        
        return ''.join(diff)
    
    def apply_changes(self, filepath, new_content, backup=True):
        """
        Apply changes to a file
        
        Args:
            filepath: Path to file
            new_content: New content to write
            backup: Whether to create backup first
            
        Returns:
            Path to backup file if created, None otherwise
        """
        backup_path = None
        
        # Backup if file exists and backup is requested
        if backup and Path(filepath).exists():
            backup_path = self.backup_file(filepath)
        
        # Write new content
        self.write_file(filepath, new_content)
        
        return backup_path
    
    def list_backups(self):
        """List all backup files"""
        if not self.backup_dir.exists():
            return []
        
        backups = []
        for backup in self.backup_dir.iterdir():
            if backup.is_file():
                backups.append({
                    'name': backup.name,
                    'path': str(backup),
                    'size': backup.stat().st_size,
                    'modified': datetime.fromtimestamp(backup.stat().st_mtime)
                })
        
        return sorted(backups, key=lambda x: x['modified'], reverse=True)
    
    def restore_backup(self, backup_path, target_path):
        """
        Restore a file from backup
        
        Args:
            backup_path: Path to backup file
            target_path: Path to restore to
        """
        backup = Path(backup_path)
        if not backup.exists():
            raise FileNotFoundError(f"Backup not found: {backup_path}")
        
        shutil.copy2(backup, target_path)