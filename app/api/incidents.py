from fastapi import APIRouter
from uuid import uuid4
from app.models.incident import Incident
from app.core.redis import redis_client
from app.tasks.worker import process_incident
import json

router = APIRouter()

@router.post("/incident")
def create_incident(raw_log: str):
    incident_id = str(uuid4())

    incident = Incident(id=incident_id, raw_log=raw_log)
    redis_client.set(incident_id, incident.json())

    process_incident.delay(incident_id)

    return {"incident_id": incident_id}
