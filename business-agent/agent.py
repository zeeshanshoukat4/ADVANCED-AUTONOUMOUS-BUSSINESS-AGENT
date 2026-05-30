from google import genai

import os
from dotenv import load_dotenv
import json
import time

# Load API Key
load_dotenv(override=True)
# Ensure we use GEMINI_API_KEY and ignore any potentially conflicting GOOGLE_API_KEY from environment
os.environ.pop("GOOGLE_API_KEY", None)
api_key = os.getenv("GEMINI_API_KEY")

if not api_key or "AIzaSy" not in api_key:
    print("❌ ERROR: No valid GEMINI_API_KEY found in .env file.")
    exit(1)

# Initialize Client
client = genai.Client(api_key=api_key)

# Models to try in order of preference
def get_model_list():
    models = []
    # Try to find working_model.txt in the same directory as this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    working_model_path = os.path.join(script_dir, "working_model.txt")
    
    if os.path.exists(working_model_path):
        with open(working_model_path, "r") as f:
            working_model = f.read().strip()
            if working_model:
                models.append(working_model)
    
    # Defaults and fallbacks
    defaults = ["gemini-1.5-flash", "gemini-2.0-flash", "gemini-flash-latest"]
    for m in defaults:
        if m not in models:
            models.append(m)
    return models

MODELS = get_model_list()

# ===============================
# SYSTEM PROMPT
# ===============================
SYSTEM_PROMPT = """
You are an Autonomous Business Agent.

Your job:
1. Understand user's business goal
2. Break it into step-by-step tasks
3. Execute each task logically
4. Return structured JSON output ONLY.

Rules:
- Always think step by step
- Always create a plan first
- Log each action
- Output must be a valid JSON object.

JSON format:
{
  "goal": "string",
  "plan": ["step1", "step2"],
  "execution": [
    {"step": "step1", "action": "description", "result": "outcome"},
    {"step": "step2", "action": "description", "result": "outcome"}
  ],
  "final_result": "summary"
}
"""

def run_agent(user_input):
    max_retries = 5
    initial_retry_delay = 2 # seconds
    
    for model_id in MODELS:
        retry_delay = initial_retry_delay
        for attempt in range(max_retries):
            try:
                response = client.models.generate_content(
                    model=model_id,
                    contents=f"{SYSTEM_PROMPT}\n\nUser Goal: {user_input}",
                    config={
                        'response_mime_type': 'application/json',
                    }
                )
                
                return json.loads(response.text)
            except Exception as e:
                error_str = str(e)
                # Retry on Quota (429) or Service Unavailable (503)
                if ("429" in error_str or "503" in error_str) and attempt < max_retries - 1:
                    print(f"⚠️ Model {model_id} busy/quota hit ({'503' if '503' in error_str else '429'}). Retrying in {retry_delay}s... (Attempt {attempt + 1}/{max_retries})")
                    time.sleep(retry_delay)
                    retry_delay *= 2 # Exponential backoff
                    continue
                
                # If we've exhausted retries for this model, or it's a different error, try the next model
                print(f"❌ Model {model_id} failed: {error_str[:100]}...")
                break # Break inner loop to try next model
    
    return {
        "error": "Agent Execution Failed",
        "message": "All models failed after multiple retries."
    }

def main():
    print("\n" + "="*50)
    print("      🚀 AUTONOMOUS AGENT START 🚀      ")
    print("="*50 + "\n")
    while True:
        try:
            user_input = input("You: ")
        except EOFError:
            break

        if user_input.lower() == "exit":
            break

        if not user_input.strip():
            continue

        print("\n🤖 Thinking & Executing...\n")
        result = run_agent(user_input)

        if "error" in result:
            print("❌ ERROR:", result["error"])
            print("Message:", result.get("message"))
            continue

        # Pretty print results
        print(f"📌 GOAL: {result.get('goal')}")

        print("\n🧠 PLAN:")
        for step in result.get("plan", []):
            print(f"  ➡️ {step}")

        print("\n⚙️ EXECUTION LOGS:")
        for log in result.get("execution", []):
            print(f"  🔹 {log.get('step')}")
            print(f"     Action: {log.get('action')}")
            print(f"     Result: {log.get('result')}")

        print("\n✅ FINAL RESULT:")
        print(result.get("final_result"))
        print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    main()
