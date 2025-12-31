# Enterprise Insights & Best Practices 🏢

Based on analysis of successful multi-agent systems and enterprise builds, this document captures key strategies for maintaining specific robustness standards.

## 1. System Architecture
- **Agent Specialization**: Use narrow experts (Crawler, Scorer, Validator) rather than generalists.
- **Orchestration**: Central manager delegate tasks; use checks to prevent loops.
- **State Management**: Using local JSON/SQLite logs to ensure resume consistency.

## 2. Robustness Improvements (Applied)
### Configuration
- **Timeouts**: Increased to 120s to handle heavy enterprise sites (Workday, Oracle).
- **Stealth Mode**: default `use_existing_chrome=True` to bypass 2FA/Captchas.

### Extraction Heuristics
- **Form Filling**: `_auto_fill_search_form` heuristically fills "Keyword" and "Location" inputs.
- **Filtering**: `_apply_filters` attempts to toggle "Remote" checkboxes before scraping.
- **Structured Extraction**: Regex-first approach for LinkedIn/Naukri (10x speedup).

### Query Generation
- **Sanitization**: Strict domain blocks (Amazon, Facebook parent sites) to avoid landing on consumer pages.
- **Fallbacks**: Deterministic templates (e.g., `site:.io inurl:careers`) used if LLM returns bad JSON.

## 3. Common Troubleshooting
| Issue | Fix |
|-------|-----|
| **Zero Queries** | Fallback templates automatically trigger. |
| **Blocking** | Use "Stealth Mode" (Port 9222). |
| **Loops** | `PageValidator` and max navigation steps (10) prevent cycles. |
| **Slow LLM** | Use `deepseek-r1:1.5b` for navigation decisions. |

## 4. Future Scalability
- **Redis**: For shared state across multiple agent instances.
- **Docker**: Containerize for cloud deployment.
- **Proxies**: Rotate residential proxies for high-volume scanning.
