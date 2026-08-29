from database.connection import get_connection
from models.transaction import Transaction
from datetime import date

class TransactionController:
    @staticmethod
    def ajouter_transaction(montant, type, categorie_id, date_str, description, compte_id=None, user_id=None):
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return False, "Utilisateur non connecté."
        try:
            m = float(montant)
            if m <= 0:
                return False, "Le montant doit être strictement positif."
        except ValueError:
            return False, "Montant invalide."
        
        from datetime import datetime
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d").date()
            if dt > date.today():
                return False, "La date ne peut pas être dans le futur."
        except ValueError:
            return False, "Format de date invalide (AAAA-MM-JJ)."
        
        conn = get_connection()
        if not conn:
            return False, "Erreur de connexion."
        cursor = conn.cursor()
        if not compte_id:
            cursor.execute("SELECT ID_Compte FROM T_Compte WHERE ID_Utilisateur = %s LIMIT 1", (uid,))
            row = cursor.fetchone()
            if row:
                compte_id = row[0]
            else:
                cursor.close(); conn.close()
                return False, "Aucun compte disponible. Créez un compte d'abord."
        
        cursor.execute(
            "INSERT INTO T_Transaction (Montant, DateTransaction, Description, ID_Categorie, ID_Compte, ID_Utilisateur) VALUES (%s, %s, %s, %s, %s, %s)",
            (m, date_str, description or None, categorie_id, compte_id, uid)
        )
        conn.commit()
        cursor.close(); conn.close()
        return True, "Transaction ajoutée."
    
    @staticmethod
    def lister_transactions(user_id=None):
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return []
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.*, c.TypeCategorie as type
            FROM T_Transaction t
            JOIN T_Categorie c ON t.ID_Categorie = c.ID_Categorie
            WHERE t.ID_Utilisateur = %s
            ORDER BY t.DateTransaction DESC
        """, (uid,))
        rows = cursor.fetchall()
        cursor.close(); conn.close()
        return [Transaction(r["ID_Transaction"], r["Montant"], r["type"], r["DateTransaction"], r["Description"], r["ID_Categorie"], r["ID_Compte"], r["ID_Utilisateur"]) for r in rows]
    
    @staticmethod
    def supprimer_transaction(transaction_id, user_id=None):
        from config import SESSION
        uid = user_id or SESSION.get("user_id")
        if not uid:
            return False, "Utilisateur non connecté."
        conn = get_connection()
        if not conn:
            return False, "Erreur de connexion."
        cursor = conn.cursor()
        cursor.execute("DELETE FROM T_Transaction WHERE ID_Transaction = %s AND ID_Utilisateur = %s", (transaction_id, uid))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close(); conn.close()
        return (True, "Transaction supprimée.") if deleted > 0 else (False, "Transaction introuvable.")
