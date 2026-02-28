from celery import Celery
from app.core.config import REDIS_URL
from app.services.ioc_extractor import extract_iocs
from app.services.risk_engine import calculate_risk
from app.services.mitre_mapper import map_mitre
from app.services.playbook_engine import execute_playbook
from app.core.redis import redis_client
import json
from app.services.virustotal_service import check_ip, check_hash
import asyncio

celery = Celery(__name__, broker=REDIS_URL)

@celery.task
def process_incident(incident_id):
    data = redis_client.get(incident_id)
    incident = json.loads(data)

    iocs = extract_iocs(incident["raw_log"])
    incident["iocs"] = iocs

    score = calculate_risk(iocs, incident["raw_log"])
    incident["risk_score"] = score

    incident["mitre_tags"] = map_mitre(incident["raw_log"])

    actions = execute_playbook(type("obj", (object,), incident))

    redis_client.set(incident_id, json.dumps(incident))

@celery.task
def process_incident(incident_id):
    data = redis_client.get(incident_id)
    incident = json.loads(data)

    iocs = extract_iocs(incident["raw_log"])
    incident["iocs"] = iocs

    vt_results = {}

    for ioc in iocs:
        if "." in ioc and not ioc.endswith(".com"):
            result = asyncio.run(check_ip(ioc))
            if result:
                vt_results[ioc] = result
                if result["malicious"] > 0:
                    incident["risk_score"] += 30

        if len(ioc) in [32, 64]:
            result = asyncio.run(check_hash(ioc))
            if result:
                vt_results[ioc] = result
                if result["malicious"] > 0:
                    incident["risk_score"] += 40

    incident["virustotal"] = vt_results

    incident["mitre_tags"] = map_mitre(incident["raw_log"])
    incident["risk_score"] = min(incident["risk_score"], 100)

    redis_client.set(incident_id, json.dumps(incident))
