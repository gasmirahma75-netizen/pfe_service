import pytesseract
from pdf2image import convert_from_path
import re
import os

# --- CONFIGURATION DES CHEMINS ---
POPPLER_PATH = r"C:\poppler\poppler-25.12.0\Library\bin"
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

def clean_numeric_string(val):
    """Nettoie une chaîne pour la rendre compatible avec MySQL DECIMAL"""
    val = val.replace(" ", "")
    if "," in val and "." in val:
        val = val.replace(",", "")
    else:
        val = val.replace(",", ".")
    
    val = "".join(c for c in val if c.isdigit() or c == '.')
    
    if val.count('.') > 1:
        parts = val.split('.')
        val = "".join(parts[:-1]) + "." + parts[-1]
        
    return val if val else "0.000"

def process_contract(path):
    try:
        if not os.path.exists(path):
            return {"status": "error", "message": f"Fichier introuvable : {path}"}

        # 1. Conversion PDF en Images
        try:
            images = convert_from_path(path, dpi=250, poppler_path=POPPLER_PATH)
        except Exception as e:
            return {"status": "error", "message": f"Erreur Poppler : {str(e)}"}

        full_text = ""
        for img in images:
            full_text += pytesseract.image_to_string(img, lang='fra+eng') + " "

        clean_text = " ".join(full_text.split())

        # 2. EXTRACTION DES DATES
        dates = re.findall(r"(\d{2}[/.-]\d{2}[/.-]\d{4})", clean_text)

        # 3. EXTRACTION DU MONTANT
        final_montant = "0.000"
        regex_unite = r'(\d[\d\s,.]*)\s?(?:DT|TND|Dinars|Dinars Tunisiens)'
        match_unite = re.search(regex_unite, clean_text, re.I)

        if match_unite:
            final_montant = clean_numeric_string(match_unite.group(1))
        
        if final_montant == "0.000":
            regex_motcle = r'(?:montant|total|somme|prix).*?(\d[\d\s,.]*\d)'
            match_motcle = re.search(regex_motcle, clean_text, re.I)
            if match_motcle:
                final_montant = clean_numeric_string(match_motcle.group(1))

        # 4. EXTRACTION DE L'OBJET
        objet_match = re.search(r'(?:objet|nature du contrat|titre).*?:\s?([^.]*)', clean_text, re.I)
        objet_final = objet_match.group(1).strip() if objet_match else "Contrat de Maintenance"

        return {
            "status": "success",
            "objet": objet_final[:100],
            "direction": "La Poste Tunisienne",
            "montant": final_montant,
            "date_debut": dates[0] if len(dates) > 0 else "01/01/2026",
            "date_fin": dates[1] if len(dates) > 1 else "31/12/2026",
            "risk_score": 10
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}