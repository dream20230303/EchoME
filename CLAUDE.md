# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

EchoMe is a voice cloning and text-to-speech web app. Users record audio samples via browser microphone, the backend clones their voice through a TTS provider, then synthesizes speech from text input using that cloned voice.

## Commands

### Quick start
```bash
make install          # install backend (uv sync) + frontend (npm install)
cp .env.example .env  # configure ELEVENLABS_API_KEY (or configure MiMo via UI in frontend_new)
make dev              # run backend + frontend dev servers concurrently
```

### Backend (Python 3.14, FastAPI)
```bash
cd backend
uv sync                                                  # install dependencies
uv run uvicorn app.main:app --reload --port 8000         # dev server with hot reload
```

### Frontend (React + Vite + TypeScript)
```bash
cd frontend
npm install
npm run dev       # Vite dev server on :5173 (proxies /api -> :8000)
npm run build     # tsc -b && vite build
npm run lint      # ESLint (frontend/ only; frontend_new/ has no lint config)
```

No test framework is configured in the project.

## Architecture

### Two frontend directories
- `frontend/` — original version, ESLint configured, no provider settings UI
- `frontend_new/` — adds a ProviderSettings component for switching TTS providers at runtime (MiMo, ElevenLabs, OpenAI-compatible). Uses the same backend API.

Both use Vite's `/api` proxy to the backend. Both run on port 5173 (only one at a time).

### Backend layout (`backend/app/`)
```
main.py              # FastAPI app, CORS, lifespan, mounts routers
config.py            # pydantic-settings from .env
storage/
  store.py           # JSON file-based persistence (voices.json, settings.json)
  voices/{id}/samples/  # audio files on disk
routers/
  voices.py          # CRUD voices, upload samples, trigger clone
  synthesize.py      # POST /synthesize — text to speech
  settings.py        # GET/PUT provider configuration
  audio.py           # serve sample audio files
services/
  voice_service.py   # save samples, convert webm->mp3 via ffmpeg
  audio_utils.py     # ffmpeg wrappers (convert_to_mp3, convert_to_wav, get_duration)
  providers/
    base.py          # TTSProvider ABC: clone_voice(), synthesize(), delete_voice(), needs_clone_step()
    elevenlabs.py    # needs_clone_step=True, returns MP3
    mimo.py          # needs_clone_step=False, sends ref audio as base64, returns WAV
    __init__.py      # get_provider() factory with name->class registry
    current.py       # current_provider() reads settings.json, returns configured provider
```

### Provider strategy pattern
`TTSProvider` (base.py) defines the interface. Key distinction: providers where `needs_clone_step()` is True (ElevenLabs) require an explicit clone call before synthesis; providers where it's False (MiMo) send reference audio inline with each synthesis request. `current_provider()` in `current.py` reads the active provider from settings and instantiates it.

### Legacy services
`clone_service.py` and `tts_service.py` are legacy ElevenLabs-only implementations predating the provider abstraction. The provider classes in `services/providers/` are the current approach.

### API endpoints
All under `/api` prefix. Key flow: `POST /voices` (upload samples) → `POST /voices/{id}/clone` (if needed) → `POST /synthesize` (text → audio stream). `GET/PUT /settings` manages provider config at runtime.

### Storage
No database — runtime state is JSON files in `backend/storage/` (gitignored). Audio samples stored as files. This is created automatically by the lifespan handler in main.py.
