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

**Multiple files:**
```
You: /file models/user.py
You: /file api/routes.py
You: How can I refactor the user authentication to be more secure?
```

## Features

**Phase 1 (Current - MVP):**
- ✅ Chat with local model about code
- ✅ Add files to context
- ✅ Streaming responses
- ✅ Conversation history

**Phase 2 (Coming next):**
- ⬜ Edit files based on suggestions
- ⬜ Apply diffs
- ⬜ Better context management

**Phase 3 (Future):**
- ⬜ Run commands (tests, linting)
- ⬜ Smart file selection
- ⬜ Undo/rollback

## Project Structure

```
ai-code-assistant/
├── main.py              # CLI entry point
├── ollama_client.py     # Ollama API wrapper
├── context.py           # File context management
└── requirements.txt     # Dependencies
```