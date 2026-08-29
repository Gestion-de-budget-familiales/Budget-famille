import bcrypt
from database.connection import get_connection
from models.user import User

class AuthController:
    @staticmethod
    def s_inscrire(nom, prenom, email, password):
        if not nom or not prenom or not email or not password:
            return False, "Tous les champs sont obligatoires."
        if len(password) < 4:
            return False, "Le mot de passe doit contenir au moins 4 caractères."
        
        conn = get_connection()
        if not conn:
            return False, "Impossible de se connecter à la base de données."
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT ID_Utilisateur FROM T_Utilisateur WHERE Email = %s", (email,))
        if cursor.fetchone():
            cursor.close(); conn.close()
            return False, "Cet email est déjà utilisé."
        
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        cursor.execute(
            "INSERT INTO T_Utilisateur (Nom, Prenom, Email, MotDePasseHash) VALUES (%s, %s, %s, %s)",
            (nom, prenom, email, hashed)
        )
        conn.commit()
        cursor.close(); conn.close()
        return True, "Compte créé avec succès."
    
    @staticmethod
    def se_connecter(email, password):
        if not email or not password:
            return False, "Veuillez remplir tous les champs."
        
        conn = get_connection()
        if not conn:
            return False, "Impossible de se connecter à la base de données."
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM T_Utilisateur WHERE Email = %s", (email,))
        row = cursor.fetchone()
        cursor.close(); conn.close()
        
        if not row:
            return False, "Email ou mot de passe incorrect."
        
        if bcrypt.checkpw(password.encode("utf-8"), row["MotDePasseHash"].encode("utf-8")):
            user = User(row["ID_Utilisateur"], row["Nom"], row["Prenom"], row["Email"], row["MotDePasseHash"], row["DateCreation"])
            return True, user
        return False, "Email ou mot de passe incorrect."
