from pydantic import BaseModel
from datetime import date, datetime
from typing import List, Optional

# Pour l'affichage d'une alerte
class AlertSchema(BaseModel):
    id: int
    type: str
    message: str
    is_read: bool

    class Config:
        from_attributes = True

# Pour l'analyse d'un contrat (Entrée)
class ContractAnalyze(BaseModel):
    contract_number: str
    end_date: str # Format "YYYY-MM-DD"
    amount: float
    # Ajoute ceci dans schemas.py
class FeedbackCreate(BaseModel):
    text_content: str
    corrected_entities: dict
    
