"""
Service d'authentification
Gère le hachage et la vérification des mots de passe avec bcrypt
"""

# Importation des bibliothèques nécessaires
from passlib.context import CryptContext  # CryptContext: contexte pour gérer le hachage des mots de passe
from typing import Optional  # Optional: pour les paramètres optionnels
from sqlalchemy.orm import Session  # Session: pour interagir avec la base de données
from models.user import User  # User: modèle de données utilisateur

# Contexte de cryptage avec bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")  # Crée un contexte de cryptage utilisant l'algorithme bcrypt


def hash_password(password: str) -> str:
    """
    Hacher un mot de passe avec bcrypt
    
    Args:
        password: Mot de passe en clair
        
    Returns:
        Mot de passe haché
    """
    return pwd_context.hash(password)  # Hache le mot de passe en clair avec bcrypt et retourne le hash


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Vérifier un mot de passe
    
    Args:
        plain_password: Mot de passe en clair
        hashed_password: Mot de passe haché
        
    Returns:
        True si le mot de passe est correct, False sinon
    """
    return pwd_context.verify(plain_password, hashed_password)  # Vérifie si le mot de passe en clair correspond au hash et retourne le résultat


def authenticate_user(db: Session, phone_number: str, password: str) -> Optional[User]:
    """
    Authentifier un utilisateur par numéro de téléphone et mot de passe
    
    Args:
        db: Session de base de données
        phone_number: Numéro de téléphone de l'utilisateur
        password: Mot de passe en clair
        
    Returns:
        L'utilisateur si authentifié, None sinon
    """
    user = db.query(User).filter(User.phone_number == phone_number).first()  # Recherche l'utilisateur par numéro de téléphone dans la base de données
    if not user:  # Si aucun utilisateur trouvé avec ce numéro
        return None  # Retourne None pour indiquer l'échec
    if not verify_password(password, user.password_hash):  # Vérifie si le mot de passe correspond au hash stocké
        return None  # Retourne None si le mot de passe est incorrect
    return user  # Retourne l'utilisateur si l'authentification réussit


def create_user(db: Session, phone_number: str, name: str, email: Optional[str], 
                password: str, provider: str) -> User:
    """
    Créer un nouvel utilisateur avec mot de passe haché
    
    Args:
        db: Session de base de données
        phone_number: Numéro de téléphone
        name: Nom de l'utilisateur
        email: Email (optionnel)
        password: Mot de passe en clair
        provider: Fournisseur (MVola, Orange Money)
        
    Returns:
        L'utilisateur créé
    """
    # Vérifier si l'utilisateur existe déjà
    existing_user = db.query(User).filter(User.phone_number == phone_number).first()  # Recherche si un utilisateur avec ce numéro existe déjà
    if existing_user:  # Si un utilisateur existe déjà
        raise ValueError("Ce numéro de téléphone est déjà enregistré")  # Lève une erreur pour empêcher la duplication
    
    # Hacher le mot de passe
    password_hash = hash_password(password)  # Hache le mot de passe avant de le stocker
    
    # Créer l'utilisateur
    new_user = User(  # Crée une nouvelle instance du modèle User
        phone_number=phone_number,  # Définit le numéro de téléphone
        name=name,  # Définit le nom de l'utilisateur
        email=email,  # Définit l'email (peut être None)
        password_hash=password_hash,  # Définit le mot de passe haché
        provider=provider,  # Définit le fournisseur de service
        account_balance=0.0,  # Initialise le solde à 0
        is_active=True,  # Active le compte par défaut
        risk_score=0.0  # Initialise le score de risque à 0
    )
    
    db.add(new_user)  # Ajoute le nouvel utilisateur à la session de base de données
    db.commit()  # Valide les changements dans la base de données
    db.refresh(new_user)  # Rafraîchit l'objet pour obtenir les valeurs générées (comme l'ID)
    
    return new_user  # Retourne l'utilisateur créé
