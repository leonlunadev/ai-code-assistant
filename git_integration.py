"""
Git integration for version control operations
"""
import subprocess
from pathlib import Path

class GitIntegration:
    """Git operations wrapper"""
    
    def __init__(self, repo_path=None):
        """
        Initialize git integration
        
        Args:
            repo_path: Path to git repository root
        """
        self.repo_path = Path(repo_path) if repo_path else Path.cwd()
        self._check_git_repo()
    
    def _check_git_repo(self):
        """Check if current directory is a git repo"""
        try:
            result = subprocess.run(
                ['git', 'rev-parse', '--git-dir'],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            self.is_git_repo = result.returncode == 0
        except:
            self.is_git_repo = False
    
    def _run_git(self, *args):
        """Run a git command"""
        try:
            result = subprocess.run(
                ['git'] + list(args),
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            return {
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode,
                'success': result.returncode == 0
            }
        except Exception as e:
            return {
                'stdout': '',
                'stderr': str(e),
                'returncode': -1,
                'success': False
            }
    
    def status(self):
        """Get git status"""
        if not self.is_git_repo:
            return {'success': False, 'stderr': 'Not a git repository'}
        
        return self._run_git('status', '--short')
    
    def diff(self, filepath=None):
        """
        Get git diff
        
        Args:
            filepath: Specific file to diff, or None for all changes
        """
        if not self.is_git_repo:
            return {'success': False, 'stderr': 'Not a git repository'}
        
        if filepath:
            return self._run_git('diff', filepath)
        return self._run_git('diff')
    
    def add(self, files):
        """
        Stage files for commit
        
        Args:
            files: List of file paths or single file path
        """
        if not self.is_git_repo:
            return {'success': False, 'stderr': 'Not a git repository'}
        
        if isinstance(files, str):
            files = [files]
        
        return self._run_git('add', *files)
    
    def commit(self, message):
        """
        Create a commit
        
        Args:
            message: Commit message
        """
        if not self.is_git_repo:
            return {'success': False, 'stderr': 'Not a git repository'}
        
        return self._run_git('commit', '-m', message)
    
    def log(self, num_commits=10):
        """
        Get recent commit history
        
        Args:
            num_commits: Number of recent commits to show
        """
        if not self.is_git_repo:
            return {'success': False, 'stderr': 'Not a git repository'}
        
        return self._run_git('log', f'-{num_commits}', '--oneline')
    
    def branch(self):
        """Get current branch name"""
        if not self.is_git_repo:
            return {'success': False, 'stderr': 'Not a git repository'}
        
        return self._run_git('branch', '--show-current')
    
    def changed_files(self):
        """
        Get list of changed files
        
        Returns:
            List of changed file paths
        """
        if not self.is_git_repo:
            return []
        
        result = self._run_git('diff', '--name-only')
        if result['success']:
            return [f.strip() for f in result['stdout'].split('\n') if f.strip()]
        return []
    
    def staged_files(self):
        """
        Get list of staged files
        
        Returns:
            List of staged file paths
        """
        if not self.is_git_repo:
            return []
        
        result = self._run_git('diff', '--name-only', '--cached')
        if result['success']:
            return [f.strip() for f in result['stdout'].split('\n') if f.strip()]
        return []
    
    def create_commit_message(self, files=None):
        """
        Generate a commit message suggestion based on changes
        
        Args:
            files: Specific files to analyze, or None for all staged files
            
        Returns:
            Suggested commit message
        """
        if not self.is_git_repo:
            return "Not a git repository"
        
        # Get diff of changes
        if files:
            diff_result = self._run_git('diff', '--cached', *files)
        else:
            diff_result = self._run_git('diff', '--cached')
        
        if not diff_result['success'] or not diff_result['stdout']:
            return "No changes staged for commit"
        
        # Simple heuristic-based message generation
        diff_text = diff_result['stdout']
        changed_files = self.staged_files()
        
        if not changed_files:
            return "No changes staged"
        
        # Count additions and deletions
        additions = diff_text.count('\n+') - diff_text.count('\n+++')
        deletions = diff_text.count('\n-') - diff_text.count('\n---')
        
        # Generate simple message
        if len(changed_files) == 1:
            file_name = Path(changed_files[0]).name
            return f"Update {file_name}"
        else:
            return f"Update {len(changed_files)} files (+{additions} -{deletions})"