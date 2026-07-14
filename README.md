# 🌌 Agentic Content Studio

A **production-ready, multi-agent AI content generation platform** built with FastAPI, React, and Agno. Supports real-time streaming, voice input/output, persistent history, and your choice of free AI models (Groq or Google Gemini).

---

## ✨ Features

| Feature | Details |
|---|---|
| 🤖 **Multi-Agent Pipeline** | Researcher → Writer → Editor agents powered by Agno |
| 🎙️ **Voice Input (ASR)** | Speak your topic — Groq Whisper transcribes it |
| 🔊 **Text-to-Speech (TTS)** | Listen to generated articles via Microsoft Edge TTS |
| 🖼️ **AI Image Generation** | Companion images via HuggingFace SDXL (free) |
| ⚡ **Real-time Streaming** | Watch agents work live via SSE |
| 🧠 **Model Selector** | Switch between Groq (LLaMA, Mixtral) or Gemini (Flash) |
| 💾 **Persistent History** | All generations saved to SQLite |
| 🚀 **In-memory Cache** | Repeated topics served instantly (TTL cache) |

---

## 🏗️ Architecture

```
Agentic_Content_Studio/
├── backend/              # FastAPI + Agno
│   ├── agents/           # Researcher, Writer, Editor, VoiceAgent, Team
│   ├── db/               # SQLAlchemy async (SQLite)
│   ├── cache/            # In-memory TTL cache
│   ├── routes/           # /api/generate, /api/history, /api/voice
│   ├── config.py
│   ├── main.py
│   └── requirements.txt
└── frontend/             # React + Vite
    └── src/
        ├── components/   # ToolSelector, ModelSelector, VoiceInput, etc.
        └── pages/        # Home, Studio, History
```

## 🚀 Quick Start

### Step 1 — Get Free API Keys

| Key | Where to get |
|---|---|
| `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) — Free |
| `GEMINI_API_KEY` | [aistudio.google.com](https://aistudio.google.com/app/apikey) — Free |
| `HF_API_KEY` | [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) — Free |

### Step 2 — Configure Backend

```bash
cd backend
cp .env.example .env
# Edit .env and fill in your API keys
```

### Step 3 — Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 4 — Run Backend

```bash
# Terminal 1 — Backend:
# Run from the project root directory
cd /Users/akshayaa.s/my_works/Agentic_Content_Studio
python3 -m uvicorn backend.main:app --reload --port 8000

# OR, if you are inside the backend folder:
# cd backend
# python3 -m uvicorn main:app --reload --port 8000
```

API will be live at `http://localhost:8000`

### Step 5 — Install & Run Frontend

```bash
cd frontend
npm install
npm run dev
```

App will be live at `http://localhost:5173` ✨

---

## 🤖 Multi-Agent Pipeline

```
User Input (Text or 🎤 Voice)
        ↓
[VoiceAgent]  ← Whisper ASR (if voice)
        ↓
[ResearcherAgent] ← DuckDuckGo web search
        ↓
[WriterAgent]     ← Article / Blog / Rewrite / Paragraph
        ↓
[EditorAgent]     ← SEO polish, structure, headings
        ↓
[ImageAgent]      ← HuggingFace SDXL image
        ↓
Final Output: Article + Image + 🔊 Audio (edge-tts)
```

---

## 🔧 Available Models (all free)

**Groq**
- LLaMA 3.3 70B (`llama-3.3-70b-versatile`)
- LLaMA 3 8B (`llama3-8b-8192`)
- Gemma 2 9B (`gemma2-9b-it`)
- Mixtral 8x7B (`mixtral-8x7b-32768`)

**Google Gemini**
- Gemini 2.0 Flash (`gemini-2.0-flash`)
- Gemini 1.5 Flash (`gemini-1.5-flash`)

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/generate` | SSE stream — runs multi-agent pipeline |
| `GET` | `/api/models` | List available LLM providers & models |
| `GET` | `/api/history?session_id=X` | Fetch generation history |
| `DELETE` | `/api/history/{id}` | Delete a history item |
| `POST` | `/api/voice/transcribe` | Upload audio → transcribed text |
| `POST` | `/api/voice/tts` | Text → base64 MP3 audio |
| `GET` | `/health` | Health check |
