import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.getcwd())

print("🔍 Checking imports...")

try:
    print("- Importing OrchestratorAgent...")
    from agents.orchestrator import OrchestratorAgent
    print("  ✓ OrchestratorAgent imported")
    
    print("- Importing ScoringAgent...")
    from agents.scoring_agent import ScoringAgent
    print("  ✓ ScoringAgent imported")
    
    print("- Importing StructuredExtractor...")
    from agents.structured_extractor import StructuredExtractor
    print("  ✓ StructuredExtractor imported")

    print("- Importing PageValidator...")
    from agents.page_validator import PageValidator
    print("  ✓ PageValidator imported")
    
    print("- Importing BrowserAgentAsync...")
    from agent.browser_agent_async import BrowserAgentAsync
    print("  ✓ BrowserAgentAsync imported")

    print("- Importing DiscoveryAgent...")
    from agents.discovery_agent import DiscoveryAgent
    print("  ✓ DiscoveryAgent imported")

    print("\n✅ All core components imported successfully!")

except Exception as e:
    print(f"\n❌ Import Error: {e}")
    sys.exit(1)
