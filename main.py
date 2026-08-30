import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import customtkinter as ctk

ctk.deactivate_automatic_dpi_awareness()

from database.connection import init_database
from views.login_view import LoginView
from views.dashboard_view import DashboardView

def lancer_application():
    print("[INFO] Initialisation de la base de données...")
    if not init_database():
        print("[ERREUR] Impossible de se connecter à MySQL.")
        print("Vérifiez que MySQL est démarré et que config.py est correct.")
        input("Appuyez sur Entrée pour quitter...")
        return
    
    print("[INFO] Base de données prête.")
    
    def ouvrir_dashboard():
        dashboard = DashboardView()
        dashboard.mainloop()
    
    login = LoginView()
    login.dashboard_callback = ouvrir_dashboard
    login.mainloop()

if __name__ == "__main__":
    lancer_application()

