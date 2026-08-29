from database.connection import get_connection
from models.categorie import Categorie

class CategorieController:
    @staticmethod
    def ajouter_categorie(nom, type_categorie, user_id=None):
        if not nom or not type_categorie:
            return False, "Le nom et le type sont obligatoires."
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return False, "Utilisateur non connecté."
        
        conn = get_connection()
        if not conn:
            return False, "Erreur de connexion."
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO T_Categorie (NomCategorie, TypeCategorie, Couleur, ID_Utilisateur) VALUES (%s, %s, %s, %s)",
            (nom.strip(), type_categorie, "#000000", uid)
        )
        conn.commit()
        cursor.close(); conn.close()
        return True, f"Catégorie '{nom}' ajoutée."
    
    @staticmethod
    def lister_categories(type_filtre=None, user_id=None):
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return []
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        if type_filtre:
            cursor.execute("SELECT * FROM T_Categorie WHERE ID_Utilisateur = %s AND TypeCategorie = %s ORDER BY NomCategorie", (uid, type_filtre))
        else:
            cursor.execute("SELECT * FROM T_Categorie WHERE ID_Utilisateur = %s ORDER BY NomCategorie", (uid,))
        rows = cursor.fetchall()
        cursor.close(); conn.close()
        return [Categorie(r["ID_Categorie"], r["NomCategorie"], r["TypeCategorie"], r["Couleur"], r["ID_Utilisateur"]) for r in rows]
    
    @staticmethod
    def supprimer_categorie(categorie_id, user_id=None):
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return False, "Utilisateur non connecté."
        conn = get_connection()
        if not conn:
            return False, "Erreur de connexion."
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM T_Transaction WHERE ID_Categorie = %s", (categorie_id,))
        if cursor.fetchone()[0] > 0:
            cursor.close(); conn.close()
            return False, "Impossible de supprimer : catégorie utilisée dans des transactions."
        cursor.execute("DELETE FROM T_Categorie WHERE ID_Categorie = %s AND ID_Utilisateur = %s", (categorie_id, uid))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close(); conn.close()
        return (True, "Catégorie supprimée.") if deleted > 0 else (False, "Catégorie introuvable.")
