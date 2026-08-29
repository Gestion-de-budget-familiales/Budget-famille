from database.connection import get_connection
from models.compte import Compte

class CompteController:
    @staticmethod
    def ajouter_compte(nom_compte, type_compte, solde_initial, user_id=None):
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return False, "Utilisateur non connecté."
        conn = get_connection()
        if not conn:
            return False, "Erreur de connexion."
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO T_Compte (NomCompte, TypeCompte, SoldeInitial, ID_Utilisateur) VALUES (%s, %s, %s, %s)",
            (nom_compte, type_compte, float(solde_initial or 0), uid)
        )
        conn.commit()
        cursor.close(); conn.close()
        return True, f"Compte '{nom_compte}' créé."
    
    @staticmethod
    def lister_comptes(user_id=None):
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return []
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM T_Compte WHERE ID_Utilisateur = %s", (uid,))
        rows = cursor.fetchall()
        cursor.close(); conn.close()
        return [Compte(r["ID_Compte"], r["NomCompte"], r["TypeCompte"], r["SoldeInitial"], r["ID_Utilisateur"]) for r in rows]
    
    @staticmethod
    def get_statistiques_mois(user_id=None):
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return {"revenus": 0, "depenses": 0, "solde": 0, "taux_budget": 0}
        conn = get_connection()
        if not conn:
            return {"revenus": 0, "depenses": 0, "solde": 0, "taux_budget": 0}
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT COALESCE(SUM(t.Montant), 0) as total
            FROM T_Transaction t
            JOIN T_Categorie c ON t.ID_Categorie = c.ID_Categorie
            WHERE t.ID_Utilisateur = %s AND c.TypeCategorie = 'Revenu'
            AND YEAR(t.DateTransaction) = YEAR(CURDATE()) AND MONTH(t.DateTransaction) = MONTH(CURDATE())
        """, (uid,))
        revenus = cursor.fetchone()["total"]
        
        cursor.execute("""
            SELECT COALESCE(SUM(t.Montant), 0) as total
            FROM T_Transaction t
            JOIN T_Categorie c ON t.ID_Categorie = c.ID_Categorie
            WHERE t.ID_Utilisateur = %s AND c.TypeCategorie = 'Dépense'
            AND YEAR(t.DateTransaction) = YEAR(CURDATE()) AND MONTH(t.DateTransaction) = MONTH(CURDATE())
        """, (uid,))
        depenses = cursor.fetchone()["total"]
        
        cursor.execute("SELECT COALESCE(SUM(SoldeInitial), 0) as total FROM T_Compte WHERE ID_Utilisateur = %s", (uid,))
        solde_initial = cursor.fetchone()["total"]
        
        solde = solde_initial + revenus - depenses
        
        cursor.execute("SELECT COALESCE(SUM(MontantPlafond), 0) as total FROM T_Budget WHERE ID_Utilisateur = %s AND Periode = 'Mensuel'", (uid,))
        budget_max = cursor.fetchone()["total"]
        
        taux = (depenses / budget_max * 100) if budget_max > 0 else 0
        cursor.close(); conn.close()
        return {"revenus": float(revenus), "depenses": float(depenses), "solde": float(solde), "taux_budget": float(taux), "budget_max": float(budget_max)}
