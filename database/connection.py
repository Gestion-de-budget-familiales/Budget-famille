import mysql.connector
from mysql.connector import Error
import config

def get_connection(with_db=True):
    """Établit la connexion avec le serveur MySQL."""
    try:
        conn_params = {
            'host': config.DB_HOST,
            'port': config.DB_PORT,
            'user': config.DB_USER,
            'password': config.DB_PASSWORD,
        }
        if with_db:
            conn_params['database'] = config.DB_NAME

        connection = mysql.connector.connect(**conn_params)
        return connection
    except Error as e:
        print(f"[ERREUR DB] Connexion impossible : {e}")
        return None

def init_database():
    """Crée automatiquement la base de données et les tables si elles n'existent pas."""
    # 1. Connexion initiale au serveur MySQL sans cibler de base de données spécifique
    conn = get_connection(with_db=False)
    if conn is None:
        return False
    
    try:
        cursor = conn.cursor()
        # Créer la base de données si elle n'existe pas encore
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{config.DB_NAME}` CHARACTER SET utf8mb4;")
        cursor.close()
        conn.close()

        # 2. Reconnexion en ciblant la base de données 'budget_famille'
        conn = get_connection(with_db=True)
        if conn is None:
            return False
            
        cursor = conn.cursor()

        # Table des comptes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS comptes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nom VARCHAR(100) NOT NULL,
                solde_initial DECIMAL(10, 2) DEFAULT 0.0,
                type_compte VARCHAR(50) NOT NULL
            );
        """)

        # Table des transactions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                compte_id INT,
                montant DECIMAL(10, 2) NOT NULL,
                type_transaction ENUM('revenu', 'depense') NOT NULL,
                categorie VARCHAR(50),
                description TEXT,
                date_transaction TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (compte_id) REFERENCES comptes(id) ON DELETE CASCADE
            );
        """)

        conn.commit()
        cursor.close()
        conn.close()
        print("[INFO] Base de données et tables initialisées avec succès.")
        return True
    except Error as e:
        print(f"[ERREUR INIT DB] {e}")
        return False