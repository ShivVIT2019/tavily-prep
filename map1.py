import os
from tavily import TavilyClient

client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

response = client.map(
    url="https://docs.tavily.com",
    max_depth=1,
    limit=20,
    select_paths=["/documentation/best-practices/.*"],
    include_usage=True,
)

print("TOP-LEVEL KEYS:", list(response.keys()))
print("USAGE:", response.get("usage"))
print("RESPONSE TIME:", response.get("response_time"))
print("URLs found:", len(response["results"]))
for url in response["results"]:
    print(" ", url)
