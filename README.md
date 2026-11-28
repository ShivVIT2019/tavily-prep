# Tavily Agentic Web Search — Hands-on Prep

Hands-on notes and experiments while preparing for the **Nebius Tavily Agentic Web Search Certification**.

## Exam at a glance

| Item | Detail |
|---|---|
| Format | 60 min, 20–30 multiple-choice (1 correct + 3 distractors) |
| Delivery | Remote, AI-proctored |
| Recommended | Python + basic REST APIs |

| # | Domain | Weight |
|---|---|---|
| 1 | Foundations of Agentic Web Search | ~15% |
| 2 | Tavily Search & Extract | ~35% |
| 3 | Crawl, Map & Agent Integrations | ~25% |
| 4 | Production Operations & Reliability | ~25% |

## Core concepts

- **Agent = LLM + tools.** The LLM is the brain (decides, writes the answer); Tavily is the tool that brings live web content.
- **Tavily** = search API built for LLMs. Returns clean, relevant, LLM-ready text instead of links you still have to scrape.

| Endpoint | Input | Output |
|---|---|---|
| Search | query | relevant snippets from multiple pages |
| Extract | URLs | full clean page content (markdown) |
| Map | site URL | list of URLs on the site |
| Crawl | site URL | Map + Extract across the site |

```
User question → LLM → calls Tavily → pages fetched & cleaned → plain text → LLM → final answer
```

## Setup

```bash
mkdir ~/tavily-prep && cd ~/tavily-prep
python3 -m venv .venv && source .venv/bin/activate
pip install tavily-python
```

API key lives in an environment variable, never in code:

```bash
# copy key from app.tavily.com, then:
echo "export TAVILY_API_KEY=\"$(pbpaste | tr -d '[:space:]')\"" >> ~/.zshrc && source ~/.zshrc
echo $TAVILY_API_KEY | cut -c1-5   # should print: tvly-
```

New terminal: `cd ~/tavily-prep && source .venv/bin/activate`

### Lessons learned during setup
- Homebrew Python blocks global `pip install` (PEP 668) → use a venv.
- Use `python3 -m pip` so packages go to the same Python that runs your code.
- A stray newline in the key → `InvalidHeader` error. Strip whitespace from secrets.
- Key exposed in a log/chat → **revoke and rotate** immediately.

## Lesson 2 — Search

```python
import os
from tavily import TavilyClient

client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
response = client.search(
    query="What is Nebius Token Factory?",
    search_depth="basic",
    max_results=3,
    include_answer=True,
    include_usage=True,
)
```

**Response fields**
- Top level: `query`, `answer`, `results`, `images`, `response_time`, `usage`, `request_id`, `follow_up_questions`
- Per result: `title`, `url`, `content` (snippet), `score` (relevance), `raw_content`, `published_date`

### Experiments

| Experiment | Result |
|---|---|
| `basic` vs `advanced` | 1 vs **2 credits**; 1.77s vs 2.27s; advanced slightly higher scores |
| `include_answer=True` | No extra cost; LLM summary that **can be wrong** — verify against `results` |
| `include_domains=["nebius.com"]` | Only official sources; subdomains included; no extra cost |
| `topic="news"` + `time_range="week"` | Recent articles only; `published_date` auto-added |
| `include_raw_content="markdown"` | Full page (3–20× larger); same credits, slower (3.61s) |

### Key takeaways
- High `score` = relevant, **not** credible. Control credibility with domain filters.
- Results are ranked by relevance, not date — sort yourself if needed.
- Live web → results and `answer` change between runs.
- `include_domains_mode`: `restrict` (default, hard filter) / `prefer` (boost). Without `include_domains` → 400.

### Credit cheat sheet
| Setting | Cost |
|---|---|
| `basic` / `fast` / `ultra-fast` | 1 credit |
| `advanced` | 2 credits |
| `auto_parameters=True` | +2 credits |
| `include_answer`, `include_raw_content`, domain filters, `topic`, `time_range` | no extra cost |

## Lesson 3 — Extract

### Raw fetch vs Tavily Extract (same page: nebius.com/token-factory)

| | Raw HTML (`requests`) | Tavily Extract |
|---|---|---|
| Length | 102,288 chars | **3,768 chars** |
| Approx. LLM tokens | ~25,500 | **~940** |
| Content | meta tags, scripts, styles | clean markdown of the real page |

≈27× smaller → cheaper, faster, less noise for the LLM.

### When to use what
| Method | Input | Use when |
|---|---|---|
| Raw fetch | URL | almost never for LLMs |
| Traditional search API (Brave/Google) | query | humans browsing links |
| **Tavily Search** | query | you don't know which pages have the answer |
| **Tavily Extract** | URLs | you already know the pages |

### Why agentic search over traditional search APIs
Traditional APIs return links + ~160-char snippets → your code must fetch, handle blocks, strip HTML, pick relevant parts, fit token limits. Tavily does this in one call.

### Multiple URLs + failures (`extract1.py`)

```
TOP-LEVEL KEYS: ['results', 'failed_results', 'response_time', 'usage', 'request_id']
OK  : https://nebius.com/token-factory | length: 3768
OK  : https://docs.tavily.com/welcome | length: 9670
FAIL: {'url': 'https://this-site-does-not-exist-12345.com', 'error': 'Failed to fetch url'}

Retrying with advanced: ['https://this-site-does-not-exist-12345.com']
RETRY OK  : []
RETRY USAGE: {'credits': 0}
```

- One bad URL does **not** fail the call → partial results (`results` + `failed_results`).
- Failed URLs are not charged. Extract = 1 credit per 5 successful URLs (basic), 2 per 5 (advanced); fractions accumulate across calls.

| Failure type | Retry helps? | Action |
|---|---|---|
| Hard page (JS-heavy, tables) | Often | `extract_depth="advanced"` |
| Temporary (timeout) | Sometimes | Retry after a wait |
| Dead / blocked site | No | Fall back to Search |

### Search → Extract pipeline (`pipeline1.py`)

```
SEARCH USAGE: {'credits': 1}
Selected URLs:
  0.86 https://inference.sh/apps/tavily/extract
  0.77 https://buildrlabs.ai/tool-guide/tavily
  0.76 https://docs.tavily.com/documentation/best-practices/best-practices-extract
EXTRACT USAGE: {'credits': 0}
OK  : ...best-practices-extract | length: 113388
```

- Steps: Search → filter by score (+ `include_domains`) → batch Extract → handle `failed_results` → trim before LLM.
- Top score went to a third-party site, official docs ranked 3rd → relevance ≠ credibility.
- One page = 113K chars (~28K tokens) → full extraction can blow the context budget.

## Lesson 4 — Map & Crawl (`map1.py`, `crawl1.py`)

| Run | Pages | Credits | Time |
|---|---|---|---|
| Map `docs.tavily.com`, `limit=20` | 20 URLs | 2 | 0.12s |
| Map + `select_paths=["/documentation/best-practices/.*"]` | 6 URLs | 0 | 0.11s |
| Crawl, same filter, `max_depth=2`, `limit=10` | 7 pages (1 duplicate `.md`) | 3 | 0.18s |
| Crawl + `exclude_paths=[".*\\.md$"]` | 6 pages, ~368K chars total | 1 | 0.19s |
| Crawl + `instructions` + `chunks_per_source=3` | 1 page, 2,023 chars | 1 | 1.74s |

- **Map** = URLs only (1 credit / 10 pages; 2 with `instructions`).
- **Crawl** = Map + Extract (mapping + extraction cost). Docs example: 10 pages basic = 3 credits.
- Scope controls: `max_depth` (1–5), `max_breadth` (1–500), `limit`, `select_paths` / `exclude_paths` / `select_domains` / `exclude_domains` (regex), `allow_external`.
- `instructions` = semantic filter: much smaller output, slower, may drop relevant pages.
- `chunks_per_source` (1–5) only works with `instructions`.

## Lesson 5 — Agents & MCP

### Function-calling agent (`agent1.py`): Token Factory LLM + Tavily tool

Model: `Qwen/Qwen3-30B-A3B-Instruct-2507` via `https://api.tokenfactory.nebius.com/v1/`

| Question | Tool called? | Outcome |
|---|---|---|
| "what is 2+2" | No | Correct, 0 credits |
| "what do you think about python" | No | General knowledge, 0 credits |
| "What happened with Nebius stock this week?" (v1) | `tavily_search({'query': ...})` | **Wrong**: reported 2025 news, contradicted itself, no sources |
| Same question (v2, `fix_tool.py`) | `{'topic': 'general', 'time_range': 'week'}` | Better: dates + sources, but misread 52-week range and cited a Feb-2026 page |

Lessons:
- The LLM decides when to search; tool `description` drives that choice.
- "this week" in the query text does **not** filter by date — use `topic="news"`, `time_range`, `filter_by_published_date`.
- Force critical params in code rather than hoping the LLM picks them.
- Always check the LLM's numbers against sources.

### Tavily MCP in Claude Code

```bash
claude mcp add tavily --transport http https://mcp.tavily.com/mcp/   # local scope
claude mcp list        # tavily: ! Needs authentication
# inside claude: /mcp → tavily → Authenticate (OAuth)
# → Authentication successful. Connected to tavily.
```

Test call (`mcp__tavily__tavily_search`): `{"query":"Nebius","topic":"news","time_range":"week","include_published_date":true,"max_results":5}` → 5 results, 2 were not news articles (quote page, profile) → filters reduce noise, don't remove it.

- Remote: `https://mcp.tavily.com/mcp/` — auth via OAuth, `?tavilyApiKey=`, or header.
- Local: `npx -y tavily-mcp@latest` (Node 20+), key in `env`.
- Tools: `tavily_search`, `tavily_extract`, `tavily_crawl`, `tavily_map`, `tavily_research`.
- `DEFAULT_PARAMETERS`: header (remote) / env var (local).

## Lesson 6 — Production (`retry1.py`)

### Credit usage (`GET /usage`) after Lessons 2–5

```
plan: Researcher | plan_usage: 16 / 1000
search 8 | crawl 5 | map 2 | extract 1 | research 0 | key.limit: null
```

- `key.limit: null` = no per-key cap → set one so a runaway agent can't drain the account.
- Usage endpoint is itself rate-limited (10 requests / 10 min) → use `include_usage=True` per call.

### Credit cost reference
| Endpoint | Cost |
|---|---|
| Search | basic/fast/ultra-fast 1, advanced 2; `auto_parameters` +2 |
| Extract | 1 per 5 successful URLs (basic), 2 per 5 (advanced) |
| Map | 1 per 10 pages; 2 with `instructions` |
| Crawl | mapping + extraction |
| Research | mini 4–110, pro 15–250 |
| Free plan | 1,000 credits/month |

Forecast example: 2,000 basic + 500 advanced searches + 1,000 basic extracts = 2,000 + 1,000 + 200 = **3,200 credits/month**.

### 429 retry wrapper (simulated 429s, then a real call)

```
attempt 0: 429 -> waiting 2.0s (Retry-After header)
attempt 1: 429 -> waiting 2.2s (exponential backoff)
attempt 2: 200 OK
```

Wrong key test: `curl ... -H "Authorization: Bearer tvly-WRONGKEY"` → `401`

| Code | Meaning | Retry? |
|---|---|---|
| 400 | Bad request | No — fix params |
| 401 | Invalid key | No — fix/rotate key |
| 429 | Rate limit | Yes — `Retry-After`, else backoff + jitter |
| 434 | Flex tier capacity (free plans, `max_age_hours`) | Yes — or drop `max_age_hours` |
| 5xx | Server error | Yes — backoff |

Rate limits: free plan 100 RPM; `/crawl` and `/map` 100 RPM, `/research` 20 RPM; limits shared by all keys in an org (more keys ≠ more capacity). Base retries on status code + header, never on message text.

### Key handling checklist
- Env var / `.env` / secrets manager — never in code or git; `.env` in `.gitignore`.
- Strip whitespace (a pasted `\n` caused `InvalidHeader`).
- Mask keys in logs (`cut -c1-5`).
- Leaked key → revoke + rotate immediately.
- Zero-downtime rotation: create new → deploy → verify → revoke old.
- Separate keys per app/env with per-key limits.

## Scripts
| File | Lesson | Purpose |
|---|---|---|
| `search1.py` | 2 | Search parameters & response fields |
| `extract1.py` | 3 | Multi-URL extract, failures, retry |
| `pipeline1.py` | 3 | Search → filter → Extract |
| `map1.py` | 4 | Map + path filters |
| `crawl1.py` | 4 | Crawl, dedupe, instructions |
| `agent1.py` / `fix_tool.py` | 5 | Token Factory + Tavily function-calling agent |
| `retry1.py` | 6 | 429-safe retry wrapper |

## Progress
- [x] Lesson 1 — Setup & key handling
- [x] Lesson 2 — Search
- [x] Lesson 3 — Extract, failures, Search → Extract pipeline
- [x] Lesson 4 — Map & Crawl
- [x] Lesson 5 — Function-calling agent & MCP
- [x] Lesson 6 — Credits, usage API, 429s, key handling
- [ ] Practice exam
