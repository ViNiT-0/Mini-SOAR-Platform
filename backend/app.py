import json
import os
import uuid
from datetime import datetime

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# -----------------------------
# CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "incidents.json")

connections = []

# -----------------------------
# Models
# -----------------------------
class IncidentCreate(BaseModel):
    raw_log: str


# -----------------------------
# Utility Functions
# -----------------------------
def load_data():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump([], f)

    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def calculate_risk(log: str):
    score = 0
    log_lower = log.lower()

    if "failed" in log_lower:
        score += 30
    if "malware" in log_lower:
        score += 40
    if "error" in log_lower:
        score += 10

    return min(score, 100)


# -----------------------------
# WebSocket
# -----------------------------
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connections.append(websocket)

    while True:
        await websocket.receive_text()


async def broadcast_update(data):
    for connection in connections:
        await connection.send_text(json.dumps(data))


# -----------------------------
# GET ALL INCIDENTS
# -----------------------------
@app.get("/incidents")
def get_incidents():
    return load_data()


# -----------------------------
# CREATE INCIDENT
# -----------------------------
@app.post("/incident")
async def create_incident(payload: IncidentCreate):

    incidents = load_data()

    risk_score = calculate_risk(payload.raw_log)

    new_incident = {
        "id": str(uuid.uuid4()),
        "time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        "raw_log": payload.raw_log,
        "risk_score": risk_score,
        "status": "Created"
    }

    incidents.append(new_incident)
    save_data(incidents)

    await broadcast_update(new_incident)

    return new_incident


# -----------------------------
# UPDATE STATUS
# -----------------------------
@app.post("/update-status")
async def update_status(data: dict):

    incidents = load_data()

    for incident in incidents:
        if incident["id"] == data["id"]:
            incident["status"] = data["status"]

            await broadcast_update(incident)
            break

    save_data(incidents)

    return {"message": "Status updated"}
