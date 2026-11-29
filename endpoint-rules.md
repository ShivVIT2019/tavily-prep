# Which Tavily endpoint? — 3-question rule

1. Do I have a link?        NO  → SEARCH
2. Do I want ONE page?      YES → EXTRACT
3. Many pages: list or read? LIST → MAP | READ → CRAWL

## Spotting one vs many
- ONE: "this page", "this URL", link with a path (e.g. /about)
- MANY: "every page", "all pages", "whole site", "across the site"

## Spotting list vs read
- LIST / find pages → Map (URLs only)
- READ / get text / get content → Crawl (URLs + text)

## Practice log (2026-11-28)
| Question | Answer |
|---|---|
| Full text of nebius.com/pricing | Extract |
| Best Python frameworks in 2026? | Search |
| Full text of python.org/about | Extract |
| Read all pages of docs.tavily.com | Crawl |
| List all pages on nebius.com | Map |
| Get text from every page of docs.python.org | Crawl |
