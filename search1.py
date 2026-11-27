import os, json
from tavily import TavilyClient

client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

response = client.search(
    query="Nebius news", topic="news", time_range="week",
    search_depth="basic",
    max_results=3,
    include_answer=True,
    include_usage=True, include_raw_content="markdown", 
)

print("TOP-LEVEL KEYS:", list(response.keys()))
print("\nANSWER:", response.get("answer"))
print("\nUSAGE:", response.get("usage"))
print("RESPONSE TIME:", response.get("response_time"))

for i, r in enumerate(response["results"], 1):
    print(f"\n--- Result {i} ---")
    print("title:", r["title"])
    print("url:  ", r["url"])
    print("score:", r["score"])
    print("date: ", r.get("published_date"))
    print("content len:", len(r["content"]), "| raw len:", len(r.get("raw_content") or ""))
    print("content:", r["content"][:150], "...")
