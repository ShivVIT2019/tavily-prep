import os
from tavily import TavilyClient

client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

response = client.crawl(
    url="https://docs.tavily.com",
    max_depth=2,
    limit=10,
    instructions="Find guidance on rate limits, credits and error handling",
    chunks_per_source=3,
    exclude_paths=[".*\\.md$"],
    select_paths=["/documentation/best-practices/.*"],
    include_usage=True,
)

print("TOP-LEVEL KEYS:", list(response.keys()))
print("USAGE:", response.get("usage"))
print("RESPONSE TIME:", response.get("response_time"))
print("Pages crawled:", len(response["results"]))
for r in response["results"]:
    print(" ", r["url"], "| length:", len(r["raw_content"] or ""))
