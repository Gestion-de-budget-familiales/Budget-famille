"""
User Model
Modèle d'utilisateur
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from models.database import Base
from datetime import datetime


class User(Base):
    """Modèle d'utilisateur pour Mobile Money"""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True)
    password_hash = Column(String(255), nullable=False)  # Mot de passe haché avec bcrypt
    provider = Column(String(50), nullable=False)  # MVola, Orange Money
    account_balance = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    risk_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convertir l'utilisateur en dictionnaire"""
        return {
            'id': self.id,
            'phone_number': self.phone_number,
            'name': self.name,
            'email': self.email,
            'provider': self.provider,
            'account_balance': self.account_balance,
            'is_active': self.is_active,
            'risk_score': self.risk_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
