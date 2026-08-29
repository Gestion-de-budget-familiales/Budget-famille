from database.connection import get_connection
from models.budget import Budget

class BudgetController:
    @staticmethod
    def ajouter_budget(montant_plafond, periode, categorie_id, user_id=None):
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return False, "Utilisateur non connecté."
        try:
            mp = float(montant_plafond)
            if mp <= 0:
                return False, "Le plafond doit être positif."
        except ValueError:
            return False, "Montant invalide."
        conn = get_connection()
        if not conn:
            return False, "Erreur de connexion."
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO T_Budget (MontantPlafond, Periode, ID_Categorie, ID_Utilisateur) VALUES (%s, %s, %s, %s)",
            (mp, periode, categorie_id, uid)
        )
        conn.commit()
        cursor.close(); conn.close()
        return True, "Budget défini."
    
    @staticmethod
    def lister_budgets(user_id=None):
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return []
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT b.*, c.NomCategorie
            FROM T_Budget b
            JOIN T_Categorie c ON b.ID_Categorie = c.ID_Categorie
            WHERE b.ID_Utilisateur = %s
        """, (uid,))
        rows = cursor.fetchall()
        cursor.close(); conn.close()
        return [Budget(r["ID_Budget"], r["MontantPlafond"], r["Periode"], r["ID_Categorie"], r["ID_Utilisateur"]) for r in rows]
