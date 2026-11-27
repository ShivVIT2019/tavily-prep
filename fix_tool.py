import re
src = open("agent1.py").read()
src = src.replace(
 '"properties": {"query": {"type": "string", "description": "Search query"}},',
 '"properties": {"query": {"type": "string", "description": "Search query"},\n                "topic": {"type": "string", "enum": ["general", "news"], "description": "Use news for recent events"},\n                "time_range": {"type": "string", "enum": ["day", "week", "month", "year"], "description": "Limit to recent results"}},')
src = src.replace(
 'def tavily_search(query):\n    r = tavily.search(query=query, max_results=3, search_depth="basic")',
 'def tavily_search(query, topic="general", time_range=None):\n    r = tavily.search(query=query, topic=topic, time_range=time_range, max_results=3, search_depth="basic")')
src = src.replace(
 '"content": x["content"]}',
 '"content": x["content"], "date": x.get("published_date")}')
src = src.replace(
 'messages = [{"role": "user", "content": question}]',
 'messages = [{"role": "system", "content": "Answer only from tool results. Cite source URLs and dates."},\n            {"role": "user", "content": question}]')
open("agent1.py", "w").write(src)
print("patched")
