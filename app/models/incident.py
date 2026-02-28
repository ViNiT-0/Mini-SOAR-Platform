from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class Incident(BaseModel):
    id: str
    raw_log: str
    iocs: Optional[List[str]] = []
    risk_score: Optional[int] = 0
    severity: Optional[str] = "Low"
    mitre_tags: Optional[List[str]] = []
    status: Optional[str] = "Created"
    created_at: datetime = datetime.utcnow()
