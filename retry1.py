import os, time, random, requests

API = "https://api.tavily.com/search"
HEADERS = {"Authorization": f"Bearer {os.environ['TAVILY_API_KEY']}"}
RETRY_CODES = {429, 434, 500, 502, 503, 504}   # temporary -> retry
MAX_RETRIES = 4

# --- Fake responses to test the logic without spending credits ---
class FakeResp:
    def __init__(self, code, retry_after=None):
        self.status_code = code
        self.headers = {"Retry-After": retry_after} if retry_after else {}
fake_queue = [FakeResp(429, "2"), FakeResp(429)]   # 1st has Retry-After, 2nd doesn't

def send(payload):
    if fake_queue:
        return fake_queue.pop(0)                    # simulated 429s first
    return requests.post(API, json=payload, headers=HEADERS, timeout=30)

def search_with_retry(payload):
    for attempt in range(MAX_RETRIES + 1):
        r = send(payload)
        code = r.status_code

        if code == 200:
            print(f"attempt {attempt}: 200 OK")
            return r.json()

        if code not in RETRY_CODES:                  # 400/401 etc. -> don't retry
            raise RuntimeError(f"Permanent error {code}, not retrying")

        if attempt == MAX_RETRIES:
            raise RuntimeError(f"Gave up after {MAX_RETRIES} retries")

        retry_after = r.headers.get("Retry-After")
        if retry_after:                               # 1. server told us -> obey
            wait = float(retry_after)
            why = "Retry-After header"
        else:                                         # 2. exponential backoff + jitter
            wait = (2 ** attempt) + random.uniform(0, 1)
            why = "exponential backoff"
        print(f"attempt {attempt}: {code} -> waiting {wait:.1f}s ({why})")
        time.sleep(wait)

result = search_with_retry({"query": "Tavily rate limits", "max_results": 1})
print("Result:", result["results"][0]["url"])
