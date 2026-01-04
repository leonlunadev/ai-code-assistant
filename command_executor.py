"""
Command executor for running shell commands and capturing output
"""
import subprocess
import shlex
from pathlib import Path

class CommandExecutor:
    """Execute shell commands safely and capture output"""
    
    def __init__(self, working_dir=None, timeout=300):
        """
        Initialize command executor
        
        Args:
            working_dir: Directory to run commands in
            timeout: Command timeout in seconds (default 5 minutes)
        """
        self.working_dir = Path(working_dir) if working_dir else Path.cwd()
        self.timeout = timeout
        self.last_output = None
        self.last_error = None
        self.last_returncode = None
    
    def run(self, command, shell=True, capture_output=True):
        """
        Run a shell command
        
        Args:
            command: Command string to execute
            shell: Whether to run through shell
            capture_output: Whether to capture stdout/stderr
            
        Returns:
            Dict with 'stdout', 'stderr', 'returncode', 'success'
        """
        try:
            if shell:
                result = subprocess.run(
                    command,
                    shell=True,
                    cwd=self.working_dir,
                    capture_output=capture_output,
                    text=True,
                    timeout=self.timeout
                )
            else:
                args = shlex.split(command)
                result = subprocess.run(
                    args,
                    cwd=self.working_dir,
                    capture_output=capture_output,
                    text=True,
                    timeout=self.timeout
                )
            
            self.last_output = result.stdout
            self.last_error = result.stderr
            self.last_returncode = result.returncode
            
            return {
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode,
                'success': result.returncode == 0
            }
            
        except subprocess.TimeoutExpired:
            return {
                'stdout': '',
                'stderr': f'Command timed out after {self.timeout} seconds',
                'returncode': -1,
                'success': False
            }
        except Exception as e:
            return {
                'stdout': '',
                'stderr': str(e),
                'returncode': -1,
                'success': False
            }
    
    def run_tests(self, test_command=None):
        """
        Run tests - auto-detects test framework if not specified
        
        Args:
            test_command: Specific test command, or None to auto-detect
            
        Returns:
            Test results dict
        """
        if test_command:
            return self.run(test_command)
        
        # Auto-detect test framework
        if (self.working_dir / "pytest.ini").exists() or \
           (self.working_dir / "setup.py").exists():
            return self.run("pytest -v")
        elif (self.working_dir / "package.json").exists():
            return self.run("npm test")
        elif (self.working_dir / "Cargo.toml").exists():
            return self.run("cargo test")
        elif (self.working_dir / "go.mod").exists():
            return self.run("go test ./...")
        else:
            return {
                'stdout': '',
                'stderr': 'Could not auto-detect test framework',
                'returncode': -1,
                'success': False
            }
    
    def lint(self, files=None):
        """
        Run linter - auto-detects based on project
        
        Args:
            files: Specific files to lint, or None for all
            
        Returns:
            Lint results dict
        """
        file_arg = ' '.join(files) if files else '.'
        
        # Try common Python linters
        if (self.working_dir / ".pylintrc").exists():
            return self.run(f"pylint {file_arg}")
        elif (self.working_dir / ".flake8").exists():
            return self.run(f"flake8 {file_arg}")
        
        # Try common JS linters
        if (self.working_dir / ".eslintrc.js").exists() or \
           (self.working_dir / ".eslintrc.json").exists():
            return self.run(f"eslint {file_arg}")
        
        return {
            'stdout': '',
            'stderr': 'No linter configuration found',
            'returncode': -1,
            'success': False
        }
    
    def format_code(self, files=None):
        """
        Format code - auto-detects formatter
        
        Args:
            files: Specific files to format, or None for all
            
        Returns:
            Format results dict
        """
        file_arg = ' '.join(files) if files else '.'
        
        # Python formatters
        if (self.working_dir / ".black").exists() or \
           any((self.working_dir / f).suffix == '.py' for f in self.working_dir.glob('**/*')):
            result = self.run(f"black {file_arg}")
            if result['success']:
                return result
        
        # JavaScript formatters
        if (self.working_dir / ".prettierrc").exists():
            return self.run(f"prettier --write {file_arg}")
        
        return {
            'stdout': '',
            'stderr': 'No formatter configuration found',
            'returncode': -1,
            'success': False
        }
    
    def get_last_output(self):
        """Get the last command's output"""
        return {
            'stdout': self.last_output,
            'stderr': self.last_error,
            'returncode': self.last_returncode
        }