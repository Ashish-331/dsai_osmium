# 🧠 DSAI Osmium — Agentic RAG Chatbot Service

FastAPI-powered Agentic AI microservice built for the **DSAI Club platform** ([dsai.vercel.app](https://dsai.vercel.app/)).  
Powered by **xAI's Grok API** with autonomous tool-calling (ReAct loop), live MongoDB queries, and RAG document retrieval.

---

## 🏗️ Project Architecture

```
apps/chatbot/
├── .env.example              # Environment variables template
├── requirements.txt          # Python dependencies
├── main.py                   # FastAPI app entry point & routes
├── config.py                 # Pydantic settings & environment loader
├── schemas/
│   ├── __init__.py
│   └── chat.py               # Request/response data models
├── agent/
│   ├── __init__.py
│   ├── prompts.py            # System prompt & Osmium persona
│   └── orchestrator.py       # Grok ReAct loop with tool execution
├── tools/
│   ├── __init__.py
│   └── club_tools.py         # Live DB queries & Grok tool schemas
└── rag/
    ├── __init__.py
    ├── retriever.py          # Document retriever with keyword/semantic scoring
    └── knowledge_base.json   # Extracted club knowledge & FAQs
```

---

## ⚡ Quickstart Guide

### 1. Create and Activate a Virtual Environment
```bash
cd apps/chatbot
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Edit `.env` with your Grok API key from [console.x.ai](https://console.x.ai):
```ini
XAI_API_KEY=xai-your-api-key-here
GROK_MODEL=grok-beta
PORT=8000
MONGODB_URI=mongodb://localhost:27017/dsai
```

### 4. Start the Development Server
```bash
python main.py
# or
uvicorn main:app --reload --port 8000
```

Interactive API documentation will be available at:
👉 **http://localhost:8000/docs** (Swagger UI)

---

## 🛠️ Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Health status and config check |
| `GET` | `/api/tools` | Inspect registered agent tools and schemas |
| `POST` | `/api/chat` | Synchronous chat with ReAct tool execution |
| `POST` | `/api/chat/stream` | Server-Sent Events (SSE) token & tool streaming |

### Example cURL Request:
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Who is the club president and how can I join DSAI?"
  }'
```

---

## 🔌 Connecting to the React Frontend

In `apps/frontend/src/components/ChatBot.tsx`, replace the static regex responder with a fetch call to the chatbot backend:

```typescript
const response = await fetch('http://localhost:8000/api/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: userInputValue,
    history: previousMessages
  })
});

const data = await response.json();
// data.content contains the AI markdown response!
```

---

## 🚀 How to Customize & Extend

1. **Add More Tools**:
   In `tools/club_tools.py`, write your async Python function (e.g., `submit_quiz_answer`, `rsvp_event`), add it to `AVAILABLE_TOOLS`, and register its schema in `TOOL_DEFINITIONS`.
2. **Update Knowledge Base**:
   Edit `rag/knowledge_base.json` to add new club guidelines, interview tips, or syllabus documents.
3. **Connect Live MongoDB**:
   Set `MONGODB_URI` in `.env` pointing to your local or Atlas cluster to enable real-time queries for `events`, `projects`, and `members`.
