from datetime import datetime

def compute_risk(data, confidence):
    score = 0
    # +40 si fin de contrat < 30 jours [cite: 622, 623]
    try:
        date_fin = datetime.strptime(data.get("date_fin"), "%Y-%m-%d")
        if (date_fin - datetime.now()).days < 30:
            score += 40
    except: pass

    # +20 si renouvellement automatique [cite: 624, 625]
    if data.get("renouvellement") is True:
        score += 20

    # +20 si confiance extraction basse (< 0.75) [cite: 626, 627]
    if confidence.get("global_score", 1.0) < 0.75:
        score += 20
    return score