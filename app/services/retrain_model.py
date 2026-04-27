import spacy
from spacy.tokens import DocBin
import json
import mysql.connector

def prepare_training_data():
    # 1. Connexion à MySQL (Port 3308 comme corrigé précédemment)
    db = mysql.connector.connect(
        host="localhost", user="root", password="", database="pfe-poste", port=3308
    )
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT text_content, entities_json FROM training_data")
    records = cursor.fetchall()

    nlp = spacy.blank("fr") # On utilise la base française
    doc_bin = DocBin()

    for row in records:
        text = row['text_content']
        # On récupère le dictionnaire des corrections envoyées par Flutter
        entities_dict = json.loads(row['entities_json']) 
        
        doc = nlp.make_doc(text)
        ents = []
        
        for label, value in entities_dict.items():
            # On cherche où se trouve la valeur corrigée dans le texte brut
            start = text.find(str(value))
            if start != -1:
                end = start + len(str(value))
                span = doc.char_span(start, end, label=label.upper())
                if span:
                    ents.append(span)
        
        doc.ents = ents
        doc_bin.add(doc)

    # Sauvegarde du fichier pour spaCy
    doc_bin.to_disk("./train.spacy")
    print(f"✅ Fichier d'entraînement généré avec {len(records)} exemples.")

if __name__ == "__main__":
    prepare_training_data()