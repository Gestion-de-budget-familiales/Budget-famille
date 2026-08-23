"""
TransactionView
Fenêtre contenant le formulaire "Ajouter une dépense/revenu" et la liste des transactions.
"""

from datetime import date

import customtkinter as ctk
from tkinter import messagebox

from controllers.transaction_controller import TransactionController
from controllers.categorie_controller import CategorieController


class TransactionView(ctk.CTkToplevel):
    def __init__(self, master, on_close_callback=None):
        super().__init__(master)
        self.on_close_callback = on_close_callback

        self.title("Dépenses et Revenus")
        self.geometry("650x680")
        self.grab_set()

        self._construire_formulaire()
        self._construire_liste()

        self._mettre_a_jour_categories()
        self.rafraichir_liste()

        self.protocol("WM_DELETE_WINDOW", self._fermer)

    # ---------- Construction de l'interface ----------

    def _construire_formulaire(self):
        cadre = ctk.CTkFrame(self)
        cadre.pack(fill="x", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            cadre, text="Ajouter une transaction", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=10, pady=(10, 5))

        # Type : dépense ou revenu
        self.variable_type = ctk.StringVar(value="depense")
        cadre_radio = ctk.CTkFrame(cadre, fg_color="transparent")
        cadre_radio.pack(anchor="w", padx=10, pady=(0, 10))

        ctk.CTkRadioButton(
            cadre_radio, text="Dépense", variable=self.variable_type, value="depense",
            command=self._mettre_a_jour_categories
        ).pack(side="left", padx=(0, 20))
        ctk.CTkRadioButton(
            cadre_radio, text="Revenu", variable=self.variable_type, value="revenu",
            command=self._mettre_a_jour_categories
        ).pack(side="left")

        # Montant
        ctk.CTkLabel(cadre, text="Montant (Ar) :").pack(anchor="w", padx=10)
        self.entree_montant = ctk.CTkEntry(cadre, placeholder_text="Ex : 50000")
        self.entree_montant.pack(fill="x", padx=10, pady=(0, 10))

        # Catégorie
        ctk.CTkLabel(cadre, text="Catégorie :").pack(anchor="w", padx=10)
        self.variable_categorie = ctk.StringVar()
        self.menu_categorie = ctk.CTkOptionMenu(cadre, variable=self.variable_categorie, values=[])
        self.menu_categorie.pack(fill="x", padx=10, pady=(0, 10))

        # Date
        ctk.CTkLabel(cadre, text="Date (AAAA-MM-JJ) :").pack(anchor="w", padx=10)
        self.entree_date = ctk.CTkEntry(cadre)
        self.entree_date.insert(0, date.today().isoformat())
        self.entree_date.pack(fill="x", padx=10, pady=(0, 10))

        # Description
        ctk.CTkLabel(cadre, text="Description (optionnel) :").pack(anchor="w", padx=10)
        self.entree_description = ctk.CTkEntry(cadre, placeholder_text="Ex : Courses au marché")
        self.entree_description.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkButton(
            cadre, text="Ajouter la transaction", command=self._ajouter_transaction
        ).pack(padx=10, pady=(0, 15), fill="x")

    def _construire_liste(self):
        ctk.CTkLabel(
            self, text="Historique des transactions", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 5))

        self.cadre_liste = ctk.CTkScrollableFrame(self, height=320)
        self.cadre_liste.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # ---------- Logique ----------

    def _mettre_a_jour_categories(self):
        """Recharge le menu déroulant des catégories selon le type sélectionné."""
        type_selectionne = self.variable_type.get()
        categories = CategorieController.lister_categories(type_filtre=type_selectionne)
        self.categories_par_nom = {c.nom: c.id for c in categories}

        noms = list(self.categories_par_nom.keys())
        if not noms:
            noms = ["Aucune catégorie disponible"]

        self.menu_categorie.configure(values=noms)
        self.variable_categorie.set(noms[0])

    def _ajouter_transaction(self):
        montant = self.entree_montant.get()
        type_transaction = self.variable_type.get()
        nom_categorie = self.variable_categorie.get()
        categorie_id = self.categories_par_nom.get(nom_categorie)
        date_transaction = self.entree_date.get()
        description = self.entree_description.get()

        if categorie_id is None:
            messagebox.showerror(
                "Erreur",
                "Aucune catégorie disponible pour ce type. Créez-en une dans 'Gérer les catégories'."
            )
            return

        succes, message = TransactionController.ajouter_transaction(
            montant=montant,
            type=type_transaction,
            categorie_id=categorie_id,
            date=date_transaction,
            description=description
        )

        if succes:
            messagebox.showinfo("Succès", message)
            self.entree_montant.delete(0, "end")
            self.entree_description.delete(0, "end")
            self.rafraichir_liste()
        else:
            messagebox.showerror("Erreur", message)

    def rafraichir_liste(self):
        """Recharge et réaffiche la liste des transactions."""
        for widget in self.cadre_liste.winfo_children():
            widget.destroy()

        transactions = TransactionController.lister_transactions()

        if not transactions:
            ctk.CTkLabel(self.cadre_liste, text="Aucune transaction pour le moment.").pack(pady=10)
            return

        categories = {c.id: c.nom for c in CategorieController.lister_categories()}

        for transaction in transactions:
            ligne = ctk.CTkFrame(self.cadre_liste)
            ligne.pack(fill="x", pady=4, padx=4)

            est_revenu = transaction.type == "revenu"
            couleur = "#2fa572" if est_revenu else "#c0392b"
            signe = "+" if est_revenu else "-"
            nom_categorie = categories.get(transaction.categorie_id, "Inconnue")

            texte = f"{signe}{transaction.montant:,.0f} Ar   |   {nom_categorie}   |   {transaction.date}"
            if transaction.description:
                texte += f"   |   {transaction.description}"

            ctk.CTkLabel(ligne, text=texte, text_color=couleur, anchor="w").pack(
                side="left", padx=10, pady=8, fill="x", expand=True
            )

            ctk.CTkButton(
                ligne, text="Supprimer", width=90, fg_color="#c0392b",
                hover_color="#922b21",
                command=lambda t=transaction: self._supprimer_transaction(t)
            ).pack(side="right", padx=10, pady=6)

    def _supprimer_transaction(self, transaction):
        confirmation = messagebox.askyesno("Confirmation", "Supprimer cette transaction ?")
        if not confirmation:
            return

        succes, message = TransactionController.supprimer_transaction(transaction.id)
        if succes:
            self.rafraichir_liste()
        else:
            messagebox.showerror("Erreur", message)

    def _fermer(self):
        if self.on_close_callback:
            self.on_close_callback()
        self.destroy()
