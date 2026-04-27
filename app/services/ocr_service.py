import pytesseract
from pdf2image import convert_from_path

def extract_text(file_path):
    # Gestion PDF scanné/image via OCR [cite: 573]
    images = convert_from_path(file_path, dpi=200)
    text = " ".join([pytesseract.image_to_string(img, lang='fra') for img in images])
    return text