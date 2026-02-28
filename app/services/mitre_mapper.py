def map_mitre(log):
    tags = []

    if "failed login" in log.lower():
        tags.append("T1110 - Brute Force")

    if "powershell" in log.lower():
        tags.append("T1059 - Command Execution")

    if "http" in log.lower():
        tags.append("T1071 - C2 Communication")

    return tags
