import os
from threading import Thread
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security.api_key import APIKeyHeader
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

# --- 1. Configuration & Security ---
from dotenv import load_dotenv

load_dotenv()

MY_CUSTOM_API_KEY = os.getenv("MY_CUSTOM_API_KEY")
API_KEY_NAME = "X-API-Key"

api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key == MY_CUSTOM_API_KEY:
        return api_key
    raise HTTPException(
        status_code=403, 
        detail="Could not validate credentials. Invalid API Key."
    )

# --- 2. Initialize Model & Tokenizer ---
MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"

print("Loading tokenizer and model into memory...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID, 
    torch_dtype="auto", 
    device_map="auto"
)
print("LLM Ready!")

# --- 3. API Setup ---
app = FastAPI(title="Advanced Streaming LLM API")

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]
    system_prompt: Optional[str] = "You are a helpful, respectful AI assistant."
    max_tokens: int = 150

# --- 4. Streaming Endpoint ---
@app.post("/v1/chat/completions")
async def chat_completion(
    request: ChatRequest, 
    api_key: str = Depends(verify_api_key)
):
    try:
        # Build prompt list with System Persona first
        formatted_messages = [{"role": "system", "content": request.system_prompt}]
        for msg in request.messages:
            formatted_messages.append({"role": msg.role, "content": msg.content})

        # Apply Qwen official chat template
        prompt_text = tokenizer.apply_chat_template(
            formatted_messages,
            tokenize=False,
            add_generation_prompt=True
        )

        inputs = tokenizer([prompt_text], return_tensors="pt").to(model.device)

        # Set up async streaming iterator
        streamer = TextIteratorStreamer(
            tokenizer, 
            skip_prompt=True, 
            skip_special_tokens=True
        )

        generation_kwargs = dict(
            **inputs,
            streamer=streamer,
            max_new_tokens=request.max_tokens,
            do_sample=True,
            temperature=0.7
        )

        # Run text generation in a background thread so execution isn't blocked
        thread = Thread(target=model.generate, kwargs=generation_kwargs)
        thread.start()

        def token_generator():
            for new_text in streamer:
                yield new_text

        return StreamingResponse(token_generator(), media_type="text/plain")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))