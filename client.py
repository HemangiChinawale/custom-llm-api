import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = "http://127.0.0.1:8000/v1/chat/completions"

API_KEY = os.getenv("MY_CUSTOM_API_KEY")

HEADERS = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

SYSTEM_PROMPT = "You are an expert Python developer who gives concise answers."

# Multi-turn conversation payload
conversation_history = [
    {"role": "user", "content": "What is a list comprehension in Python?"}
]

print("--- Sending Chat History with Streaming ---")
print(f"User: {conversation_history[0]['content']}\n")
print("AI Response: ", end="")

payload = {
    "messages": conversation_history,
    "system_prompt": SYSTEM_PROMPT,
    "max_tokens": 100
}

try:
    response = requests.post(API_URL, headers=HEADERS, json=payload, stream=True)
    
    if response.status_code == 200:
        full_text = ""
        # Read stream chunk-by-chunk in real time
        for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
            if chunk:
                sys.stdout.write(chunk)
                sys.stdout.flush()
                full_text += chunk
        print("\n\n--- Generation Completed ---")
    else:
        print(f"\nError {response.status_code}: {response.text}")

except requests.exceptions.ConnectionError:
    print("\n🚨 Could not connect to FastAPI server. Please start app.py first.")