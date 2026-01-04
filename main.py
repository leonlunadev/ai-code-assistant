#!/usr/bin/env python3
"""
AI Code Assistant - Local coding assistant using Ollama
"""
import sys
import os
from pathlib import Path
from ollama_client import OllamaClient
from context import ContextManager

def print_header():
    """Print welcome header"""
    print("=" * 60)
    print("AI Code Assistant - Powered by Local LLM")
    print("=" * 60)
    print("Commands:")
    print("  /exit or /quit - Exit the assistant")
    print("  /file <path>   - Add a file to context")
    print("  /clear         - Clear context")
    print("  /context       - Show current context")
    print("=" * 60)
    print()

def main():
    """Main CLI loop"""
    # Initialize components
    client = OllamaClient(model="deepseek-coder:6.7b")
    context_manager = ContextManager()
    conversation_history = []
    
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
            
            # Build prompt with context
            context_text = context_manager.get_context_text()
            
            # Create system prompt
            system_prompt = """You are an expert coding assistant. You help developers with:
- Writing and reviewing code
- Debugging issues
- Explaining code concepts
- Suggesting improvements

When files are provided in context, reference them in your responses.
Be concise but thorough. Provide code examples when helpful."""
            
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
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}\n")

if __name__ == "__main__":
    main()