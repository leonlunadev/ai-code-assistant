"""
Parser for extracting code blocks and file changes from model responses
"""
import re

class CodeParser:
    """Parse code blocks and file operations from model responses"""
    
    @staticmethod
    def extract_code_blocks(text):
        """
        Extract code blocks from markdown-style text
        
        Args:
            text: Text containing code blocks
            
        Returns:
            List of dicts with 'language' and 'code' keys
        """
        # Pattern for ```language\ncode\n``` blocks
        pattern = r'```(\w+)?\n(.*?)```'
        matches = re.findall(pattern, text, re.DOTALL)
        
        blocks = []
        for language, code in matches:
            blocks.append({
                'language': language or 'text',
                'code': code.strip()
            })
        
        return blocks
    
    @staticmethod
    def extract_file_operations(text):
        """
        Extract file operation suggestions from model response
        
        Looks for patterns like:
        - "File: path/to/file.py"
        - "Update file: path/to/file.py"
        - "Create file: path/to/file.py"
        
        Args:
            text: Model response text
            
        Returns:
            List of dicts with 'operation', 'filepath', and 'code' keys
        """
        operations = []
        
        # Split into lines for parsing
        lines = text.split('\n')
        
        current_op = None
        current_file = None
        in_code_block = False
        code_lines = []
        
        for line in lines:
            # Check for file operation markers
            file_match = re.match(r'^(File|Update file|Create file|Modify):\s*(.+)$', line, re.IGNORECASE)
            if file_match:
                # Save previous operation if any
                if current_op and current_file and code_lines:
                    operations.append({
                        'operation': current_op,
                        'filepath': current_file,
                        'code': '\n'.join(code_lines).strip()
                    })
                
                # Start new operation
                current_op = file_match.group(1).lower()
                current_file = file_match.group(2).strip()
                code_lines = []
                in_code_block = False
                continue
            
            # Track code blocks
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                continue
            
            # Collect code if we're in a block after a file marker
            if current_file and in_code_block:
                code_lines.append(line)
        
        # Save last operation
        if current_op and current_file and code_lines:
            operations.append({
                'operation': current_op,
                'filepath': current_file,
                'code': '\n'.join(code_lines).strip()
            })
        
        return operations
    
    @staticmethod
    def format_code_block(code, language='python'):
        """
        Format code in a markdown code block
        
        Args:
            code: Code to format
            language: Programming language
            
        Returns:
            Formatted code block string
        """
        return f"```{language}\n{code}\n```"