import os
from tavily import TavilyClient

client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

response = client.extract(
    urls=[
        "https://nebius.com/token-factory",
        "https://docs.tavily.com/welcome",
        "https://this-site-does-not-exist-12345.com",
    ],
    include_usage=True,
)

print("TOP-LEVEL KEYS:", list(response.keys()))
print("USAGE:", response.get("usage"))

for r in response["results"]:
    print("OK  :", r["url"], "| length:", len(r["raw_content"]))

for f in response.get("failed_results", []):
    print("FAIL:", f)

# --- Recovery: retry failed URLs with advanced depth ---
failed_urls = [f["url"] for f in response.get("failed_results", [])]
if failed_urls:
    print("\nRetrying with advanced:", failed_urls)
    retry = client.extract(urls=failed_urls, extract_depth="advanced", include_usage=True)
    print("RETRY OK  :", [r["url"] for r in retry["results"]])
    print("RETRY FAIL:", retry.get("failed_results"))
    print("RETRY USAGE:", retry.get("usage"))
