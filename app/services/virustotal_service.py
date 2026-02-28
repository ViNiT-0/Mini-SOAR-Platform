import httpx
from app.core.config import VT_API_KEY

BASE_URL = "https://www.virustotal.com/api/v3"

headers = {
    "x-apikey": VT_API_KEY
}

async def check_ip(ip):
    url = f"{BASE_URL}/ip_addresses/{ip}"
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            stats = data["data"]["attributes"]["last_analysis_stats"]
            return stats
    return None

async def check_hash(hash_value):
    url = f"{BASE_URL}/files/{hash_value}"
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            stats = data["data"]["attributes"]["last_analysis_stats"]
            return stats
    return None
