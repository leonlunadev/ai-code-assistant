#!/usr/bin/env python3
"""
AI Code Assistant - Local coding assistant using Ollama
"""
import sys
import os
from pathlib import Path
from ollama_client import OllamaClient
from context import ContextManager
from file_manager import FileManager
from code_parser import CodeParser
from command_executor import CommandExecutor
from git_integration import GitIntegration
from smart_context import SmartContext

def print_header():
    """Print welcome header"""
    print("=" * 60)
    print("AI Code Assistant - Phase 3 - Powered by Local LLM")
    print("=" * 60)
    print("Commands:")
    print("  /exit or /quit   - Exit the assistant")
    print("  /file <path>     - Add a file to context")
    print("  /clear           - Clear context")
    print("  /context         - Show current context")
    print("  /edit <path>     - Edit a file (shows diff, asks confirmation)")
    print("  /backups         - List all backup files")
    print("  /apply           - Apply last suggested changes")
    print("  /run <command>   - Run a shell command")
    print("  /test            - Run tests")
    print("  /lint            - Run linter")
    print("  /git <command>   - Git operations (status, diff, commit, etc.)")
    print("  /find <pattern>  - Find files matching pattern")
    print("  /tree            - Show project structure")
    print("=" * 60)
    print()

def main():
    """Main CLI loop"""
    # Initialize components
    client = OllamaClient(model="deepseek-coder:6.7b")
    context_manager = ContextManager()
    file_manager = FileManager()
    code_parser = CodeParser()
    command_executor = CommandExecutor()
    git_integration = GitIntegration()
    smart_context = SmartContext()
    conversation_history = []
    last_suggested_changes = []  # Store suggested file changes
    
    print_header()
    
    # Get current working directory
    cwd = Path.cwd()
    print(f"Working directory: {cwd}\n")
    
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() in ['/exit', '/quit']:
                print("Goodbye!")
                break
            
            elif user_input.startswith('/file '):
                # Add file to context
                filepath = user_input[6:].strip()
                try:
                    context_manager.add_file(filepath)
                    print(f"✓ Added {filepath} to context\n")
                except Exception as e:
                    print(f"✗ Error reading file: {e}\n")
                continue
            
            elif user_input == '/clear':
                # Clear context
                context_manager.clear()
                conversation_history = []
                last_suggested_changes = []
                print("✓ Context and history cleared\n")
                continue
            
            elif user_input == '/context':
                # Show current context
                files = context_manager.get_files()
                if files:
                    print("Current context files:")
                    for f in files:
                        print(f"  - {f}")
                else:
                    print("No files in context")
                print()
                continue
            
            elif user_input.startswith('/edit '):
                # Edit a file with AI assistance
                filepath = user_input[6:].strip()
                try:
                    # Add file to context if not already there
                    if filepath not in context_manager.get_files():
                        context_manager.add_file(filepath)
                    
                    # Get edit instructions
                    print(f"Editing {filepath}")
                    edit_prompt = input("What changes do you want to make? ")
                    
                    if not edit_prompt.strip():
                        print("No changes specified\n")
                        continue
                    
                    # Build prompt for model
                    file_content = file_manager.read_file(filepath)
                    full_prompt = f"""I need to edit the file: {filepath}

Current content:
```
{file_content}
```

Changes requested: {edit_prompt}

Please provide the complete updated file content in a code block."""
                    
                    # Get AI response
                    messages = [{"role": "user", "content": full_prompt}]
                    
                    print("\nGenerating changes...\n")
                    response_text = ""
                    for chunk in client.chat("You are an expert coding assistant. Provide complete, working code.", messages):
                        response_text += chunk
                    
                    # Extract code blocks
                    code_blocks = code_parser.extract_code_blocks(response_text)
                    
                    if not code_blocks:
                        print("No code changes found in response\n")
                        continue
                    
                    # Use the first (or largest) code block
                    new_content = max(code_blocks, key=lambda x: len(x['code']))['code']
                    
                    # Show diff
                    print("\n" + "="*60)
                    print("PROPOSED CHANGES:")
                    print("="*60)
                    diff = file_manager.show_diff(filepath, new_content)
                    if diff:
                        print(diff)
                    else:
                        print("No differences found")
                    print("="*60 + "\n")
                    
                    # Ask for confirmation
                    confirm = input("Apply these changes? (y/n): ").strip().lower()
                    
                    if confirm == 'y':
                        backup_path = file_manager.apply_changes(filepath, new_content, backup=True)
                        print(f"✓ Changes applied to {filepath}")
                        if backup_path:
                            print(f"✓ Backup saved to {backup_path}")
                        print()
                    else:
                        print("Changes discarded\n")
                    
                except Exception as e:
                    print(f"✗ Error editing file: {e}\n")
                continue
            
            elif user_input == '/backups':
                # List backups
                backups = file_manager.list_backups()
                if backups:
                    print("Available backups:")
                    for backup in backups:
                        print(f"  - {backup['name']} ({backup['size']} bytes, {backup['modified']})")
                else:
                    print("No backups found")
                print()
                continue
            
            elif user_input == '/apply':
                # Apply last suggested changes
                if not last_suggested_changes:
                    print("No pending changes to apply\n")
                    continue
                
                print(f"Applying {len(last_suggested_changes)} change(s)...\n")
                for change in last_suggested_changes:
                    try:
                        filepath = change['filepath']
                        new_content = change['code']
                        
                        # Show diff
                        print(f"\nFile: {filepath}")
                        print("-" * 40)
                        diff = file_manager.show_diff(filepath, new_content)
                        if diff:
                            print(diff[:500])  # Show first 500 chars
                        
                        confirm = input(f"\nApply changes to {filepath}? (y/n): ").strip().lower()
                        if confirm == 'y':
                            backup_path = file_manager.apply_changes(filepath, new_content, backup=True)
                            print(f"✓ Applied to {filepath}")
                            if backup_path:
                                print(f"✓ Backup: {backup_path}")
                        else:
                            print(f"✗ Skipped {filepath}")
                    except Exception as e:
                        print(f"✗ Error applying to {filepath}: {e}")
                
                last_suggested_changes = []
                print()
                continue
            
            elif user_input.startswith('/run '):
                # Run a shell command
                command = user_input[5:].strip()
                print(f"Running: {command}\n")
                result = command_executor.run(command)
                
                if result['stdout']:
                    print("Output:")
                    print(result['stdout'])
                if result['stderr']:
                    print("Errors:")
                    print(result['stderr'])
                
                status = "✓" if result['success'] else "✗"
                print(f"\n{status} Exit code: {result['returncode']}\n")
                continue
            
            elif user_input == '/test':
                # Run tests
                print("Running tests...\n")
                result = command_executor.run_tests()
                
                if result['stdout']:
                    print(result['stdout'])
                if result['stderr']:
                    print(result['stderr'])
                
                status = "✓ Tests passed" if result['success'] else "✗ Tests failed"
                print(f"\n{status}\n")
                continue
            
            elif user_input == '/lint':
                # Run linter
                print("Running linter...\n")
                result = command_executor.lint()
                
                if result['stdout']:
                    print(result['stdout'])
                if result['stderr']:
                    print(result['stderr'])
                
                status = "✓ Linting passed" if result['success'] else "✗ Linting issues found"
                print(f"\n{status}\n")
                continue
            
            elif user_input.startswith('/git '):
                # Git operations
                git_command = user_input[5:].strip().split()
                if not git_command:
                    print("Usage: /git <command> [args]\n")
                    continue
                
                cmd = git_command[0]
                args = git_command[1:] if len(git_command) > 1 else []
                
                if cmd == 'status':
                    result = git_integration.status()
                elif cmd == 'diff':
                    result = git_integration.diff(args[0] if args else None)
                elif cmd == 'add':
                    if not args:
                        print("Usage: /git add <file>\n")
                        continue
                    result = git_integration.add(args)
                elif cmd == 'commit':
                    if not args:
                        # Generate commit message
                        msg = git_integration.create_commit_message()
                        print(f"Suggested message: {msg}")
                        msg = input("Commit message (or press Enter to use suggestion): ").strip()
                        if not msg:
                            msg = git_integration.create_commit_message()
                    else:
                        msg = ' '.join(args)
                    result = git_integration.commit(msg)
                elif cmd == 'log':
                    result = git_integration.log()
                elif cmd == 'branch':
                    result = git_integration.branch()
                else:
                    print(f"Unknown git command: {cmd}\n")
                    print("Available: status, diff, add, commit, log, branch\n")
                    continue
                
                if result['stdout']:
                    print(result['stdout'])
                if result['stderr'] and not result['success']:
                    print(f"Error: {result['stderr']}")
                print()
                continue
            
            elif user_input.startswith('/find '):
                # Find files matching pattern
                pattern = user_input[6:].strip()
                print(f"Finding files matching: {pattern}\n")
                
                files = smart_context.find_files_by_name(pattern)
                if files:
                    print(f"Found {len(files)} file(s):")
                    for f in files[:20]:  # Show max 20
                        print(f"  - {f}")
                    if len(files) > 20:
                        print(f"  ... and {len(files) - 20} more")
                else:
                    print("No files found")
                print()
                continue
            
            elif user_input == '/tree':
                # Show project structure
                print("Project structure:\n")
                tree = smart_context.get_project_structure()
                print(tree)
                print()
                continue
            
            # Build prompt with context
            context_text = context_manager.get_context_text()
            
            # Create system prompt
            system_prompt = """You are an expert coding assistant. You help developers with:
- Writing and reviewing code
- Debugging issues
- Explaining code concepts
- Suggesting improvements

When files are provided in context, reference them in your responses.
When suggesting code changes, provide complete, working code in markdown code blocks.
Be concise but thorough."""
            
            # Add context to prompt if available
            full_prompt = user_input
            if context_text:
                full_prompt = f"""Context files:
{context_text}

User request: {user_input}"""
            
            # Add to conversation history
            conversation_history.append({
                "role": "user",
                "content": full_prompt
            })
            
            print("\nAssistant: ", end="", flush=True)
            
            # Get response from model (streaming)
            response_text = ""
            for chunk in client.chat(system_prompt, conversation_history):
                print(chunk, end="", flush=True)
                response_text += chunk
            
            print("\n")
            
            # Add assistant response to history
            conversation_history.append({
                "role": "assistant",
                "content": response_text
            })
            
            # Check for file operations in response
            file_ops = code_parser.extract_file_operations(response_text)
            if file_ops:
                last_suggested_changes = file_ops
                print(f"💡 Detected {len(file_ops)} file change(s). Use /apply to apply them.\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}\n")

if __name__ == "__main__":
    main()