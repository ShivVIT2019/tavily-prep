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

## Lesson 3 — Extract (in progress)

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

## Progress
- [x] Lesson 1 — Setup & key handling
- [x] Lesson 2 — Search
- [ ] Lesson 3 — Extract
- [ ] Lesson 4 — Map & Crawl
- [ ] Lesson 5 — MCP & agent integration
- [ ] Lesson 6 — Production: credits, 429s, key rotation
