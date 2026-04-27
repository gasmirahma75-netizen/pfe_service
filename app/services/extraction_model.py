import json

def extract_fields(text, generator):
    # Extraction pure sans règles métier [cite: 591]
    prompt = f"Extract as JSON: client_name, date_debut, date_fin, montant, renouvellement, direction, nb_interventions. Context: {text[:2000]}"
    output = generator(prompt)[0]["generated_text"]
    try:
        return json.loads(output)
    except:
        return {"raw": output}