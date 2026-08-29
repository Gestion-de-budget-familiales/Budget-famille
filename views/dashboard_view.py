import customtkinter as ctk
from tkinter import messagebox
from controllers.compte_controller import CompteController
from views.transaction_view import TransactionView
from views.categorie_view import CategorieView
from views.compte_view import CompteView
from config import SESSION

class DashboardView(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Budget Famille — Tableau de bord")
        self.geometry("700x550")
        ctk.set_appearance_mode("light")

        header = ctk.CTkFrame(self, fg_color="#1A237E", corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text="📊 Tableau de bord du mois", font=ctk.CTkFont(size=20, weight="bold"), text_color="white").pack(pady=15)
        nom = SESSION.get("prenom", "Utilisateur")
        ctk.CTkLabel(header, text=f"Bienvenue, {nom}", text_color="white").pack(pady=(0, 10))

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.pack(pady=20, fill="x", padx=30)

        self.card_revenus = self._build_card(cards, "Revenus", "0.00 Ar", "#2fa572", 0, 0)
        self.card_depenses = self._build_card(cards, "Dépenses", "0.00 Ar", "#c0392b", 0, 1)
        self.card_solde = self._build_card(cards, "Solde", "0.00 Ar", "#1A237E", 1, 0, colspan=2)

        self.lbl_alerte = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=13, weight="bold"))
        self.lbl_alerte.pack(pady=10)

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(pady=15)
        ctk.CTkButton(actions, text="➕ Transactions", width=140, command=self.open_transactions).grid(row=0, column=0, padx=8)
        ctk.CTkButton(actions, text="📂 Catégories", width=140, command=self.open_categories).grid(row=0, column=1, padx=8)
        ctk.CTkButton(actions, text="💳 Comptes", width=140, command=self.open_comptes).grid(row=0, column=2, padx=8)
        ctk.CTkButton(self, text="🔄 Actualiser", command=self.charger_donnees, width=200).pack(pady=10)

        self.charger_donnees()

    def _build_card(self, parent, titre, valeur, couleur, row, col, colspan=1):
        card = ctk.CTkFrame(parent, fg_color="#F5F5F5", corner_radius=12, border_width=2, border_color=couleur)
        card.grid(row=row, column=col, columnspan=colspan, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card, text=titre, font=ctk.CTkFont(size=12), text_color=couleur).pack(pady=(10, 0))
        lbl = ctk.CTkLabel(card, text=valeur, font=ctk.CTkFont(size=18, weight="bold"))
        lbl.pack(pady=(5, 10))
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=1)
        return lbl

    def charger_donnees(self):
        stats = CompteController.get_statistiques_mois()
        r, d, s, taux = stats["revenus"], stats["depenses"], stats["solde"], stats["taux_budget"]
        self.card_revenus.configure(text=f"{r:,.2f} Ar")
        self.card_depenses.configure(text=f"{d:,.2f} Ar")
        self.card_solde.configure(text=f"{s:,.2f} Ar")
        if taux >= 100:
            self.lbl_alerte.configure(text="⚠️ ALERTE ROUGE : Budget mensuel dépassé !", text_color="red")
        elif taux >= 80:
            self.lbl_alerte.configure(text="⚠️ ALERTE ORANGE : 80% du budget atteint !", text_color="orange")
        else:
            self.lbl_alerte.configure(text="✅ Budget sous contrôle", text_color="green")

    def open_transactions(self):
        TransactionView(self)
    def open_categories(self):
        CategorieView(self)
    def open_comptes(self):
        CompteView(self)

if __name__ == "__main__":
    app = DashboardView()
    app.mainloop()
