import re

IP_REGEX = r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b"
DOMAIN_REGEX = r"\b[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b"
HASH_REGEX = r"\b[a-fA-F0-9]{32,64}\b"

def extract_iocs(log: str):
    iocs = set()
    iocs.update(re.findall(IP_REGEX, log))
    iocs.update(re.findall(DOMAIN_REGEX, log))
    iocs.update(re.findall(HASH_REGEX, log))
    return list(iocs)
