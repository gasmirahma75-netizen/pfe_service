from sqlalchemy import Column, Integer, String, Decimal, Date, ForeignKey, Text, Boolean, TIMESTAMP
from sqlalchemy.sql import func
from .database import Base

class Contract(Base):
    __tablename__ = "contracts" # Nom de la table dans MySQL [cite: 80]
    id = Column(Integer, primary_key=True, index=True)
    contract_number = Column(String(100)) # Numéro du contrat [cite: 84]
    end_date = Column(Date) # Date d'échéance [cite: 85]
    amount = Column(Decimal(15, 2)) # Montant [cite: 86]
    status = Column(String(50)) # État du contrat [cite: 87]

class Alert(Base):
    __tablename__ = "alerts" # Table des alertes [cite: 89]
    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id")) # Lien avec le contrat [cite: 94]
    type = Column(String(100)) # Type d'alerte (EXPIRATION, etc.) [cite: 95]
    message = Column(Text) # Message descriptif [cite: 96]
    created_at = Column(TIMESTAMP, server_default=func.now()) # Date de création [cite: 97]
    is_read = Column(Boolean, default=False) # Statut de lecture [cite: 98]
    # Ajoute ceci dans models.py
class TrainingData(Base):
    __tablename__ = "training_data"
    id = Column(Integer, primary_key=True, index=True)
    text_content = Column(Text)  # Le texte complet extrait par l'OCR
    entities_json = Column(Text) # Les corrections au format JSON (ex: {"montant": "5000"})
    created_at = Column(TIMESTAMP, server_default=func.now())