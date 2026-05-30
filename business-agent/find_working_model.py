import os
from dotenv import load_dotenv
from google import genai
import json

load_dotenv(override=True)
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

models_to_test = [
    "gemini-2.0-flash-lite",
    "gemini-2.0-flash",
    "gemini-flash-latest",
    "gemini-flash-lite-latest",
    "gemini-pro-latest",
    "gemini-1.5-flash",
    "gemini-1.5-pro"
]

print(f"Testing models with key: {api_key[:10]}...")

for model_id in models_to_test:
    print(f"Testing {model_id}...", end=" ", flush=True)
    try:
        response = client.models.generate_content(
            model=model_id,
            contents="Hi",
            config={'max_output_tokens': 10}
        )
        print("✅ SUCCESS")
        print(f"FOUND WORKING MODEL: {model_id}")
        with open("working_model.txt", "w") as f:
            f.write(model_id)
        break
    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg:
            print("❌ 404 Not Found")
        elif "429" in error_msg:
            print("❌ 429 Quota Exhausted")
        elif "503" in error_msg:
            print("❌ 503 Service Unavailable")
        else:
            print(f"❌ ERROR: {error_msg[:50]}...")
