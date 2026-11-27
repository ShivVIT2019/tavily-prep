import os
from tavily import TavilyClient

client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

# 1. SEARCH: find pages (we don't know the URLs yet)
search = client.search(
    query="How does Tavily Extract work?",
    search_depth="basic",
    max_results=5,
    include_usage=True,
)
print("SEARCH USAGE:", search.get("usage"))

# 2. FILTER: keep only relevant results
good = [r for r in search["results"] if r["score"] >= 0.5]
urls = [r["url"] for r in good][:3]
print("\nSelected URLs:")
for r in good[:3]:
    print(" ", round(r["score"], 2), r["url"])

# 3. EXTRACT: get full content of those URLs
extract = client.extract(urls=urls, include_usage=True)
print("\nEXTRACT USAGE:", extract.get("usage"))

for r in extract["results"]:
    print("OK  :", r["url"], "| length:", len(r["raw_content"]))

# 4. HANDLE FAILURES
for f in extract.get("failed_results", []):
    print("FAIL:", f["url"], "|", f["error"])
