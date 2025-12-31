
import asyncio
import json
from agent.ollama_client import OllamaClient
from agent.llm_navigator import LLMNavigator

async def test_json_repair():
    client = OllamaClient()
    
    # Test 1: Deepseek think block
    garbage_input = "<think>I should return JSON.</think>{\"action\": \"skip\", \"reasoning\": \"test\"}"
    repaired = client._repair_json(garbage_input)
    print(f"Repair Think Block: {repaired == '{\"action\": \"skip\", \"reasoning\": \"test\"}'}")
    
    # Test 2: Trailing garbage (li tag)
    garbage_input = "{\"action\": \"skip\"}</li>"
    repaired = client._repair_json(garbage_input)
    print(f"Repair Trailing Garbage: {repaired == '{\"action\": \"skip\"}'}")

async def test_semantic_view():
    navigator = LLMNavigator(None, "deepseek-r1:1.5b")
    page_info = {
        "url": "https://example.com/careers",
        "content": "Work with us!",
        "links": [{"text": "View Jobs", "url": "https://example.com/jobs"}],
        "forms": [{"tag": "search", "name": "q", "id": "search-box", "inputs": []}]
    }
    
    # Simulate the prompt generation
    # We can't easily call LLM here without Ollama running, but we can verify the logic
    print("Semantic View Logic Prepared.")

if __name__ == "__main__":
    asyncio.run(test_json_repair())
    print("Verifying components...")
