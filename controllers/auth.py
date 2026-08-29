"""
Contrôleur d'authentification
Gère l'inscription et la connexion des utilisateurs
"""

# Importation des composants FastAPI nécessaires pour créer les routes API
from fastapi import APIRouter, Depends, HTTPException, status  # APIRouter: créer les routes, Depends: injection de dépendances, HTTPException: gestion erreurs, status: codes HTTP
from sqlalchemy.orm import Session  # Session: pour interagir avec la base de données
from datetime import datetime, timedelta  # datetime: manipulation dates, timedelta: calcul durées
from typing import Optional  # Optional: pour les paramètres optionnels

# Importation des modules locaux de l'application
from app.core.database import get_db  # get_db: fonction pour obtenir une session de base de données
from app.schemas.auth import UserRegister, UserLogin, Token, UserResponse  # Schémas Pydantic pour validation des données
from app.services.auth_service import create_user, authenticate_user  # Services métier pour l'authentification
from jose import JWTError, jwt  # JWTError: gestion erreurs JWT, jwt: création et vérification tokens JWT
from passlib.context import CryptContext  # CryptContext: contexte pour le hachage des mots de passe

# Configuration JWT - Clé secrète pour signer les tokens (à remplacer par une vraie clé en production)
SECRET_KEY = "votre_cle_secrete_tres_longue_et_securisee"  # Clé secrète utilisée pour encoder/décoder les tokens JWT
ALGORITHM = "HS256"  # Algorithme de hashage utilisé pour JWT (HMAC avec SHA-256)
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # Durée de validité du token d'accès en minutes

# Création du routeur FastAPI pour gérer les routes d'authentification
router = APIRouter()  # Instance du routeur qui regroupe tous les endpoints d'auth


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Créer un token JWT
    
    Args:
        data: Données à encoder dans le token
        expires_delta: Durée d'expiration optionnelle
        
    Returns:
        Token JWT encodé
    """
    to_encode = data.copy()  # Copie les données pour ne pas modifier l'original
    if expires_delta:  # Si une durée d'expiration personnalisée est fournie
        expire = datetime.utcnow() + expires_delta  # Calcule la date d'expiration avec la durée personnalisée
    else:  # Sinon, utilise la durée par défaut de 15 minutes
        expire = datetime.utcnow() + timedelta(minutes=15)  # Calcule la date d'expiration par défaut
    to_encode.update({"exp": expire})  # Ajoute la date d'expiration aux données à encoder
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)  # Encode les données en token JWT avec la clé secrète
    return encoded_jwt  # Retourne le token JWT encodé


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)  # Décorateur: crée route POST /register, retourne UserResponse, code 201 si succès
def register(user: UserRegister, db: Session = Depends(get_db)):  # Fonction d'inscription: user=données validées, db=session injectée automatiquement
    """
    Inscrire un nouvel utilisateur
    
    Args:
        user: Données d'inscription
        db: Session de base de données
        
    Returns:
        Utilisateur créé (sans mot de passe)
    """
    try:  # Bloc try pour gérer les erreurs potentielles
        new_user = create_user(  # Appelle le service pour créer l'utilisateur
            db=db,  # Passe la session de base de données
            phone_number=user.phone_number,  # Numéro de téléphone depuis les données d'inscription
            name=user.name,  # Nom depuis les données d'inscription
            email=user.email,  # Email depuis les données d'inscription
            password=user.password,  # Mot de passe depuis les données d'inscription (sera haché)
            provider=user.provider  # Fournisseur depuis les données d'inscription
        )
        return new_user  # Retourne l'utilisateur créé au client
    except ValueError as e:  # Capture les erreurs de validation (ex: numéro déjà existant)
        raise HTTPException(  # Lève une exception HTTP pour informer le client
            status_code=status.HTTP_400_BAD_REQUEST,  # Code 400: mauvaise requête
            detail=str(e)  # Message d'erreur détaillé
        )
    except Exception as e:  # Capture toutes les autres erreurs imprévues
        raise HTTPException(  # Lève une exception HTTP pour informer le client
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,  # Code 500: erreur serveur
            detail="Erreur lors de la création de l'utilisateur"  # Message d'erreur générique
        )


@router.post("/login", response_model=Token)  # Décorateur: crée route POST /login, retourne Token
def login(user_credentials: UserLogin, db: Session = Depends(get_db)):  # Fonction de connexion: credentials=identifiants validés, db=session injectée
    """
    Connecter un utilisateur
    
    Args:
        user_credentials: Identifiants de connexion
        db: Session de base de données
        
    Returns:
        Token JWT d'accès
    """
    user = authenticate_user(  # Appelle le service pour authentifier l'utilisateur
        db=db,  # Passe la session de base de données
        phone_number=user_credentials.phone_number,  # Numéro de téléphone depuis les identifiants
        password=user_credentials.password  # Mot de passe depuis les identifiants
    )
    
    if not user:  # Si l'authentification a échoué (utilisateur non trouvé ou mauvais mot de passe)
        raise HTTPException(  # Lève une exception HTTP pour informer le client
            status_code=status.HTTP_401_UNAUTHORIZED,  # Code 401: non autorisé
            detail="Numéro de téléphone ou mot de passe incorrect",  # Message d'erreur
            headers={"WWW-Authenticate": "Bearer"},  # En-tête standard pour l'authentification
        )
    
    if not user.is_active:  # Si le compte utilisateur est désactivé
        raise HTTPException(  # Lève une exception HTTP pour informer le client
            status_code=status.HTTP_403_FORBIDDEN,  # Code 403: accès interdit
            detail="Compte utilisateur désactivé"  # Message d'erreur
        )
    
    # Créer le token d'accès
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)  # Calcule la durée d'expiration (30 minutes)
    access_token = create_access_token(  # Appelle la fonction pour créer le token JWT
        data={"sub": user.phone_number, "user_id": user.id},  # Données à encoder: numéro téléphone et ID utilisateur
        expires_delta=access_token_expires  # Durée de validité du token
    )
    
    return {"access_token": access_token, "token_type": "bearer"}  # Retourne le token et son type au client
