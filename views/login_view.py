import customtkinter as ctk
from tkinter import messagebox
from controllers.auth_controller import AuthController
from config import SESSION

class LoginView(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Budget Famille — Connexion")
        self.geometry("400x520")
        self.resizable(False, False)
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.dashboard_callback = None

        self.frame = ctk.CTkFrame(self, corner_radius=15)
        self.frame.pack(fill="both", expand=True, padx=30, pady=30)

        self.label_title = ctk.CTkLabel(self.frame, text="Connexion", font=ctk.CTkFont(size=22, weight="bold"))
        self.label_title.pack(pady=(20, 15))

        self.label_nom = ctk.CTkLabel(self.frame, text="Nom :", anchor="w")
        self.entry_nom = ctk.CTkEntry(self.frame, width=280)
        self.label_prenom = ctk.CTkLabel(self.frame, text="Prénom :", anchor="w")
        self.entry_prenom = ctk.CTkEntry(self.frame, width=280)
        self.label_email = ctk.CTkLabel(self.frame, text="Email :", anchor="w")
        self.entry_email = ctk.CTkEntry(self.frame, width=280)
        self.label_mdp = ctk.CTkLabel(self.frame, text="Mot de passe :", anchor="w")
        self.entry_password = ctk.CTkEntry(self.frame, show="*", width=280)

        self.label_email.pack(fill="x", padx=20, pady=(10, 0))
        self.entry_email.pack(padx=20, pady=(0, 5))
        self.label_mdp.pack(fill="x", padx=20, pady=(10, 0))
        self.entry_password.pack(padx=20, pady=(0, 5))

        self.btn_submit = ctk.CTkButton(self.frame, text="Se connecter", command=self.handle_submit, width=200)
        self.btn_submit.pack(pady=20)

        self.btn_toggle = ctk.CTkButton(self.frame, text="Pas de compte ? S'inscrire", fg_color="transparent",
            text_color="#1A237E", hover_color="#E8EAF6", command=self.toggle_mode)
        self.btn_toggle.pack(pady=5)

        self.label_error = ctk.CTkLabel(self.frame, text="", text_color="red")
        self.label_error.pack(pady=5)

        self.is_login_mode = True

    def toggle_mode(self):
        self.is_login_mode = not self.is_login_mode
        self.label_error.configure(text="")
        if self.is_login_mode:
            self.label_title.configure(text="Connexion")
            self.btn_submit.configure(text="Se connecter")
            self.btn_toggle.configure(text="Pas de compte ? S'inscrire")
            self.label_nom.pack_forget(); self.entry_nom.pack_forget()
            self.label_prenom.pack_forget(); self.entry_prenom.pack_forget()
        else:
            self.label_title.configure(text="Inscription")
            self.btn_submit.configure(text="S'inscrire")
            self.btn_toggle.configure(text="Déjà un compte ? Se connecter")
            self.label_nom.pack(fill="x", padx=20, pady=(10, 0), before=self.label_email)
            self.entry_nom.pack(padx=20, pady=(0, 5), before=self.label_email)
            self.label_prenom.pack(fill="x", padx=20, pady=(10, 0), before=self.label_email)
            self.entry_prenom.pack(padx=20, pady=(0, 5), before=self.label_email)

    def handle_submit(self):
        self.label_error.configure(text="")
        email = self.entry_email.get().strip()
        password = self.entry_password.get().strip()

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
