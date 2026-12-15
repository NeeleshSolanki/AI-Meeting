import threading
import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel


class ContextPayload(BaseModel):
    client_id: str = None
    audience_mode: str = None


def start_control_server(state, port: int = 8765):
    app = FastAPI(title="Digital Twin Control Console")

    @app.get("/")
    def index():
        return FileResponse("web/index.html")

    @app.get("/api/state")
    def get_state():
        return state.snapshot()

    @app.post("/api/takeover")
    def toggle_takeover():
        paused = state.toggle_pause()
        return {"is_paused": paused}

    @app.post("/api/camera")
    def toggle_camera():
        cam = state.toggle_camera()
        return {"camera_enabled": cam}

    @app.post("/api/context")
    def set_context(payload: ContextPayload):
        state.set_context(client_id=payload.client_id, audience_mode=payload.audience_mode)
        return state.snapshot()

    def run_uvicorn():
        uvicorn.run(app, host="127.0.0.1", port=port, log_level="error")

    t = threading.Thread(target=run_uvicorn, daemon=True)
    t.start()
