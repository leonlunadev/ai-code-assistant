# AI Code Assistant

A local AI coding assistant powered by Ollama and DeepSeek Coder.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Make sure Ollama is running** with DeepSeek Coder model installed

## Usage

Run the assistant:
```bash
python main.py
```

### Commands

- **Chat normally** - Just type your question or request
- `/file <path>` - Add a file to context for the assistant to reference
- `/context` - Show which files are currently in context
- `/clear` - Clear all context and conversation history
- `/edit <path>` - Edit a file with AI assistance (shows diff, asks for confirmation)
- `/backups` - List all backup files
- `/apply` - Apply last suggested file changes
- `/run <command>` - Run a shell command
- `/test` - Run tests (auto-detects test framework)
- `/lint` - Run linter (auto-detects linter)
- `/git <command>` - Git operations (status, diff, add, commit, log, branch)
- `/find <pattern>` - Find files matching pattern
- `/tree` - Show project structure
- `/exit` or `/quit` - Exit the assistant

### Examples

**Basic chat:**
```
You: How do I read a file in Python?
```

**With file context:**
```
You: /file auth.py
You: Add error handling to the login function
```

**Edit a file directly:**
```
You: /edit auth.py
What changes do you want to make? Add input validation
[Shows diff, asks for confirmation]
Apply these changes? (y/n): y
✓ Changes applied
```

**Run tests:**
```
You: /test
Running tests...
✓ Tests passed
```

**Git workflow:**
```
You: /git status
M  auth.py
M  utils.py

You: /git add auth.py utils.py
You: /git commit
Suggested message: Update 2 files (+15 -3)
Commit message: Add input validation to auth module
✓ Committed
```

**Find files:**
```
You: /find test_*.py
Found 5 file(s):
  - tests/test_auth.py
  - tests/test_utils.py
  ...
```

**Run custom commands:**
```
You: /run python manage.py migrate
Running: python manage.py migrate
...
✓ Exit code: 0
```

## Features

**Phase 1 (✅ Complete):**
- ✅ Chat with local model about code
- ✅ Add files to context
- ✅ Streaming responses
- ✅ Conversation history

**Phase 2 (✅ Complete):**
- ✅ Edit files with AI assistance
- ✅ Show diffs before applying changes
- ✅ Automatic backups before editing
- ✅ Apply suggested file changes
- ✅ List and manage backups

**Phase 3 (✅ Complete):**
- ✅ Run shell commands
- ✅ Run tests (auto-detects framework)
- ✅ Run linter (auto-detects config)
- ✅ Git integration (status, diff, commit, etc.)
- ✅ Smart file finding
- ✅ Project structure visualization

**Future enhancements:**
- ⬜ Auto-select relevant files based on query
- ⬜ Interactive refactoring workflows
- ⬜ Code formatting integration
- ⬜ Multi-project support

## Project Structure

```
ai-code-assistant/
├── main.py              # CLI entry point
├── ollama_client.py     # Ollama API wrapper
├── context.py           # File context management
├── file_manager.py      # File operations and backups
├── code_parser.py       # Parse code blocks from responses
├── command_executor.py  # Run shell commands
├── git_integration.py   # Git operations
├── smart_context.py     # Smart file finding and context
└── requirements.txt     # Dependencies
```