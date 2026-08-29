import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG

def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"[ERREUR DB] {e}")
        return None

def init_database():
    conn = get_connection()
    if not conn:
        return False
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS T_Utilisateur (
            ID_Utilisateur INT AUTO_INCREMENT PRIMARY KEY,
            Nom VARCHAR(100) NOT NULL,
            Prenom VARCHAR(100) NOT NULL,
            Email VARCHAR(150) UNIQUE NOT NULL,
            MotDePasseHash VARCHAR(255) NOT NULL,
            DateCreation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS T_Compte (
            ID_Compte INT AUTO_INCREMENT PRIMARY KEY,
            NomCompte VARCHAR(100) NOT NULL,
            TypeCompte ENUM('Courant','Épargne','MobileMoney') NOT NULL,
            SoldeInitial DECIMAL(15,2) NOT NULL DEFAULT 0.00,
            ID_Utilisateur INT NOT NULL,
            FOREIGN KEY (ID_Utilisateur) REFERENCES T_Utilisateur(ID_Utilisateur)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS T_Categorie (
            ID_Categorie INT AUTO_INCREMENT PRIMARY KEY,
            NomCategorie VARCHAR(100) NOT NULL,
            TypeCategorie ENUM('Revenu','Dépense') NOT NULL,
            Couleur VARCHAR(7) DEFAULT '#000000',
            ID_Utilisateur INT NOT NULL,
            FOREIGN KEY (ID_Utilisateur) REFERENCES T_Utilisateur(ID_Utilisateur)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS T_Transaction (
            ID_Transaction INT AUTO_INCREMENT PRIMARY KEY,
            Montant DECIMAL(15,2) NOT NULL,
            DateTransaction DATE NOT NULL,
            Description TEXT,
            ID_Categorie INT NOT NULL,
            ID_Compte INT NOT NULL,
            ID_Utilisateur INT NOT NULL,
            FOREIGN KEY (ID_Categorie) REFERENCES T_Categorie(ID_Categorie),
            FOREIGN KEY (ID_Compte) REFERENCES T_Compte(ID_Compte),
            FOREIGN KEY (ID_Utilisateur) REFERENCES T_Utilisateur(ID_Utilisateur),
            INDEX idx_date (DateTransaction),
            INDEX idx_categorie (ID_Categorie)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS T_Budget (
            ID_Budget INT AUTO_INCREMENT PRIMARY KEY,
            MontantPlafond DECIMAL(15,2) NOT NULL,
            Periode ENUM('Mensuel','Annuel') NOT NULL DEFAULT 'Mensuel',
            ID_Categorie INT NOT NULL,
            ID_Utilisateur INT NOT NULL,
            FOREIGN KEY (ID_Categorie) REFERENCES T_Categorie(ID_Categorie),
            FOREIGN KEY (ID_Utilisateur) REFERENCES T_Utilisateur(ID_Utilisateur)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)
    
    conn.commit()
    cursor.close()
    conn.close()
    return True
