"""
Ollama API client for interacting with local LLM
"""
import requests
import json

class OllamaClient:
    """Client for Ollama API"""
    
    def __init__(self, model="deepseek-coder:6.7b", base_url="http://localhost:11434"):
        """
        Initialize Ollama client
        
        Args:
            model: Model name to use
            base_url: Ollama API base URL
        """
        self.model = model
        self.base_url = base_url
        self.api_url = f"{base_url}/api/chat"
    
    def chat(self, system_prompt, messages, stream=True):
        """
        Send chat request to Ollama
        
        Args:
            system_prompt: System instructions for the model
            messages: List of message dicts with 'role' and 'content'
            stream: Whether to stream the response
        
        Yields:
            Response chunks (if streaming) or returns full response
        """
        # Build messages with system prompt
        full_messages = [
            {"role": "system", "content": system_prompt}
        ] + messages
        
        payload = {
            "model": self.model,
            "messages": full_messages,
            "stream": stream
        }
        
        try:
            response = requests.post(
                self.api_url,
                json=payload,
                stream=stream,
                timeout=300  # 5 minute timeout
            )
            response.raise_for_status()
            
            if stream:
                # Stream response chunks
                for line in response.iter_lines():
                    if line:
                        try:
                            chunk = json.loads(line)
                            if "message" in chunk:
                                content = chunk["message"].get("content", "")
                                if content:
                                    yield content
                        except json.JSONDecodeError:
                            continue
            else:
                # Return full response
                data = response.json()
                return data["message"]["content"]
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Error communicating with Ollama: {e}")
    
    def check_connection(self):
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False