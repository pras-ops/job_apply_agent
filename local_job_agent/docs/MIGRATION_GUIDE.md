# Migration Guide: Single-Agent to Multi-Agent

## What Changed?

The project has been reorganized from a single monolithic agent into a **multi-agent autonomous system**.

## Key Changes

### 1. New Directory Structure

```
local_job_agent/
├── agents/              # NEW: Multi-agent system
│   ├── __init__.py
│   ├── orchestrator.py  # Main coordinator
│   ├── search_agent.py   # URL discovery
│   ├── filter_agent.py   # URL/page filtering
│   ├── extract_agent.py  # Job extraction
│   ├── match_agent.py    # Resume matching
│   ├── apply_agent.py    # Application automation
│   └── memory_agent.py   # Logging & memory
├── agent/               # Existing: Core components
│   ├── ollama_client.py
│   ├── browser_agent.py
│   └── ...
├── main.py              # Original single-agent version
└── main_agentic.py      # NEW: Multi-agent version
```

### 2. New Entry Point

**Before**:
```bash
python main.py
```

**After** (recommended):
```bash
python main_agentic.py
```

**Or** (original still works):
```bash
python main.py
```

### 3. Agent Responsibilities

Each agent now has a clear, focused responsibility:

| Agent | Responsibility | Old Location |
|-------|---------------|--------------|
| Search Agent | Discover URLs | `main.py` (search logic) |
| Filter Agent | Filter URLs/pages | `main.py` (filtering logic) |
| Extract Agent | Extract jobs | `main.py` (extraction logic) |
| Match Agent | Match jobs | `main.py` (matching logic) |
| Apply Agent | Apply to jobs | `main.py` (application logic) |
| Memory Agent | Log & remember | `main.py` (logging logic) |

### 4. Configuration

**No changes needed!** The same `config.json` works for both versions.

### 5. Benefits

✅ **Modular**: Each agent can be modified independently  
✅ **Testable**: Test each agent separately  
✅ **Scalable**: Easy to add new agents  
✅ **Maintainable**: Clear separation of concerns  
✅ **Autonomous**: Agents make decisions independently  

## Migration Steps

1. **No code changes needed** - existing code still works
2. **Try new version**: Run `python main_agentic.py`
3. **Compare results**: Both versions produce same output
4. **Choose version**: Use multi-agent for better organization

## Backward Compatibility

✅ Original `main.py` still works  
✅ Same configuration format  
✅ Same output format  
✅ Same logging format  

## When to Use Which Version?

### Use `main_agentic.py` (Multi-Agent) when:
- You want better code organization
- You want to modify specific agents
- You want to test agents independently
- You want to add new agents

### Use `main.py` (Single-Agent) when:
- You prefer simpler structure
- You don't need agent separation
- You're debugging the original flow

## Questions?

See [AGENT_ARCHITECTURE.md](AGENT_ARCHITECTURE.md) for detailed architecture documentation.

