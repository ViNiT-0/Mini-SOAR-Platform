def calculate_risk(iocs, log):
    score = 0

    for ioc in iocs:
        if "192.168" not in ioc:
            score += 20

    if "failed login" in log.lower():
        score += 30

    if "malware" in log.lower():
        score += 40

    return min(score, 100)
