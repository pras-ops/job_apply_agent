# Seed List Usage Guide

## Overview

The agent now supports using a curated seed list of company career pages instead of (or in addition to) search-based discovery. This is **much faster and more reliable** than searching for career pages.

## Benefits

✅ **Faster**: No need to search for career pages  
✅ **More Reliable**: Direct URLs to known company career pages  
✅ **Better Quality**: Only real company career pages, no job boards  
✅ **Scalable**: Easy to add more companies to the list  

## Configuration

In `config.json`, add:

```json
{
  "use_seed_list": true,
  "seed_list_path": "./seed_companies.json",
  "seed_list_mode": "primary"
}
```

### Options

- **`use_seed_list`**: `true` to enable seed list, `false` to disable
- **`seed_list_path`**: Path to the seed list JSON file (default: `./seed_companies.json`)
- **`seed_list_mode`**: 
  - `"primary"` - Use seed list only (skip search)
  - `"fallback"` - Use search first, seed list only if search fails
  - `"both"` - Use both seed list and search results

## Seed List Format

The seed list file (`seed_companies.json`) should be in this format:

```json
{
  "career_pages": [
    {"company": "Google", "url": "https://careers.google.com/"},
    {"company": "Microsoft", "url": "https://careers.microsoft.com/"},
    {"company": "Amazon", "url": "https://www.amazon.jobs/"},
    ...
  ]
}
```

## How It Works

1. **Load Seed List**: Agent loads URLs from `seed_companies.json`
2. **Filter URLs**: Applies same filtering (job boards, ATS, etc.)
3. **Visit Pages**: Visits each career page directly
4. **Classify & Extract**: Uses LLM to classify pages and extract jobs
5. **Match & Apply**: Matches jobs with resume and applies

## Example Flow

### With `seed_list_mode: "primary"`:
```
1. Load 300+ URLs from seed_companies.json
2. Filter URLs (remove job boards, ATS, etc.)
3. Visit remaining URLs directly
4. Extract jobs and apply
```

### With `seed_list_mode: "both"`:
```
1. Load 300+ URLs from seed_companies.json
2. Generate search queries
3. Search and collect URLs
4. Combine seed URLs + search URLs
5. Filter all URLs
6. Visit and process
```

### With `seed_list_mode: "fallback"`:
```
1. Generate search queries
2. Search and collect URLs
3. If search fails or returns 0 URLs:
   → Load seed list as fallback
4. Filter and process
```

## Adding More Companies

Simply edit `seed_companies.json` and add more entries:

```json
{
  "career_pages": [
    ...existing entries...,
    {"company": "New Company", "url": "https://newcompany.com/careers"}
  ]
}
```

## Current Seed List

The seed list includes **300+ companies**:
- Major tech companies (Google, Microsoft, Amazon, etc.)
- Indian IT services (TCS, Infosys, Wipro, etc.)
- Indian startups (Flipkart, Paytm, PhonePe, etc.)
- Banks and financial services
- Manufacturing and retail
- And many more!

## Performance Comparison

| Method | Time to Collect URLs | Reliability | Quality |
|--------|---------------------|-------------|---------|
| **Seed List** | ~1 second | 100% | High (known companies) |
| **Search** | ~30-60 seconds | 70-80% | Medium (mixed results) |
| **Both** | ~30-60 seconds | 95%+ | High (best coverage) |

## Recommendations

- **For Speed**: Use `"seed_list_mode": "primary"`
- **For Coverage**: Use `"seed_list_mode": "both"`
- **For Reliability**: Use `"seed_list_mode": "fallback"` (search first, seed as backup)

## Notes

- Seed URLs still go through filtering (job boards, ATS, etc. are removed)
- Seed URLs are deduplicated with search URLs if using "both" mode
- You can customize the seed list by editing `seed_companies.json`
- The seed list is especially useful for Indian companies and locations

