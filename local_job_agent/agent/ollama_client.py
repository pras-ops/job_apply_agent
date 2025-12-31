"""
Ollama LLM Client for local model interactions
"""
import json
import requests
from typing import Dict, Any, Optional, List
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage


class OllamaClient:
    """
    Client for interacting with Ollama models locally
    """
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3.2:3b"):
        """
        Initialize Ollama client
        
        Args:
            base_url: Base URL for Ollama API
            model: Default model to use
        """
        self.base_url = base_url
        self.default_model = model
        self._clients: Dict[str, ChatOllama] = {}
    
    def get_client(self, model: str) -> ChatOllama:
        """
        Get or create a client for a specific model
        
        Args:
            model: Model name
            
        Returns:
            ChatOllama client instance
        """
        if model not in self._clients:
            self._clients[model] = ChatOllama(
                model=model,
                base_url=self.base_url,
                temperature=0.1,  # Lower temperature for more consistent JSON
                timeout=60.0  # Increased timeout for slow models
            )
        return self._clients[model]
    
    def invoke(self, prompt: str, model: Optional[str] = None, system_prompt: Optional[str] = None, verbose: bool = False) -> str:
        """
        Invoke the LLM with a prompt
        
        Args:
            prompt: User prompt
            model: Model to use (defaults to default_model)
            system_prompt: Optional system prompt
            verbose: Whether to print progress logs
            
        Returns:
            LLM response as string
        """
        import time
        
        model = model or self.default_model
        
        if verbose:
            print(f"      🔄 Initializing LLM client for model: {model}")
        
        client = self.get_client(model)
        
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=prompt))
        
        if verbose:
            prompt_length = len(prompt)
            print(f"      📤 Sending prompt to LLM ({prompt_length} characters)...")
            print(f"      ⏳ Waiting for response (this may take 10-60 seconds)...")
            start_time = time.time()
        
        try:
            response = client.invoke(messages)
            
            if verbose:
                elapsed = time.time() - start_time
                response_length = len(response.content) if hasattr(response, 'content') else 0
                print(f"      ✓ LLM response received in {elapsed:.1f}s ({response_length} characters)")
            
            return response.content
        except Exception as e:
            if verbose:
                elapsed = time.time() - start_time if 'start_time' in locals() else 0
                print(f"      ✗ LLM call failed after {elapsed:.1f}s: {str(e)[:100]}")
            raise
    
    def invoke_json(self, prompt: str, model: Optional[str] = None, system_prompt: Optional[str] = None, verbose: bool = False) -> Dict[str, Any]:
        """
        Invoke the LLM and parse JSON response
        
        Args:
            prompt: User prompt
            model: Model to use
            system_prompt: Optional system prompt
            verbose: Whether to print progress logs
            
        Returns:
            Parsed JSON response
        """
        import time
        
        if verbose:
            print(f"      🔄 Calling LLM for JSON response...")
            parse_start = time.time()
        
        response = self.invoke(prompt, model, system_prompt, verbose=verbose)
        
        if verbose:
            print(f"      📝 Parsing JSON from response...")
        
        # Try to extract JSON from response
        try:
            # Look for JSON in code blocks
            if "```json" in response:
                json_start = response.find("```json") + 7
                json_end = response.find("```", json_start)
                response = response[json_start:json_end].strip()
                if verbose:
                    print(f"      ✓ Found JSON in code block")
            elif "```" in response:
                json_start = response.find("```") + 3
                json_end = response.find("```", json_start)
                response = response[json_start:json_end].strip()
                if verbose:
                    print(f"      ✓ Found JSON in code block")
            
            parsed = json.loads(response)
            
            if verbose:
                parse_time = time.time() - parse_start
                print(f"      ✓ JSON parsed successfully in {parse_time:.2f}s")
            
            return parsed
        except json.JSONDecodeError as e:
            if verbose:
                print(f"      ⚠️  JSON parsing failed, trying to extract JSON object...")
            
            # If JSON parsing fails, try to find JSON object in the response
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                try:
                    parsed = json.loads(response[start:end])
                    if verbose:
                        print(f"      ✓ JSON extracted from response text")
                    return parsed
                except:
                    pass
            
            # Try to repair JSON
            if verbose:
                print(f"      🔧 Attempting to repair JSON...")
            try:
                repaired = self._repair_json(response)
                # Find start/end again in repaired string
                start = repaired.find("{")
                end = repaired.rfind("}") + 1
                if start >= 0:
                    repaired = repaired[start:end]
                    
                parsed = json.loads(repaired)
                if verbose:
                    print(f"      ✓ JSON repaired and parsed successfully")
                return parsed
            except:
                pass
            
            if verbose:
                print(f"      ✗ Could not parse JSON: {str(e)[:100]}")
                print(f"      Response preview: {response[:200]}...")
            
            raise ValueError(f"Could not parse JSON from response: {str(e)[:100]}")

    def _repair_json(self, json_str: str) -> str:
        """
        Attempt to repair common JSON errors (Think tags, unquoted keys, trailing garbage)
        """
        import re
        
        # Remove any Deepseek <think> blocks
        if "<think>" in json_str:
            json_str = re.sub(r'<think>.*?</think>', '', json_str, flags=re.DOTALL).strip()

        # Remove any Markdown code block indicators
        json_str = json_str.replace("```json", "").replace("```", "").strip()
        
        # Replace python boolean/None with JSON equivalents
        json_str = json_str.replace("True", "true").replace("False", "false").replace("None", "null")
        
        # Fix missing commas between elements or keys
        json_str = re.sub(r'("|\d|true|false|null|\]|\})\s*\n?\s*("|\d|true|false|null|\[|\{)', r'\1,\2', json_str)
        
        # Fix trailing commas before closing braces/brackets
        json_str = re.sub(r',(\s*?[}\]])', r'\1', json_str)
        
        # Heuristic: If there's trailing garbage after the last }, truncate it
        last_brace = json_str.rfind("}")
        if last_brace != -1 and last_brace < len(json_str) - 1:
            # Check if there's any non-whitespace garbage
            trailing = json_str[last_brace+1:].strip()
            if trailing:
                json_str = json_str[:last_brace+1]

        return json_str

    def list_models(self) -> List[str]:
        """
        List available Ollama models
        
        Returns:
            List of model names
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
            return []
        except Exception as e:
            raise ConnectionError(f"Could not connect to Ollama at {self.base_url}: {e}")

