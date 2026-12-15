# Hinglish Digital Twin Meeting Assistant (Full Mac M3 Edition)

Complete real-time Hinglish meeting twin with:
- **Hinglish Speech-to-Text** (`whisper-large-v3-turbo` via Groq)
- **Per-Client Isolated SQLite Memory Vault** (`src/memory_store.py`)
- **Green / Yellow / Red Decision Guardrails + Silent Escalation** (`src/guardrails.py`)
- **Apple Silicon (MPS) Voice Cloning** (`src/voice_clone.py` using Chatterbox TTS with macOS fallback)
- **Live Browser Control Console** (`http://127.0.0.1:8765` for One-Click Live Takeover, Camera Off fallback, and Tone Switch)
- **OBS-Ready Virtual Avatar Window** (`src/avatar_window.py`)
- **Structured Post-Meeting Notes + Subtext Radar + Follow-Up Draft**

## Run Locally on Mac M3
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m src.main
```
