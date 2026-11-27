import os, json
from openai import OpenAI
from tavily import TavilyClient

llm = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/",
             api_key=os.environ["NEBIUS_API_KEY"])
tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
MODEL = "Qwen/Qwen3-30B-A3B-Instruct-2507"

# 1. Describe the tool to the LLM
tools = [{
    "type": "function",
    "function": {
        "name": "tavily_search",
        "description": "Search the web for current information.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Search query"},
                "topic": {"type": "string", "enum": ["general", "news"], "description": "Use news for recent events"},
                "time_range": {"type": "string", "enum": ["day", "week", "month", "year"], "description": "Limit to recent results"}},
            "required": ["query"],
        },
    },
}]

# 2. The function that actually runs when the LLM asks for it
def tavily_search(query, topic="general", time_range=None):
    r = tavily.search(query=query, topic=topic, time_range=time_range, max_results=3, search_depth="basic")
    return json.dumps([{"title": x["title"], "url": x["url"], "content": x["content"], "date": x.get("published_date")}
                       for x in r["results"]])

question = input("Ask: ")
messages = [{"role": "system", "content": "Answer only from tool results. Cite source URLs and dates."},
            {"role": "user", "content": question}]

# 3. Agent loop: LLM thinks -> maybe calls tool -> reads result -> answers
for step in range(3):
    resp = llm.chat.completions.create(model=MODEL, messages=messages, tools=tools)
    msg = resp.choices[0].message

    if not msg.tool_calls:                      # LLM is done -> final answer
        print("\nANSWER:\n", msg.content)
        break

    messages.append(msg)
    for call in msg.tool_calls:                 # LLM asked for a tool
        args = json.loads(call.function.arguments)
        print(f"[agent] calling {call.function.name}({args})")
        result = tavily_search(**args)
        messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
