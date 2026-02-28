from fastapi import APIRouter
from app.core.redis import redis_client
import json

router = APIRouter()

@router.post("/incident/{incident_id}/approve")
def approve_incident(incident_id: str):
    data = redis_client.get(incident_id)
    incident = json.loads(data)

    incident["status"] = "Approved & Remediated"

    redis_client.set(incident_id, json.dumps(incident))
    return {"message": "Incident approved"}
