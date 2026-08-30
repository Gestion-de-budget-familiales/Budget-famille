import os

# Configuration centralisée de la base de données MySQL
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3307))  # Port 3307 pour votre XAMPP
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "budget_famille")

# Dictionnaire de configuration centralisé
DB_CONFIG = {
    'host': DB_HOST,
    'port': DB_PORT,
    'user': DB_USER,
    'password': DB_PASSWORD,
    'database': DB_NAME
}

# Gestion de la session utilisateur
SESSION = {
    'user_id': None,
    'username': None,
    'role': None,
    'is_logged_in': False
}