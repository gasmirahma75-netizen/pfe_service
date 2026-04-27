import os
import shutil
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel, EmailStr
from fastapi.middleware.cors import CORSMiddleware
from passlib.context import CryptContext
import mysql.connector
# Si database.py est dans le même dossier que main.py
from .database import get_connection, save_contract_to_db
from .pipeline import process_contract
app = FastAPI(title="IA Audit System - La Poste Tunisienne")

# Sécurité pour le hachage des mots de passe
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Activation des CORS pour Flutter
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Exemple de connexion dans ton FastAPI
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="contracts_ai",
    port=3308  # <--- TRÈS IMPORTANT : Doit être 3308
)
# --- SCHÉMAS DE VALIDATION ---
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# --- ROUTES AUTHENTIFICATION ---

@app.post("/api/register", status_code=201)
def register_user(user: UserCreate):
    conn = get_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Erreur connexion base de données")
    
    try:
        cursor = conn.cursor()
        # 1. Vérifier si l'email existe déjà
        cursor.execute("SELECT id FROM users WHERE email = %s", (user.email,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Email déjà enregistré")
        
        # 2. Insérer le nouvel utilisateur
        hashed_pwd = pwd_context.hash(user.password)
        sql = "INSERT INTO users (username, email, password, role) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (user.username, user.email, hashed_pwd, user.role))
        conn.commit()
        return {"message": "Utilisateur créé avec succès"}
    finally:
        conn.close()

@app.post("/api/login")
def login_user(user: UserLogin):
    conn = get_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Erreur connexion base de données")
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, password, role FROM users WHERE email = %s", (user.email,))
        db_user = cursor.fetchone() # Retourne un dictionnaire grâce à DictCursor

        if not db_user or not pwd_context.verify(user.password, db_user['password']):
            raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect")
        
        return {
            "status": "success",
            "user": {
                "id": db_user['id'], 
                "username": db_user['username'], 
                "role": db_user['role']
            }
        }
    finally:
        conn.close()

# --- ROUTES IA & CONTRATS ---

@app.post("/api/extract-text")
async def extract_text(file: UploadFile = File(...)):
    try:
        upload_dir = "uploads"
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)

        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Appel du pipeline intelligent
        result = process_contract(file_path)

        if os.path.exists(file_path):
            os.remove(file_path)
            
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/save-contract")
async def save_contract(data: dict):
    # On utilise ta fonction save_contract_to_db de database.py
    success = save_contract_to_db(
        nom=data.get('objet'),
        montant=data.get('montant', 0.0),
        score=data.get('risk_score', 0),
        direction=data.get('direction', 'Inconnue')
    )
    
    if success:
        return {"status": "success", "message": "Contrat enregistré en MySQL"}
    raise HTTPException(status_code=500, detail="Échec de l'enregistrement")