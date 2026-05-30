from agent import run_agent
import json

test_input = "Start a small online coffee business"
print(f"Testing agent with input: {test_input}")
result = run_agent(test_input)
print(json.dumps(result, indent=2))
