import customtkinter as ctk
from tkinter import messagebox
from controllers.compte_controller import CompteController

class CompteView(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Gestion des comptes")
        self.geometry("480x400")
        self.grab_set()
        cadre = ctk.CTkFrame(self)
        cadre.pack(fill="x", padx=20, pady=(20, 10))
        ctk.CTkLabel(cadre, text="Nouveau compte", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))
        ctk.CTkLabel(cadre, text="Nom du compte :").pack(anchor="w", padx=10)
        self.entree_nom = ctk.CTkEntry(cadre, placeholder_text="Ex : Compte courant")
        self.entree_nom.pack(fill="x", padx=10, pady=(0, 10))
        ctk.CTkLabel(cadre, text="Type :").pack(anchor="w", padx=10)
        self.menu_type = ctk.CTkOptionMenu(cadre, values=["Courant", "Épargne", "MobileMoney"])
        self.menu_type.pack(fill="x", padx=10, pady=(0, 10))
        ctk.CTkLabel(cadre, text="Solde initial (Ar) :").pack(anchor="w", padx=10)
        self.entree_solde = ctk.CTkEntry(cadre, placeholder_text="0")
        self.entree_solde.pack(fill="x", padx=10, pady=(0, 10))
        ctk.CTkButton(cadre, text="Créer le compte", command=self._ajouter).pack(padx=10, pady=(0, 15), fill="x")
        ctk.CTkLabel(self, text="Comptes existants", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=20, pady=(10, 5))
        self.cadre_liste = ctk.CTkScrollableFrame(self, height=180)
        self.cadre_liste.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.rafraichir()

    def _ajouter(self):
        nom = self.entree_nom.get().strip()
        type_c = self.menu_type.get()
        solde = self.entree_solde.get().strip()
        success, msg = CompteController.ajouter_compte(nom, type_c, solde or 0)
        if success:
            messagebox.showinfo("Succès", msg)
            self.entree_nom.delete(0, "end")
            self.entree_solde.delete(0, "end")
            self.rafraichir()
        else:
            messagebox.showerror("Erreur", msg)

    def rafraichir(self):
        for w in self.cadre_liste.winfo_children():
            w.destroy()
        comptes = CompteController.lister_comptes()
        if not comptes:
            ctk.CTkLabel(self.cadre_liste, text="Aucun compte.").pack(pady=10)
            return
        for c in comptes:
            ligne = ctk.CTkFrame(self.cadre_liste)
            ligne.pack(fill="x", pady=4, padx=4)
            ctk.CTkLabel(ligne, text=c.nom_compte, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10, pady=8)
            ctk.CTkLabel(ligne, text=f"{c.type_compte} | {float(c.solde_initial):,.2f} Ar").pack(side="left", padx=10)
