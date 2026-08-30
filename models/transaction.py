from database.connection import get_connection
from mysql.connector import Error

class Transaction:
    def __init__(self, id=None, compte_id=None, montant=0.0, type_transaction="depense", categorie="", description="", date_transaction=None):
        self.id = id
        self.compte_id = compte_id
        self.montant = montant
        self.type_transaction = type_transaction
        self.categorie = categorie
        self.description = description
        self.date_transaction = date_transaction

    @staticmethod
    def ajouter(compte_id, montant, type_transaction, categorie, description=""):
        """Ajoute une nouvelle transaction dans la base de données."""
        conn = get_connection()
        if conn is None:
            return False
        try:
            cursor = conn.cursor()
            query = """
                INSERT INTO transactions (compte_id, montant, type_transaction, categorie, description)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (compte_id, montant, type_transaction, categorie, description))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except Error as e:
            print(f"[ERREUR TRANSACTION] Impossible d'ajouter la transaction : {e}")
            return False

    @staticmethod
    def obtenir_par_compte(compte_id):
        """Récupère toutes les transactions liées à un compte donné."""
        conn = get_connection()
        if conn is None:
            return []
        try:
            cursor = conn.cursor(dictionary=True)
            query = "SELECT * FROM transactions WHERE compte_id = %s ORDER BY date_transaction DESC"
            cursor.execute(query, (compte_id,))
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            return rows
        except Error as e:
            print(f"[ERREUR TRANSACTION] {e}")
            return []

    @staticmethod
    def obtenir_toutes():
        """Récupère l'ensemble des transactions enregistrées."""
        conn = get_connection()
        if conn is None:
            return []
        try:
            cursor = conn.cursor(dictionary=True)
            query = "SELECT * FROM transactions ORDER BY date_transaction DESC"
            cursor.execute(query)
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            return rows
        except Error as e:
            print(f"[ERREUR TRANSACTION] {e}")
            return []

# --- BLOC DE TEST AUTONOME SÉCURISÉ ---
if __name__ == "__main__":
    print("--- Test autonome du module Transaction ---")
    print("[OK] Classe Transaction chargée avec succès.")