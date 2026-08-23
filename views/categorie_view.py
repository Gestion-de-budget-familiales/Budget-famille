"""
CategorieView
Fenêtre permettant d'ajouter, lister et supprimer des catégories.
"""

import customtkinter as ctk
from tkinter import messagebox

from controllers.categorie_controller import CategorieController


class CategorieView(ctk.CTkToplevel):
    def __init__(self, master, on_close_callback=None):
        super().__init__(master)
        self.on_close_callback = on_close_callback

        self.title("Gestion des catégories")
        self.geometry("520x560")
        self.grab_set()  # rend la fenêtre modale

        self._construire_formulaire()
        self._construire_liste()
        self.rafraichir_liste()

        self.protocol("WM_DELETE_WINDOW", self._fermer)

    # ---------- Construction de l'interface ----------

    def _construire_formulaire(self):
        cadre = ctk.CTkFrame(self)
        cadre.pack(fill="x", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            cadre, text="Nouvelle catégorie", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=10, pady=(10, 5))

        # Nom de la catégorie
        ctk.CTkLabel(cadre, text="Nom :").pack(anchor="w", padx=10)
        self.entree_nom = ctk.CTkEntry(cadre, placeholder_text="Ex : Vêtements")
        self.entree_nom.pack(fill="x", padx=10, pady=(0, 10))

        # Type : dépense ou revenu
        ctk.CTkLabel(cadre, text="Type :").pack(anchor="w", padx=10)
        self.variable_type = ctk.StringVar(value="depense")
        cadre_radio = ctk.CTkFrame(cadre, fg_color="transparent")
        cadre_radio.pack(anchor="w", padx=10, pady=(0, 10))

        ctk.CTkRadioButton(
            cadre_radio, text="Dépense", variable=self.variable_type, value="depense"
        ).pack(side="left", padx=(0, 20))
        ctk.CTkRadioButton(
            cadre_radio, text="Revenu", variable=self.variable_type, value="revenu"
        ).pack(side="left")

        # Bouton ajouter
        ctk.CTkButton(
            cadre, text="Ajouter la catégorie", command=self._ajouter_categorie
        ).pack(padx=10, pady=(0, 15), fill="x")

    def _construire_liste(self):
        ctk.CTkLabel(
            self, text="Catégories existantes", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 5))

        self.cadre_liste = ctk.CTkScrollableFrame(self, height=300)
        self.cadre_liste.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # ---------- Logique ----------

    def _ajouter_categorie(self):
        nom = self.entree_nom.get()
        type_categorie = self.variable_type.get()

        succes, message = CategorieController.ajouter_categorie(nom, type_categorie)

        if succes:
            messagebox.showinfo("Succès", message)
            self.entree_nom.delete(0, "end")
            self.rafraichir_liste()
        else:
            messagebox.showerror("Erreur", message)

    def rafraichir_liste(self):
        """Recharge et réaffiche la liste des catégories."""
        for widget in self.cadre_liste.winfo_children():
            widget.destroy()

        categories = CategorieController.lister_categories()

        if not categories:
            ctk.CTkLabel(self.cadre_liste, text="Aucune catégorie pour le moment.").pack(pady=10)
            return

        for categorie in categories:
            ligne = ctk.CTkFrame(self.cadre_liste)
            ligne.pack(fill="x", pady=4, padx=4)

            couleur = "#2fa572" if categorie.type == "revenu" else "#c0392b"
            libelle_type = "Revenu" if categorie.type == "revenu" else "Dépense"

            ctk.CTkLabel(
                ligne, text=categorie.nom, font=ctk.CTkFont(weight="bold")
            ).pack(side="left", padx=10, pady=8)

            ctk.CTkLabel(
                ligne, text=libelle_type, text_color=couleur
            ).pack(side="left", padx=10)

            ctk.CTkButton(
                ligne, text="Supprimer", width=90, fg_color="#c0392b",
                hover_color="#922b21",
                command=lambda c=categorie: self._supprimer_categorie(c)
            ).pack(side="right", padx=10, pady=6)

    def _supprimer_categorie(self, categorie):
        confirmation = messagebox.askyesno(
            "Confirmation", f"Supprimer la catégorie '{categorie.nom}' ?"
        )
        if not confirmation:
            return

        succes, message = CategorieController.supprimer_categorie(categorie.id)
        if succes:
            self.rafraichir_liste()
        else:
            messagebox.showerror("Erreur", message)

    def _fermer(self):
        if self.on_close_callback:
            self.on_close_callback()
        self.destroy()
