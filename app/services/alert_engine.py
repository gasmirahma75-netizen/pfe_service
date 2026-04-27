def generate_alerts(data, risk_score):
    alerts = []
    # Alerte fin proche [cite: 635, 636]
    # Alerte haut risque (si score > 70) [cite: 637, 638]
    if risk_score > 70:
        alerts.append("Contrat à haut risque")
    return alerts