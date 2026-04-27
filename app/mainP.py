from fastapi import FastAPI, UploadFile, File, HTTPException
import shutil
import os
from paddleocr import PaddleOCR
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
from pdf2image import convert_from_path
import numpy as np
import json

app = FastAPI()

# --- INITIALISATION DES MODÈLES (Une seule fois au démarrage) ---
# Initialisation de l'OCR 
ocr = PaddleOCR(use_angle_cls=True, lang="fr")

# Initialisation de l'IA (Flan-T5) [cite: 176, 177]
model_name = "google/flan-t5-base"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
generator = pipeline("text2text-generation", model=model, tokenizer=tokenizer, max_length=512)

# --- FONCTIONS UTILITAIRES (Issues de votre Colab) ---

async def get_text_from_pdf(pdf_path):
    """Pipeline OCR: PDF -> Images -> Texte [cite: 153, 157]"""
    pages = convert_from_path(pdf_path, dpi=200)
    full_text = ""
    for page in pages:
        # Conversion PIL image en array pour PaddleOCR [cite: 129]
        result = ocr.ocr(np.array(page), cls=True)
        for line in result:
            for word in line:
                full_text += word[1][0] + " "
    return full_text

def extract_with_ai(text):
    """Utilise Flan-T5 pour structurer les données en JSON [cite: 202, 207]"""
    prompt = f"Extrait les informations suivantes (nom client, date début, montant) du texte suivant et réponds en JSON : {text[:2500]}"
    output = generator(prompt)[0]["generated_text"]
    try:
        return json.loads(output)
    except:
        return {"raw_extraction": output}

# --- POINT DE TERMINAISON API ---

@app.post("/analyze-contract")
async def analyze_contract(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Le fichier doit être un PDF")

    # 1. Sauvegarde temporaire du fichier [cite: 332]
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        # 2. Exécution du Pipeline [cite: 231, 238]
        raw_text = await get_text_from_pdf(temp_path)
        extracted_data = extract_with_ai(raw_text)

        return {
            "filename": file.filename,
            "data": extracted_data,
            "status": "success"
        }
    finally:
        # Nettoyage
        if os.path.exists(temp_path):
            os.remove(temp_path)