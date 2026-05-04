import os
import shutil
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel, EmailStr
from fastapi.middleware.cors import CORSMiddleware
from passlib.context import CryptContext
import mysql.connector

# Imports de vos fichiers locaux
from .database import get_connection, save_contract_to_db
from .pipeline import process_contract

app = FastAPI(title="IA Audit System - La Poste Tunisienne")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- CONNEXION GLOBALE ---
# Utilisée pour vérifier la disponibilité du service au démarrage
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="contracts_ai",
    port=3308  # Port spécifique à votre configuration
)

# --- SCHÉMAS ---
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Schéma nécessaire pour la route de modification
class UserUpdate(BaseModel):
    nom: str
    email: str

# --- ROUTES ---

@app.post("/api/extract-text")
async def extract_text(file: UploadFile = File(...)):
    try:
        # On enregistre temporairement le fichier reçu de Node.js[cite: 11]
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Appel du pipeline d'extraction (OCR + Regex)[cite: 11, 12]
        result = process_contract(temp_path)

        # Nettoyage de la copie temporaire
        if os.path.exists(temp_path):
            os.remove(temp_path)
            
        return result 
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/save-contract")
async def save_contract(data: dict):
    # On extrait les valeurs du dictionnaire envoyé par Flutter
    success = save_contract_to_db(
        nom=data.get('objet'),
        montant=data.get('montant'),
        score=data.get('risk_score', 10),
        direction=data.get('direction'),
        date_debut=data.get('date_debut'),
        date_fin=data.get('date_fin')
    )
    
    if success:
        return {"status": "success", "message": "Contrat enregistré"}
    
    raise HTTPException(status_code=500, detail="Erreur SQL")

# --- NOUVELLES ROUTES POUR L'INTERFACE GESTION UTILISATEURS ---

@app.get("/api/users")
async def get_users():
    db = get_connection()
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id, nom_complet, email, role FROM users")
        return cursor.fetchall()
    finally:
        db.close()

@app.delete("/api/users/{user_id}")
async def delete_user(user_id: int):
    db = get_connection()
    try:
        cursor = db.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        db.commit()
        return {"status": "success"}
    finally:
        db.close()

@app.put("/api/users/{user_id}")
async def update_user(user_id: int, user: UserUpdate):
    db = get_connection()
    try:
        cursor = db.cursor()
        cursor.execute("UPDATE users SET _complet = %s, email = %s WHERE id = %s", (user.nom_complet, user.email, user_id))
        db.commit()
        return {"status": "success"}
    finally:
        db.close()