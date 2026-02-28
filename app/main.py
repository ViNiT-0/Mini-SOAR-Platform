from fastapi import FastAPI, WebSocket
from app.api import incidents, approval
from app.core.websocket_manager import manager

app = FastAPI()

app.include_router(incidents.router)
app.include_router(approval.router)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
