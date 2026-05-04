import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import re
import os

# --- CONFIGURATION DES CHEMINS ---
# Assure-toi que ces chemins sont corrects sur ta machine
POPPLER_PATH = r"C:\poppler\poppler-25.12.0\Library\bin"
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

def clean_numeric_string(val):
    """Nettoie une chaîne pour extraire uniquement le montant réel."""
    if not val: return "0.000"
    # Supprime tout sauf les chiffres, les points et les virgules
    val = re.sub(r'[^\d,.]', '', val)
    # Si on a à la fois point et virgule (ex: 1.250,500), on normalise
    if ',' in val and '.' in val:
        val = val.replace('.', '')
    val = val.replace(',', '.')
    return val

def process_contract(path):
    try:
        if not os.path.exists(path):
            return {"status": "error", "message": f"Fichier introuvable : {path}"}

        # 1. GESTION MULTI-FORMAT (PDF ou IMAGE)
        full_text = ""
        if path.lower().endswith('.pdf'):
            try:
                images = convert_from_path(path, dpi=250, poppler_path=POPPLER_PATH)
                for img in images:
                    full_text += pytesseract.image_to_string(img, lang='fra+eng') + " "
            except Exception as e:
                return {"status": "error", "message": f"Erreur Poppler/PDF : {str(e)}"}
        else:
            img = Image.open(path)
            full_text = pytesseract.image_to_string(img, lang='fra+eng')

        # Nettoyage simple du texte pour faciliter la recherche Regex
        clean_text = " ".join(full_text.split())

        # 2. EXTRACTION AMÉLIORÉE

        # OBJET : Cherche après des mots clés et s'arrête avant les infos suivantes
        # OBJET : (Code inchangé)
        objet_pattern = r'(?:objet|titre|nature du contrat|concerne)\s*:?\s*(.*?)(?=\s(?:montant|direction|entre les soussignés|fait à|article|\.|\n))'
        objet_match = re.search(objet_pattern, clean_text, re.I)
        objet_final = objet_match.group(1).strip() if objet_match else "Objet non détecté"

        # --- PARTIE MONTANT MODIFIÉE ---
        # On utilise une regex qui capture les chiffres et TOUS les espaces/points entre eux
        # \d+(?:[\s.,]\d+)* -> capture un bloc de chiffres suivi de séparateurs et d'autres chiffres
        montant_pattern = r'(\d+(?:[\s.,]\d+)*)\s?(?:DT|TND|EUR|€|USD|\$|Dinars?|Dollars?|Euros?)'
        match_montant = re.search(montant_pattern, clean_text, re.I)
        
        if match_montant:
            # On récupère le bloc complet (ex: "3 000 000 DT")
            final_montant = match_montant.group(0).strip()
        else:
            final_montant = "0.000"
        # -------------------------------

        # DATES : (Code inchangé)
        dates = re.findall(r"(\d{2}[/.-]\d{2}[/.-]\d{4})", clean_text)
        
        # 3. STRUCTURE DE RÉPONSE
        return {
            "status": "success",
            "objet": objet_final[:150],
            "direction": "La Poste Tunisienne",
            "montant": final_montant, # Affichera "3 000 000 DT" au lieu de "3"
            "date_debut": dates[0] if len(dates) > 0 else "01/01/2026",
            "date_fin": dates[1] if len(dates) > 1 else "31/12/2026",
            "risk_score": 10,
            "raw_text_preview": clean_text[:200]
        }
    except Exception as e:
        return {"status": "error", "message": f"Erreur Pipeline : {str(e)}"}