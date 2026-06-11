# EchoMe

> Listen with your own voice.

EchoMe lets you clone your voice and listen to any text read aloud in your own voice.

## Quick Start

### Prerequisites

- Python 3.14+
- Node.js 20+
- ffmpeg
- [uv](https://docs.astral.sh/uv/) (Python package manager)
- ElevenLabs API Key ([get one here](https://elevenlabs.io))

### Setup

```bash
# 1. Clone the repo
git clone <repo-url>
cd EchoMe

# 2. Copy env file and add your ElevenLabs API key
cp .env.example .env
# Edit .env and set ELEVENLABS_API_KEY

# 3. Start backend
cd backend
uv sync
uv run uvicorn app.main:app --reload --port 8000

# 4. Start frontend (in another terminal)
cd frontend
npm install
npm run dev
```

### Usage

1. Open http://localhost:5173
2. Record your voice (at least 2-3 samples, 10+ seconds each)
3. Click "Clone Voice" to create a voice model
4. Enter text and click "Speak" to hear it in your own voice

## Architecture

```
Browser (Mic) → MediaRecorder(webm) → FastAPI → ffmpeg(webm→mp3) → ElevenLabs Clone API
                                                                       ↓
User inputs text → FastAPI → ElevenLabs TTS API → StreamingResponse(mp3) → Browser plays
```

## Tech Stack

- **Backend**: FastAPI (Python) + ElevenLabs API
- **Frontend**: React + Vite + TypeScript + Tailwind CSS
- **Audio**: MediaRecorder (browser) + ffmpeg (server)

## License

MIT
