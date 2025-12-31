# Discovery Agent - Google Dorks Feature

## Overview

The **Discovery Agent** is an optional component that uses Google Dorks (advanced search operators) to find job postings directly on ATS (Applicant Tracking System) platforms. This bypasses job boards and aggregators to find jobs at the source.

## When to Use

Enable hybrid discovery mode when you want to:
- Find jobs on ATS platforms (Greenhouse, Lever, Workday, etc.)
- Discover jobs that might not be in the seed list
- Access direct ATS job pages
- Expand job discovery beyond seed list and job boards

## Configuration

### Enable Hybrid Mode

In `config.json`:

```json
{
  "discovery_mode": "hybrid"
}
```

**Discovery Modes**:
- `"seed_only"` (default): Only uses seed list + LinkedIn/Naukri
- `"hybrid"`: Seed list + LinkedIn/Naukri + Google Dorks

## How It Works

### 1. Query Generation

The Discovery Agent builds Google Dork queries targeting specific ATS domains:

**Example Queries**:
```
site:greenhouse.io OR site:lever.co ("Frontend Developer" OR "Software Engineer") "Remote"
site:myworkdayjobs.com OR site:ashbyhq.com ("Frontend Developer" OR "Software Engineer") "Remote"
```

**Query Structure**:
- `site:domain` - Limits search to specific ATS domains
- `OR` - Combines multiple ATS platforms
- `("Job Title" OR "Job Title")` - Combines multiple job titles
- `"Location"` - Filters by location

### 2. Google Search Execution

1. Navigates to Google search with encoded query
2. Waits for results to load
3. Checks for CAPTCHA (skips if detected)
4. Extracts all links from search results
5. Filters for known ATS domains
6. Removes Google cache/translate links

### 3. URL Extraction

Extracts URLs matching these ATS domains:
- `greenhouse.io`
- `lever.co`
- `workday.com` / `myworkdayjobs.com`
- `ashbyhq.com`
- `breezy.hr`
- `smartrecruiters.com`

### 4. Rate Limiting

- **5 second delay** between searches
- **Limited to 3 queries** per session to avoid bans
- **CAPTCHA detection** - automatically skips if detected

## Supported ATS Platforms

| Platform | Domain | Notes |
|----------|--------|-------|
| Greenhouse | greenhouse.io | Popular ATS platform |
| Lever | lever.co | Modern ATS platform |
| Workday | workday.com, myworkdayjobs.com | Enterprise ATS |
| Ashby | ashbyhq.com | Startup-focused ATS |
| Breezy | breezy.hr | Small business ATS |
| SmartRecruiters | smartrecruiters.com | Enterprise ATS |

## Example Output

```
🕵️  [Discovery Agent] Running Hybrid Discovery (Google Dorks)...
   🕵️  [Discovery] Starting Google Dork discovery...
   🔍 [Discovery] Generated 2 dork queries
   🌐 [Discovery] Running query 1/2: site:greenhouse.io OR site:lever.co ("Frontend Developer" OR "Software Engineer") "Remote"
      ✓ Found 8 URLs from query
   🌐 [Discovery] Running query 2/2: site:myworkdayjobs.com OR site:ashbyhq.com ("Frontend Developer" OR "Software Engineer") "Remote"
      ✓ Found 5 URLs from query
   ✅ [Discovery] Total unique ATS URLs found: 13
   ✓ Added 13 URLs from Google Dorks
```

## Limitations

### 1. CAPTCHA Detection
- Google may show CAPTCHA after multiple searches
- Agent automatically detects and skips
- **Workaround**: Use VPN or wait between sessions

### 2. Rate Limiting
- Limited to 3 queries per session
- 5 second delay between searches
- **Workaround**: Run multiple sessions with delays

### 3. Search Result Quality
- Depends on Google search algorithm
- May include irrelevant results
- Filter Agent will filter out irrelevant URLs

### 4. ATS Domain Coverage
- Only covers 6 ATS platforms
- Other ATS platforms not included
- **Future**: Can be extended to more platforms

## Best Practices

### 1. Use Sparingly
- Hybrid mode uses Google searches (may trigger CAPTCHA)
- Best for occasional use, not every session
- Consider using `seed_only` mode for regular runs

### 2. Combine with Seed List
- Hybrid mode works best when combined with seed list
- Seed list provides reliable, known URLs
- Google Dorks adds discovery of new ATS pages

### 3. Monitor for CAPTCHA
- Watch console output for CAPTCHA warnings
- If CAPTCHA appears frequently, reduce usage
- Consider using VPN or proxy

### 4. Review Discovered URLs
- Check Excel export for ATS URLs
- Verify job quality from ATS platforms
- Some ATS pages may require login

## Integration with Other Agents

### Search Agent
- Discovery Agent runs **after** Search Agent
- Adds ATS URLs to seed list + job board URLs
- All URLs then go through Filter Agent

### Filter Agent
- Filters ATS URLs using multi-layer approach
- May filter out some ATS URLs if configured
- Set `avoid_ATS_only_sites: false` to allow ATS URLs

### Extract Agent
- Processes ATS URLs like any other URL
- Uses intelligent navigation to find jobs
- Extracts jobs from ATS pages

## Troubleshooting

### CAPTCHA Appearing Frequently
**Problem**: Google shows CAPTCHA after searches

**Solutions**:
1. Reduce frequency of hybrid mode usage
2. Use VPN or proxy
3. Increase delay between searches (modify code)
4. Use `seed_only` mode instead

### No URLs Found
**Problem**: Discovery Agent finds 0 URLs

**Possible Causes**:
1. CAPTCHA blocking searches
2. Job titles/locations too specific
3. No jobs matching criteria on ATS platforms
4. Google search algorithm changes

**Solutions**:
1. Check console for CAPTCHA warnings
2. Try broader job titles/locations
3. Verify ATS platforms have matching jobs
4. Check Google search directly

### Too Many Irrelevant URLs
**Problem**: Discovery Agent finds many irrelevant URLs

**Solutions**:
1. Filter Agent will filter out irrelevant URLs
2. Adjust job titles/locations to be more specific
3. Review Excel export and manually filter

## Code Example

```python
# In orchestrator.py
if self.config.get("discovery_mode") == "hybrid":
    print("\n🕵️  [Discovery Agent] Running Hybrid Discovery (Google Dorks)...")
    browser_agent = self.filter_agent.browser_agent
    if not self.filter_agent._browser_started:
        await browser_agent.start()
        self.filter_agent._browser_started = True
    
    dork_urls = await self.discovery_agent.discover_jobs(browser_agent)
    urls.extend(dork_urls)
    print(f"   ✓ Added {len(dork_urls)} URLs from Google Dorks")
```

## Future Enhancements

- [ ] Support for more ATS platforms
- [ ] Dynamic ATS domain detection
- [ ] Better CAPTCHA handling
- [ ] Proxy rotation support
- [ ] Search result quality scoring
- [ ] Custom dork query templates

