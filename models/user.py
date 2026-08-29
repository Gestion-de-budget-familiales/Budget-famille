class User:
    def __init__(self, id, nom, prenom, email, mot_de_passe_hash, date_creation):
        self.id = id
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.mot_de_passe_hash = mot_de_passe_hash
        self.date_creation = date_creation
