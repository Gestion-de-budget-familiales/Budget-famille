import customtkinter as ctk
from tkinter import messagebox
from controllers.auth_controller import AuthController
from config import SESSION

class LoginView(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Budget Famille — Connexion")
        
        self.geometry("450x520")
        self.minsize(400, 480)
        self.resizable(True, True)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.dashboard_callback = None

        # Arrière-plan général un peu plus moderne (teinte grise/bleutée douce)
        self.configure(fg_color="#F4F6F9")

        # Cadre central (effet "carte" élégant)
        self.frame = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=20, border_width=1, border_color="#E0E0E0")
        self.frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.85, relheight=0.88)

        # Titre
        self.label_title = ctk.CTkLabel(self.frame, text="Connexion", font=ctk.CTkFont(size=24, weight="bold"), text_color="#1A237E")
        self.label_title.pack(pady=(25, 15))

        # Champs du formulaire
        self.label_nom = ctk.CTkLabel(self.frame, text="Nom :", anchor="w", font=ctk.CTkFont(size=13, weight="bold"), text_color="#333333")
        self.entry_nom = ctk.CTkEntry(self.frame, width=300, height=38, corner_radius=8)
        
        self.label_prenom = ctk.CTkLabel(self.frame, text="Prénom :", anchor="w", font=ctk.CTkFont(size=13, weight="bold"), text_color="#333333")
        self.entry_prenom = ctk.CTkEntry(self.frame, width=300, height=38, corner_radius=8)
        
        self.label_email = ctk.CTkLabel(self.frame, text="Email :", anchor="w", font=ctk.CTkFont(size=13, weight="bold"), text_color="#333333")
        self.entry_email = ctk.CTkEntry(self.frame, width=300, height=38, corner_radius=8)
        
        self.label_mdp = ctk.CTkLabel(self.frame, text="Mot de passe :", anchor="w", font=ctk.CTkFont(size=13, weight="bold"), text_color="#333333")
        self.entry_password = ctk.CTkEntry(self.frame, show="*", width=300, height=38, corner_radius=8)

        # Placement initial (Mode Connexion)
        self.label_email.pack(anchor="w", padx=40, pady=(5, 2))
        self.entry_email.pack(padx=40, pady=(0, 10))
        
        self.label_mdp.pack(anchor="w", padx=40, pady=(5, 2))
        self.entry_password.pack(padx=40, pady=(0, 15))

        # Bouton principal
        self.btn_submit = ctk.CTkButton(
            self.frame, 
            text="Se connecter", 
            command=self.handle_submit, 
            width=300, 
            height=40, 
            corner_radius=8,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_submit.pack(pady=(10, 10))

        # Bouton bascule (Connexion / Inscription)
        self.btn_toggle = ctk.CTkButton(
            self.frame, 
            text="Pas de compte ? S'inscrire", 
            fg_color="transparent",
            text_color="#3F51B5", 
            hover_color="#EDE7F6", 
            command=self.toggle_mode,
            font=ctk.CTkFont(size=12, underline=True)
        )
        self.btn_toggle.pack(pady=5)

        # Message d'erreur
        self.label_error = ctk.CTkLabel(self.frame, text="", text_color="#D32F2F", font=ctk.CTkFont(size=12))
        self.label_error.pack(pady=5)

        self.is_login_mode = True

    def toggle_mode(self):
        self.is_login_mode = not self.is_login_mode
        self.label_error.configure(text="")
        
        if self.is_login_mode:
            self.geometry("450x520")
            self.label_title.configure(text="Connexion")
            self.btn_submit.configure(text="Se connecter")
            self.btn_toggle.configure(text="Pas de compte ? S'inscrire")
            self.label_nom.pack_forget()
            self.entry_nom.pack_forget()
            self.label_prenom.pack_forget()
            self.entry_prenom.pack_forget()
        else:
            self.geometry("450x660")
            self.label_title.configure(text="Inscription")
            self.btn_submit.configure(text="S'inscrire")
            self.btn_toggle.configure(text="Déjà un compte ? Se connecter")
            
            # Insérer Nom et Prénom proprement avant l'email
            self.label_nom.pack(anchor="w", padx=40, pady=(5, 2), before=self.label_email)
            self.entry_nom.pack(padx=40, pady=(0, 10), before=self.label_email)
            self.label_prenom.pack(anchor="w", padx=40, pady=(5, 2), before=self.label_email)
            self.entry_prenom.pack(padx=40, pady=(0, 10), before=self.label_email)

    def handle_submit(self):
        self.label_error.configure(text="")
        email = self.entry_email.get().strip()
        password = self.entry_password.get().setUp() if hasattr(self.entry_password.get(), 'setUp') else self.entry_password.get().strip()

        if self.is_login_mode:
            success, result = AuthController.se_connecter(email, password)
            if success:
                user = result
                SESSION["user_id"] = user.id
                SESSION["nom"] = user.nom
                SESSION["prenom"] = user.prenom
                SESSION["email"] = user.email
                messagebox.showinfo("Succès", f"Bienvenue, {user.prenom} {user.nom} !")
                self.destroy()
                if self.dashboard_callback:
                    self.dashboard_callback()
            else:
                self.label_error.configure(text=result)
        else:
            nom = self.entry_nom.get().strip()
            prenom = self.entry_prenom.get().strip()
            success, msg = AuthController.s_inscrire(nom, prenom, email, password)
            if success:
                messagebox.showinfo("Succès", msg)
                self.toggle_mode()
            else:
                self.label_error.configure(text=msg)

if __name__ == "__main__":
    app = LoginView()
    app.mainloop()
