# Custom Streaming LLM API

A local LLM application that exposes **Qwen2.5-1.5B-Instruct** through a custom **FastAPI** endpoint with token-by-token streaming, API-key authentication, and a **Streamlit** chat interface.

> **Project type:** Local LLM API + Streaming Chat Application  
> **Model:** Qwen/Qwen2.5-1.5B-Instruct  
> **Backend:** FastAPI  
> **Frontend:** Streamlit  
> **Language:** Python

---

## ✨ Features -

- 🤖 Run a local instruction-tuned LLM using Hugging Face Transformers
- ⚡ Stream generated tokens in real time using `TextIteratorStreamer`
- 🔐 Protect the API with a custom `X-API-Key` header
- 💬 Multi-turn conversation support
- 🎭 Selectable AI personas from the Streamlit UI
- 🧠 Configurable maximum response tokens
- ✏️ Edit previous prompts and resend them
- 🔄 Regenerate responses
- 📜 Prompt history
- 💾 Save prompts as text files
- 🖥️ Interactive Streamlit chat interface
- 🔌 Separate Python client for testing the API

---

## 🏗️ Architecture

```text
                    ┌──────────────────────┐
                    │   Streamlit UI       │
                    │    frontend.py       │
                    └──────────┬───────────┘
                               │
                               │ HTTP POST
                               │ X-API-Key
                               ▼
                    ┌──────────────────────┐
                    │      FastAPI         │
                    │       app.py         │
                    │                      │
                    │ /v1/chat/completions │
                    └──────────┬───────────┘
                               │
                               │ Prompt
                               ▼
                    ┌──────────────────────┐
                    │ Hugging Face         │
                    │ Transformers         │
                    │                      │
                    │ Qwen2.5-1.5B-       │
                    │ Instruct             │
                    └──────────┬───────────┘
                               │
                               │ Streaming tokens
                               ▼
                    ┌──────────────────────┐
                    │ StreamingResponse    │
                    │      → Client        │
                    └──────────────────────┘
```

---

## 🔄 How It Works

1. The user enters a prompt in the Streamlit application.
2. `frontend.py` builds the conversation payload.
3. The frontend sends an HTTP `POST` request to the FastAPI endpoint.
4. FastAPI validates the `X-API-Key`.
5. The conversation is converted using Qwen's chat template.
6. The tokenizer converts the prompt into model inputs.
7. `TextIteratorStreamer` receives generated text incrementally.
8. The model runs in a background thread so the API can stream output.
9. FastAPI returns the generated text as a streaming response.
10. Streamlit displays the response as it arrives.

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| FastAPI | LLM API backend |
| Uvicorn | ASGI server |
| Hugging Face Transformers | Model and tokenizer |
| Qwen2.5-1.5B-Instruct | Local language model |
| PyTorch | Model inference |
| Streamlit | Interactive frontend |
| Requests | HTTP client |
| Pydantic | Request validation |

---

## 📁 Project Structure

```text
custom-llm-api/
│
├── app.py                 # FastAPI server and LLM inference
├── client.py              # Python client for testing the API
├── frontend.py            # Streamlit chat interface
├── requirements.txt       # Python dependencies
│
├── .env.example           # Example environment configuration
├── .gitignore             # Files excluded from Git
├── LICENSE                # MIT License
└── README.md              # Project documentation
```

---

## ⚙️ Requirements

Before running the project, install:

- Python 3.10+
- Git
- A machine capable of running the selected LLM
- Sufficient RAM/VRAM for the Qwen2.5-1.5B-Instruct model

The first run downloads the model from Hugging Face and loads it into memory.

---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/Hemangi0810/custom-llm-api.git
cd custom-llm-api
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can run the project using the virtual environment's Python directly, or adjust your local PowerShell execution policy according to your system's security requirements.

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

---

## 🔐 Configuration & Security

For a public repository, **never commit real API keys, passwords, tokens, or other secrets**.

Recommended configuration:

```text
.env
```

Keep the real secret in `.env` and keep `.env` excluded through `.gitignore`.

Use `.env.example` only for placeholders, for example:

```env
LLM_API_KEY=your-api-key-here
```

### Important

The current project structure contains API-key values in the Python source used during local development. **Before keeping this repository public, replace those hardcoded values with environment-variable based configuration and rotate any key that has already been exposed in Git history.**

---

## ▶️ Running the FastAPI Server

From the project directory:

```powershell
python -m uvicorn app:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

> The model is loaded when the FastAPI application starts. The first startup can take longer because the model may need to be downloaded and loaded into memory.

---

## 🖥️ Running the Streamlit Frontend

Open a **second terminal** in the same project directory.

Activate the virtual environment if necessary, then run:

```powershell
python -m streamlit run frontend.py
```

Streamlit will normally open at:

```text
http://localhost:8501
```

Make sure the FastAPI server is running before sending messages from the frontend.

---

## 🔌 API Endpoint

### `POST /v1/chat/completions`

The endpoint accepts a list of conversation messages.

### Headers

```http
X-API-Key: your-api-key
Content-Type: application/json
```

### Request body

```json
{
  "messages": [
    {
      "role": "user",
      "content": "What is a list comprehension in Python?"
    }
  ],
  "system_prompt": "You are an expert Python developer who gives concise answers.",
  "max_tokens": 100
}
```

### Response

The API returns generated text as a streaming `text/plain` response.

Example:

```text
A list comprehension is a concise way to create a list in Python...
```

Because the response is streamed, the client can process generated text incrementally instead of waiting for the complete response.

---

## 🧪 Testing with the Python Client

With the FastAPI server running:

```powershell
python client.py
```

The client sends a request and prints streamed output as it is received.

---

## 📡 Streaming Flow

```text
User Prompt
     │
     ▼
FastAPI Request
     │
     ▼
Authentication
     │
     ▼
Qwen Chat Template
     │
     ▼
Tokenizer
     │
     ▼
Qwen2.5-1.5B-Instruct
     │
     ▼
TextIteratorStreamer
     │
     ▼
StreamingResponse
     │
     ▼
Client / Streamlit UI
```

---

## 🔐 API Security

The API uses a custom HTTP header:

```text
X-API-Key
```

Requests without the expected API key are rejected with an HTTP `403` response.

For production systems, this basic authentication mechanism should be replaced or extended with stronger secret management, HTTPS, rate limiting, logging, and a production-grade authentication system.

---

## 🎯 Learning Objectives

This project demonstrates practical concepts involved in serving an LLM application:

- LLM inference
- Hugging Face Transformers
- Tokenization
- Chat templates
- FastAPI REST-style endpoints
- Pydantic request validation
- Streaming model output
- Background-thread based generation
- API-key authentication
- HTTP clients
- Streamlit state management
- Local LLM application architecture

---

## 🚧 Future Improvements

Potential next steps for the project:

- [ ] Move all secrets to environment variables
- [ ] Add structured JSON streaming such as Server-Sent Events (SSE)
- [ ] Add request/response logging
- [ ] Add rate limiting
- [ ] Add conversation persistence
- [ ] Add automated tests
- [ ] Add Docker support
- [ ] Add health-check endpoint
- [ ] Add model configuration through environment variables
- [ ] Add production-grade authentication
- [ ] Add monitoring and inference metrics

---

## 📌 Project Status

This project is designed primarily for **local development and learning LLM serving concepts**. It is not intended to be presented as a production-ready inference platform without additional security, scalability, monitoring, and deployment work.

---

## 👩‍💻 Author

**Hemangi Chinawale**

AI & Data Science Engineer | Python | AI/ML | GenAI

GitHub: [@Hemangi0810](https://github.com/Hemangi0810)

---

## 📄 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.
