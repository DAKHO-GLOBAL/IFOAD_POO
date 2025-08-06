# main.py - Système de Gestion de Bibliothèque
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

# Classe de base pour les personnes
class Personne:
    def __init__(self, nom, prenom, id_personne):
        self.nom = nom
        self.prenom = prenom
        self.id_personne = id_personne
    
    def get_nom_complet(self):
        return f"{self.prenom} {self.nom}"

# Classe Membre héritant de Personne
class Membre(Personne):
    def __init__(self, nom, prenom, id_personne, email):
        super().__init__(nom, prenom, id_personne)
        self.email = email
        self.emprunts = []  # Agrégation avec Emprunt
    
    def ajouter_emprunt(self, emprunt):
        self.emprunts.append(emprunt)
    
    def retirer_emprunt(self, emprunt):
        if emprunt in self.emprunts:
            self.emprunts.remove(emprunt)

# Classe Livre
class Livre:
    def __init__(self, titre, auteur, isbn):
        self.titre = titre
        self.auteur = auteur
        self.isbn = isbn
        self.disponible = True
    
    def emprunter(self):
        if self.disponible:
            self.disponible = False
            return True
        return False
    
    def retourner(self):
        self.disponible = True

# Classe Emprunt (association entre Membre et Livre)
class Emprunt:
    def __init__(self, membre, livre):
        self.membre = membre
        self.livre = livre
        self.date_emprunt = datetime.now()
        self.date_retour_prevue = self.date_emprunt + timedelta(days=14)
        self.date_retour_effective = None

# Classe Bibliothèque (composition avec livres et membres)
class Bibliotheque:
    def __init__(self, nom):
        self.nom = nom
        self.livres = []  # Composition
        self.membres = []  # Composition
        self.emprunts_actifs = []
    
    def ajouter_livre(self, livre):
        self.livres.append(livre)
    
    def ajouter_membre(self, membre):
        self.membres.append(membre)
    
    def rechercher_livre(self, critere):
        resultats = []
        for livre in self.livres:
            if (critere.lower() in livre.titre.lower() or 
                critere.lower() in livre.auteur.lower() or
                critere in livre.isbn):
                resultats.append(livre)
        return resultats
    
    def emprunter_livre(self, membre_id, isbn):
        membre = self.trouver_membre(membre_id)
        livre = self.trouver_livre_isbn(isbn)
        
        if membre and livre and livre.disponible:
            if livre.emprunter():
                emprunt = Emprunt(membre, livre)
                self.emprunts_actifs.append(emprunt)
                membre.ajouter_emprunt(emprunt)
                return True
        return False
    
    def retourner_livre(self, isbn):
        for emprunt in self.emprunts_actifs[:]:
            if emprunt.livre.isbn == isbn:
                emprunt.livre.retourner()
                emprunt.date_retour_effective = datetime.now()
                emprunt.membre.retirer_emprunt(emprunt)
                self.emprunts_actifs.remove(emprunt)
                return True
        return False
    
    def trouver_membre(self, membre_id):
        for membre in self.membres:
            if membre.id_personne == membre_id:
                return membre
        return None
    
    def trouver_livre_isbn(self, isbn):
        for livre in self.livres:
            if livre.isbn == isbn:
                return livre
        return None

# Interface Graphique
class BibliothequeGUI:
    def __init__(self):
        self.bibliotheque = Bibliotheque("Bibliothèque Universitaire")
        self.setup_gui()
        self.charger_donnees_exemple()
    
    def setup_gui(self):
        self.root = tk.Tk()
        self.root.title("Gestion de Bibliothèque")
        self.root.geometry("800x600")
        
        # Notebook pour les onglets
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Onglet Livres
        self.frame_livres = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_livres, text="Livres")
        self.setup_livres_tab()
        
        # Onglet Membres
        self.frame_membres = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_membres, text="Membres")
        self.setup_membres_tab()
        
        # Onglet Emprunts
        self.frame_emprunts = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_emprunts, text="Emprunts")
        self.setup_emprunts_tab()
    
    def setup_livres_tab(self):
        # Section ajout livre
        frame_ajout = ttk.LabelFrame(self.frame_livres, text="Ajouter un livre")
        frame_ajout.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(frame_ajout, text="Titre:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.entry_titre = ttk.Entry(frame_ajout, width=30)
        self.entry_titre.grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(frame_ajout, text="Auteur:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.entry_auteur = ttk.Entry(frame_ajout, width=30)
        self.entry_auteur.grid(row=1, column=1, padx=5, pady=2)
        
        ttk.Label(frame_ajout, text="ISBN:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.entry_isbn = ttk.Entry(frame_ajout, width=30)
        self.entry_isbn.grid(row=2, column=1, padx=5, pady=2)
        
        ttk.Button(frame_ajout, text="Ajouter", command=self.ajouter_livre).grid(row=3, column=0, columnspan=2, pady=5)
        
        # Liste des livres
        frame_liste = ttk.LabelFrame(self.frame_livres, text="Liste des livres")
        frame_liste.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.tree_livres = ttk.Treeview(frame_liste, columns=("Titre", "Auteur", "ISBN", "Disponible"), show="headings")
        self.tree_livres.heading("Titre", text="Titre")
        self.tree_livres.heading("Auteur", text="Auteur")
        self.tree_livres.heading("ISBN", text="ISBN")
        self.tree_livres.heading("Disponible", text="Disponible")
        self.tree_livres.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def setup_membres_tab(self):
        # Section ajout membre
        frame_ajout = ttk.LabelFrame(self.frame_membres, text="Ajouter un membre")
        frame_ajout.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(frame_ajout, text="Nom:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.entry_nom_membre = ttk.Entry(frame_ajout, width=25)
        self.entry_nom_membre.grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(frame_ajout, text="Prénom:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.entry_prenom_membre = ttk.Entry(frame_ajout, width=25)
        self.entry_prenom_membre.grid(row=1, column=1, padx=5, pady=2)
        
        ttk.Label(frame_ajout, text="ID:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=2)
        self.entry_id_membre = ttk.Entry(frame_ajout, width=15)
        self.entry_id_membre.grid(row=0, column=3, padx=5, pady=2)
        
        ttk.Label(frame_ajout, text="Email:").grid(row=1, column=2, sticky=tk.W, padx=5, pady=2)
        self.entry_email_membre = ttk.Entry(frame_ajout, width=25)
        self.entry_email_membre.grid(row=1, column=3, padx=5, pady=2)
        
        ttk.Button(frame_ajout, text="Ajouter", command=self.ajouter_membre).grid(row=2, column=0, columnspan=4, pady=5)
        
        # Liste des membres
        frame_liste = ttk.LabelFrame(self.frame_membres, text="Liste des membres")
        frame_liste.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.tree_membres = ttk.Treeview(frame_liste, columns=("Nom", "Prénom", "ID", "Email", "Emprunts"), show="headings")
        self.tree_membres.heading("Nom", text="Nom")
        self.tree_membres.heading("Prénom", text="Prénom")
        self.tree_membres.heading("ID", text="ID")
        self.tree_membres.heading("Email", text="Email")
        self.tree_membres.heading("Emprunts", text="Emprunts actifs")
        self.tree_membres.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def setup_emprunts_tab(self):
        # Section emprunter
        frame_emprunter = ttk.LabelFrame(self.frame_emprunts, text="Emprunter un livre")
        frame_emprunter.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(frame_emprunter, text="ID Membre:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.entry_id_emprunt = ttk.Entry(frame_emprunter, width=15)
        self.entry_id_emprunt.grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(frame_emprunter, text="ISBN Livre:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=2)
        self.entry_isbn_emprunt = ttk.Entry(frame_emprunter, width=20)
        self.entry_isbn_emprunt.grid(row=0, column=3, padx=5, pady=2)
        
        ttk.Button(frame_emprunter, text="Emprunter", command=self.emprunter_livre).grid(row=1, column=0, columnspan=2, pady=5)
        
        # Section retourner
        frame_retourner = ttk.LabelFrame(self.frame_emprunts, text="Retourner un livre")
        frame_retourner.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(frame_retourner, text="ISBN:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.entry_isbn_retour = ttk.Entry(frame_retourner, width=20)
        self.entry_isbn_retour.grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Button(frame_retourner, text="Retourner", command=self.retourner_livre).grid(row=1, column=0, columnspan=2, pady=5)
        
        # Liste des emprunts actifs
        frame_liste = ttk.LabelFrame(self.frame_emprunts, text="Emprunts actifs")
        frame_liste.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.tree_emprunts = ttk.Treeview(frame_liste, columns=("Membre", "Livre", "Date emprunt", "Date retour prévue"), show="headings")
        self.tree_emprunts.heading("Membre", text="Membre")
        self.tree_emprunts.heading("Livre", text="Livre")
        self.tree_emprunts.heading("Date emprunt", text="Date emprunt")
        self.tree_emprunts.heading("Date retour prévue", text="Retour prévu")
        self.tree_emprunts.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        ttk.Button(self.frame_emprunts, text="Actualiser", command=self.actualiser_listes).pack(pady=5)
    
    def ajouter_livre(self):
        titre = self.entry_titre.get().strip()
        auteur = self.entry_auteur.get().strip()
        isbn = self.entry_isbn.get().strip()
        
        if titre and auteur and isbn:
            livre = Livre(titre, auteur, isbn)
            self.bibliotheque.ajouter_livre(livre)
            self.actualiser_liste_livres()
            self.entry_titre.delete(0, tk.END)
            self.entry_auteur.delete(0, tk.END)
            self.entry_isbn.delete(0, tk.END)
            messagebox.showinfo("Succès", "Livre ajouté avec succès!")
        else:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")
    
    def ajouter_membre(self):
        nom = self.entry_nom_membre.get().strip()
        prenom = self.entry_prenom_membre.get().strip()
        id_membre = self.entry_id_membre.get().strip()
        email = self.entry_email_membre.get().strip()
        
        if nom and prenom and id_membre and email:
            membre = Membre(nom, prenom, id_membre, email)
            self.bibliotheque.ajouter_membre(membre)
            self.actualiser_liste_membres()
            self.entry_nom_membre.delete(0, tk.END)
            self.entry_prenom_membre.delete(0, tk.END)
            self.entry_id_membre.delete(0, tk.END)
            self.entry_email_membre.delete(0, tk.END)
            messagebox.showinfo("Succès", "Membre ajouté avec succès!")
        else:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")
    
    def emprunter_livre(self):
        id_membre = self.entry_id_emprunt.get().strip()
        isbn = self.entry_isbn_emprunt.get().strip()
        
        if id_membre and isbn:
            if self.bibliotheque.emprunter_livre(id_membre, isbn):
                self.actualiser_listes()
                self.entry_id_emprunt.delete(0, tk.END)
                self.entry_isbn_emprunt.delete(0, tk.END)
                messagebox.showinfo("Succès", "Livre emprunté avec succès!")
            else:
                messagebox.showerror("Erreur", "Impossible d'emprunter ce livre.")
        else:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")
    
    def retourner_livre(self):
        isbn = self.entry_isbn_retour.get().strip()
        
        if isbn:
            if self.bibliotheque.retourner_livre(isbn):
                self.actualiser_listes()
                self.entry_isbn_retour.delete(0, tk.END)
                messagebox.showinfo("Succès", "Livre retourné avec succès!")
            else:
                messagebox.showerror("Erreur", "Aucun emprunt trouvé pour ce livre.")
        else:
            messagebox.showerror("Erreur", "Veuillez saisir l'ISBN.")
    
    def actualiser_liste_livres(self):
        for item in self.tree_livres.get_children():
            self.tree_livres.delete(item)
        
        for livre in self.bibliotheque.livres:
            disponible = "Oui" if livre.disponible else "Non"
            self.tree_livres.insert("", tk.END, values=(livre.titre, livre.auteur, livre.isbn, disponible))
    
    def actualiser_liste_membres(self):
        for item in self.tree_membres.get_children():
            self.tree_membres.delete(item)
        
        for membre in self.bibliotheque.membres:
            nb_emprunts = len(membre.emprunts)
            self.tree_membres.insert("", tk.END, values=(membre.nom, membre.prenom, membre.id_personne, membre.email, nb_emprunts))
    
    def actualiser_liste_emprunts(self):
        for item in self.tree_emprunts.get_children():
            self.tree_emprunts.delete(item)
        
        for emprunt in self.bibliotheque.emprunts_actifs:
            membre_nom = emprunt.membre.get_nom_complet()
            livre_titre = emprunt.livre.titre
            date_emprunt = emprunt.date_emprunt.strftime("%d/%m/%Y")
            date_retour = emprunt.date_retour_prevue.strftime("%d/%m/%Y")
            self.tree_emprunts.insert("", tk.END, values=(membre_nom, livre_titre, date_emprunt, date_retour))
    
    def actualiser_listes(self):
        self.actualiser_liste_livres()
        self.actualiser_liste_membres()
        self.actualiser_liste_emprunts()
    
    def charger_donnees_exemple(self):
        livres_exemple = [
            Livre("Le Petit Prince", "Antoine de Saint-Exupéry", "978-2-07-040847-2"),
            Livre("1984", "George Orwell", "978-0-452-28423-4"),
            Livre("L'Étranger", "Albert Camus", "978-2-07-036002-4"),
            Livre("Le Parfum de l'absinthe", "Sami Tchak", "978-2-296-04664-0"),
            Livre("Le Soleil noir", "Norbert Zongo", "978-2-02-100578-1"),
            Livre("Les tam-tams de la forêt", "Koulsy Lamko", "978-2-296-01656-8"),
            Livre("Une si longue lettre", "Mariama Bâ", "978-2-02-005431-5"),
            Livre("Le Crépuscule des temps anciens", "Nazi Boni", "978-2-8111-0186-1"),
            Livre("Laure et moi", "Bernard Diénou", "978-2-7466-5460-3"),
        ]
    
        for livre in livres_exemple:
            self.bibliotheque.ajouter_livre(livre)
    
        # Ajouter quelques membres d'exemple
        membres_exemple = [
            Membre("Sanou", "Thibaut", "M001", "thibaut.sanou@faso.bf"),
            Membre("Ouédraogo", "Aïcha", "M002", "aicha.o@faso.bf"),
            Membre("Kaboré", "Moussa", "M003", "m.kabore@faso.bf"),
            Membre("Zongo", "Inès", "M004", "ines.zongo@faso.bf"),
            Membre("Traoré", "Idrissa", "M005", "idrissa.traore@faso.bf"),
            Membre("Sawadogo", "Fatoumata", "M006", "fatou.s@faso.bf"),
            Membre("Compaoré", "Hamidou", "M007", "hamidou.c@faso.bf"),
        ]
    
        for membre in membres_exemple:
            self.bibliotheque.ajouter_membre(membre)
    
        self.actualiser_listes()

    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = BibliothequeGUI()
    app.run()