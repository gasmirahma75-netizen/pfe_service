from fastapi import FastAPI, UploadFile, File
from transformers import pipeline
import shutil, os
from app.pipeline import process_contract

app = FastAPI()
# Initialisation du modèle (Étape 1.3) [cite: 576]
generator = pipeline("text2text-generation", model="google/flan-t5-base")

@app.post("/extract") # Endpoint exact [cite: 329]
async def extract_contract(file: UploadFile = File(...)):
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # Lancement du pipeline modulaire
        result = process_contract(temp_path, generator)
        return result
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)