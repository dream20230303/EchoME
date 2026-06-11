# EchoMe

> Listen with your own voice.

EchoMe lets you clone your voice and listen to any text read aloud in your own voice. Record audio samples via browser microphone, the backend clones your voice through a TTS provider, then synthesizes speech from text input.

## Quick Start

### Docker (Recommended)

```bash
# 1. Clone and configure
git clone <repo-url>
cd EchoMe
cp .env.example .env
# Edit .env and set ELEVENLABS_API_KEY (if using ElevenLabs)

# 2. Build and run
make docker-build
make docker-dev
# Open http://localhost:8080
```

### Local Development

```bash
# Install dependencies
make install          # uv sync + npm install
cp .env.example .env  # configure API keys

# Run backend + frontend dev servers
make dev
# Backend: http://localhost:8000
# Frontend: http://localhost:5173
```

**Prerequisites**: Python 3.12+, Node.js 20+, ffmpeg, [uv](https://docs.astral.sh/uv/)

## Usage

1. Open the app in browser
2. Record your voice (2-3 samples, 10+ seconds each)
3. Click "Clone Voice" to create a voice model
4. Enter text and click "Speak" to hear it in your own voice

## TTS Providers

EchoMe supports multiple TTS providers, switchable at runtime via the UI:

| Provider | Clone Step | Format | Notes |
|----------|-----------|--------|-------|
| **MiMo** | Not needed | WAV | Sends reference audio inline, no API key required |
| **ElevenLabs** | Required | MP3 | High quality voice cloning, requires API key |
| **OpenAI-compatible** | Configurable | MP3 | Any OpenAI-compatible TTS endpoint |

## Architecture

```
┌─────────────────────────────────────────────────────┐
│  Browser                                            │
│  ┌──────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ Mic Rec  │→ │ Voice Clone  │→ │ Text-to-Speech│  │
│  │ (webm)   │  │              │  │              │  │
│  └──────────┘  └──────────────┘  └──────────────┘  │
└──────────────────────┬──────────────────────────────┘
                       │ /api (nginx reverse proxy)
┌──────────────────────┴──────────────────────────────┐
│  FastAPI Backend                                    │
│  ┌──────────┐  ┌────────────┐  ┌────────────────┐  │
│  │ voices   │→ │ providers/ │→ │ TTS Provider   │  │
│  │ router   │  │ current.py │  │ (MiMo/ElevenLabs)│ │
│  └──────────┘  └────────────┘  └────────────────┘  │
└─────────────────────────────────────────────────────┘
```

## Project Structure

```
EchoMe/
├── backend/                # Python FastAPI backend
│   └── app/
│       ├── routers/        # API endpoints
│       ├── services/
│       │   └── providers/  # TTS provider implementations
│       └── storage/        # JSON file-based persistence
├── frontend_new/           # React frontend (current)
├── frontend/               # React frontend (legacy)
├── Dockerfile              # Multi-stage Docker build
├── docker-compose.yml      # Production + dev services
└── nginx.conf              # Reverse proxy config
```

## Docker Commands

```bash
make docker-build   # Build image
make docker-dev     # Start dev mode (hot-reload)
make docker-prod    # Start production mode
```

Dev mode mounts source code into the container — Python changes are picked up automatically by uvicorn `--reload`.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/voices` | Create voice + upload samples |
| `POST` | `/api/voices/{id}/clone` | Clone voice (ElevenLabs) |
| `POST` | `/synthesize` | Text → speech audio |
| `GET` | `/api/voices` | List all voices |
| `GET`/`PUT` | `/api/settings` | Provider configuration |
| `GET` | `/api/health` | Health check |

## License

MIT
