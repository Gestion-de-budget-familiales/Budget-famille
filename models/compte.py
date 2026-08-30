class Compte:
    def __init__(self, id, nom_compte, type_compte, solde_initial, id_utilisateur):
        self.id = id
        self.nom_compte = nom_compte
        self.type_compte = type_compte
        self.solde_initial = solde_initial
        self.id_utilisateur = id_utilisateur
# --- BLOC DE TEST AUTONOME SÉCURISÉ ---
if __name__ == "__main__":
    print("--- Test autonome du module Compte ---")
    print("[OK] Fichier de modèle Compte chargé sans erreur.")