def execute_playbook(incident):
    actions = []

    if incident.risk_score > 70:
        actions.append("Blocked IP")
        incident.status = "Auto-Remediated"

    else:
        incident.status = "Monitoring"

    return actions
