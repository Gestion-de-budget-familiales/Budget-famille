import customtkinter as ctk
from tkinter import messagebox
from config import SESSION
from controllers.auth_controller import AuthController

from views.dashboard_view import DashboardView
from views.transaction_view import TransactionView
from views.categorie_view import CategorieView
from views.compte_view import CompteView

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Budget Famille — Gestion Financière")
        self.geometry("1150x720")
        self.minsize(950, 620)

        # Couleurs adaptatives (Mode Clair, Mode Sombre)
        self.bg_color = ("#F1F5F9", "#0F172A")
        self.sidebar_bg = ("#FFFFFF", "#1E293B")
        self.border_color = ("#CBD5E1", "#334155")

        self.configure(fg_color=self.bg_color)

        # -----------------------------------------------------------------
        # CONFIGURATION DE LA GRILLE : Colonne 0 (Sidebar) et Colonne 1 (Contenu)
        # -----------------------------------------------------------------
        self.grid_columnconfigure(0, weight=0)  # La sidebar garde sa largeur fixe
        self.grid_columnconfigure(1, weight=1)  # Le contenu principal s'étend
        self.grid_rowconfigure(0, weight=1)

        # ------------------ MENU LATÉRAL (FONCTIONS / NAVIGATION) ------------------
        self.sidebar = ctk.CTkFrame(
            self, 
            width=250, 
            corner_radius=16, 
            fg_color=self.sidebar_bg,
            border_width=2,
            border_color=self.border_color
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=(15, 10), pady=15)
        self.sidebar.grid_propagate(False)

        # Titre App
        self.lbl_app = ctk.CTkLabel(
            self.sidebar, 
            text="💼 Budget Famille", 
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=("#1A237E", "#818CF8")
        )
        self.lbl_app.pack(pady=(25, 10), padx=15)

        # Info Utilisateur Connecté
        prenom = SESSION.get("prenom", "Utilisateur")
        nom = SESSION.get("nom", "")
        self.lbl_user = ctk.CTkLabel(
            self.sidebar, 
            text=f"👤 {prenom} {nom}", 
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#334155", "#94A3B8")
        )
        self.lbl_user.pack(pady=(0, 2))

        # Bouton Modifier le Profil / Compte
        self.btn_edit_profile = ctk.CTkButton(
            self.sidebar,
            text="✏️ Modifier mon profil",
            command=self.ouvrir_popup_profil,
            fg_color="transparent",
            hover_color=("#EEF2FF", "#312E81"),
            text_color=("#3F51B5", "#A5B4FC"),
            height=28,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.btn_edit_profile.pack(pady=(0, 15))

        # Séparateur visuel
        ctk.CTkFrame(self.sidebar, height=2, fg_color=self.border_color).pack(fill="x", padx=15, pady=5)

        # Boutons de Fonctions / Navigation centrale
        self.btn_dashboard = self._creer_btn_nav("📊 Tableau de Bord", lambda: self.afficher_vue("dashboard"))
        self.btn_transactions = self._creer_btn_nav("💸 Transactions", lambda: self.afficher_vue("transactions"))
        self.btn_categories = self._creer_btn_nav("📂 Catégories", lambda: self.afficher_vue("categories"))
        self.btn_comptes = self._creer_btn_nav("💳 Comptes", lambda: self.afficher_vue("comptes"))

        # --- PIED DE PAGE MENU (Déconnexion & Thème) ---
        self.btn_logout = ctk.CTkButton(
            self.sidebar,
            text="🚪 Déconnexion / Changer de compte",
            command=self.deconnexion,
            fg_color="#EF4444",
            hover_color="#DC2626",
            text_color="white",
            height=38,
            corner_radius=10,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.btn_logout.pack(side="bottom", padx=15, pady=(5, 20), fill="x")

        self.menu_theme = ctk.CTkOptionMenu(
            self.sidebar,
            values=["Clair", "Sombre", "Système"],
            command=self.changer_theme,
            height=34,
            corner_radius=8
        )
        self.menu_theme.set("Clair")
        self.menu_theme.pack(side="bottom", padx=15, pady=(0, 10), fill="x")

        self.lbl_theme = ctk.CTkLabel(
            self.sidebar, 
            text="Thème d'affichage :", 
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("#64748B", "#94A3B8")
        )
        self.lbl_theme.pack(side="bottom", padx=15, pady=(0, 2))

        # ------------------ ZONE DE CONTENU PRINCIPALE ------------------
        self.content_frame = ctk.CTkFrame(
            self, 
            corner_radius=16, 
            fg_color=self.sidebar_bg,
            border_width=2,
            border_color=self.border_color
        )
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=(0, 15), pady=15)

        # Dictionnaire des vues pour basculer dynamiquement au centre
        self.vuestock = {
            "dashboard": DashboardView(self.content_frame),
            "transactions": TransactionView(self.content_frame),
            "categories": CategorieView(self.content_frame),
            "comptes": CompteView(self.content_frame),
        }

        self.vue_actuelle = None
        self.afficher_vue("dashboard")

    def _creer_btn_nav(self, texte, commande):
        btn = ctk.CTkButton(
            self.sidebar,
            text=texte,
            command=commande,
            anchor="w",
            fg_color="transparent",
            hover_color=("#E0E7FF", "#1E293B"),
            text_color=("#1E293B", "#F1F5F9"),
            height=42,
            corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        btn.pack(fill="x", padx=15, pady=4)
        return btn

    def afficher_vue(self, nom_vue):
        if self.vue_actuelle:
            self.vue_actuelle.pack_forget()
        
        self.vue_actuelle = self.vuestock[nom_vue]
        self.vue_actuelle.pack(fill="both", expand=True)

        if hasattr(self.vue_actuelle, "charger_donnees"):
            self.vue_actuelle.charger_donnees()

    def changer_theme(self, choix):
        if choix == "Sombre":
            ctk.set_appearance_mode("dark")
        elif choix == "Clair":
            ctk.set_appearance_mode("light")
        else:
            ctk.set_appearance_mode("system")

    def deconnexion(self):
        if messagebox.askyesno("Déconnexion", "Voulez-vous vraiment vous déconnecter pour changer de compte ?"):
            SESSION.clear()
            self.destroy()
            from views.login_view import LoginView
            login = LoginView()
            login.mainloop()

    def ouvrir_popup_profil(self):
        popup = ctk.CTkToplevel(self)
        popup.title("Modifier mon profil")
        popup.geometry("420x330")
        popup.resizable(False, False)
        popup.grab_set()

        ctk.CTkLabel(popup, text="Modification du Profil", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=20)

        entry_style = {
            "width": 320,
            "height": 40,
            "corner_radius": 8,
            "border_width": 2,
            "border_color": ("#CBD5E1", "#334155")
        }

        ctk.CTkLabel(popup, text="Prénom :", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=50, pady=(0, 2))
        entry_prenom = ctk.CTkEntry(popup, **entry_style)
        entry_prenom.insert(0, SESSION.get("prenom", ""))
        entry_prenom.pack(pady=(0, 10))

        ctk.CTkLabel(popup, text="Nom :", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=50, pady=(0, 2))
        entry_nom = ctk.CTkEntry(popup, **entry_style)
        entry_nom.insert(0, SESSION.get("nom", ""))
        entry_nom.pack(pady=(0, 20))

        def enregistrer():
            nouveau_prenom = entry_prenom.get().strip()
            nouveau_nom = entry_nom.get().strip()
            user_id = SESSION.get("user_id")

            if not nouveau_prenom or not nouveau_nom:
                messagebox.showwarning("Attention", "Tous les champs doivent être remplis.", parent=popup)
                return

            success, msg = AuthController.modifier_profil(user_id, nouveau_nom, nouveau_prenom)
            if success:
                SESSION["prenom"] = nouveau_prenom
                SESSION["nom"] = nouveau_nom
                self.lbl_user.configure(text=f"👤 {nouveau_prenom} {nouveau_nom}")
                messagebox.showinfo("Succès", "Profil mis à jour !", parent=popup)
                popup.destroy()
            else:
                messagebox.showerror("Erreur", msg, parent=popup)

        ctk.CTkButton(popup, text="Enregistrer les modifications", command=enregistrer, height=42, width=320, corner_radius=8, font=ctk.CTkFont(weight="bold")).pack(pady=5)
