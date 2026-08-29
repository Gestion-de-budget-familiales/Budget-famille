class Transaction:
    def __init__(self, id, montant, type, date_transaction, description, id_categorie, id_compte, id_utilisateur):
        self.id = id
        self.montant = montant
        self.type = type
        self.date = date_transaction
        self.description = description
        self.categorie_id = id_categorie
        self.compte_id = id_compte
        self.utilisateur_id = id_utilisateur
