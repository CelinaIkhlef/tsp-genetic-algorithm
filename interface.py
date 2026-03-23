import tkinter as tk
import random
import threading

from constantes import (
    NB_VILLES_MIN, NB_VILLES_MAX, NB_VILLES_DEFAUT,
    MUTATION_MIN, MUTATION_MAX, MUTATION_DEFAUT,
    GENERATIONS_MIN, GENERATIONS_MAX, GENERATIONS_DEFAUT, GENERATIONS_PAS,
    VILLES_FR
)
from algorithme import creer_population, generation_suivante, distance_totale, quicksort

LARGEUR_CANVAS    = 680
HAUTEUR_CANVAS    = 480
MARGE             = 35
RAYON_VILLE       = 5
COULEUR_FOND      = "white"
COULEUR_VILLE     = "#1d3557"
COULEUR_DEPART    = "#2dc653"
COULEUR_TRAJET    = "#e63946"
COULEUR_TEXTE     = "#1d3557"


class Application(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Voyageur de Commerce — Algorithme Génétique")
        self.resizable(False, False)
        self.configure(bg="#f0f0f0")

        self.coord           = []
        self.noms            = []
        self.population      = []
        self.meilleur_trajet = []
        self.meilleure_dist  = 0.0
        self.dist_initiale   = 0.0
        self.numero_gen      = 0
        self.en_cours        = False

        self.construire_interface()
        self.mettre_a_jour_boutons()

    def construire_interface(self):
        barre = tk.Frame(self, bg="#f0f0f0", pady=6)
        barre.pack(fill="x", padx=10)

        tk.Label(barre, text="Generations :", bg="#f0f0f0").pack(side="left", padx=(0, 2))
        self.var_generations = tk.IntVar(value=GENERATIONS_DEFAUT)
        self.spin_generations = tk.Spinbox(
            barre, from_=GENERATIONS_MIN, to=GENERATIONS_MAX,
            increment=GENERATIONS_PAS, textvariable=self.var_generations,
            width=5, font=("Arial", 10)
        )
        self.spin_generations.pack(side="left", padx=(0, 14))

        tk.Label(barre, text="Mutation (%) :", bg="#f0f0f0").pack(side="left", padx=(0, 2))
        self.var_mutation = tk.DoubleVar(value=MUTATION_DEFAUT)
        self.spin_mutation = tk.Spinbox(
            barre, from_=MUTATION_MIN, to=MUTATION_MAX,
            increment=0.5, textvariable=self.var_mutation,
            width=4, font=("Arial", 10), format="%.1f"
        )
        self.spin_mutation.pack(side="left", padx=(0, 14))

        tk.Label(barre, text="Nb villes :", bg="#f0f0f0").pack(side="left", padx=(0, 2))
        self.var_nb_villes = tk.IntVar(value=NB_VILLES_DEFAUT)
        self.spin_nb_villes = tk.Spinbox(
            barre, from_=NB_VILLES_MIN, to=NB_VILLES_MAX,
            textvariable=self.var_nb_villes,
            width=4, font=("Arial", 10)
        )
        self.spin_nb_villes.pack(side="left", padx=(0, 14))

        self.btn_generer = tk.Button(barre, text="Generer",
                                     command=self.generer_villes, width=9)
        self.btn_generer.pack(side="left", padx=3)

        self.btn_effacer = tk.Button(barre, text="Effacer",
                                     command=self.effacer, width=7)
        self.btn_effacer.pack(side="left", padx=3)

        self.btn_lancer = tk.Button(barre, text="Lancer",
                                    command=self.basculer,
                                    width=7, bg="#4CAF50", fg="white",
                                    activebackground="#45a049")
        self.btn_lancer.pack(side="left", padx=3)

        self.canvas = tk.Canvas(self, width=LARGEUR_CANVAS, height=HAUTEUR_CANVAS,
                                bg=COULEUR_FOND, relief="sunken", bd=1)
        self.canvas.pack(padx=10, pady=(0, 4))
        self.canvas.bind("<Button-1>", self.clic_sur_carte)

        self.var_statut = tk.StringVar(
            value="Generez des villes ou cliquez sur la carte pour commencer.")
        tk.Label(self, textvariable=self.var_statut, anchor="w",
                 bg="#f0f0f0", font=("Arial", 9), fg="#333"
                 ).pack(fill="x", padx=10, pady=(0, 6))

    def mettre_a_jour_boutons(self):
        assez = len(self.coord) >= NB_VILLES_MIN
        if self.en_cours:
            self.btn_generer.config(state="disabled")
            self.btn_effacer.config(state="disabled")
            self.btn_lancer.config(text="Arreter", state="normal",
                                   bg="#f44336", activebackground="#d32f2f")
            self.spin_nb_villes.config(state="disabled")
            self.spin_mutation.config(state="disabled")
            self.spin_generations.config(state="disabled")
        else:
            self.btn_generer.config(state="normal")
            self.btn_effacer.config(state="normal" if self.coord else "disabled")
            self.btn_lancer.config(
                text="Lancer",
                state="normal" if assez else "disabled",
                bg="#4CAF50", activebackground="#45a049"
            )
            self.spin_nb_villes.config(state="normal")
            self.spin_mutation.config(state="normal")
            self.spin_generations.config(state="normal")

    def vers_pixels(self, nx, ny):
        px = MARGE + nx * (LARGEUR_CANVAS - 2 * MARGE)
        py = MARGE + ny * (HAUTEUR_CANVAS - 2 * MARGE)
        return px, py

    def vers_normalise(self, px, py):
        nx = (px - MARGE) / (LARGEUR_CANVAS - 2 * MARGE)
        ny = (py - MARGE) / (HAUTEUR_CANVAS - 2 * MARGE)
        return max(0.0, min(1.0, nx)), max(0.0, min(1.0, ny))

    def clic_sur_carte(self, evenement):
        if self.en_cours:
            return
        nb_max = self.var_nb_villes.get()
        if len(self.coord) >= nb_max:
            self.var_statut.set(
                f"Limite atteinte : {nb_max} villes max. "
                f"Augmentez 'Nb villes' ou cliquez sur Effacer.")
            return
        nx, ny = self.vers_normalise(evenement.x, evenement.y)
        noms_utilises = set(self.noms)
        noms_disponibles = [v for v in VILLES_FR if v not in noms_utilises]
        self.coord.append((nx, ny))
        self.noms.append(noms_disponibles[0])
        self.dessiner()
        nb = len(self.coord)
        self.var_statut.set(
            f"{nb}/{nb_max} villes placees." +
            (" Maximum atteint." if nb == nb_max else " Cliquez pour ajouter."))
        self.mettre_a_jour_boutons()

    def generer_villes(self):
        n = self.var_nb_villes.get()
        if n < NB_VILLES_MIN:
            n = NB_VILLES_MIN
            self.var_nb_villes.set(n)
        if n > NB_VILLES_MAX:
            n = NB_VILLES_MAX
            self.var_nb_villes.set(n)
        self.coord = [(random.random(), random.random()) for _ in range(n)]
        self.noms = VILLES_FR[:n]
        self.reinitialiser()
        self.dessiner()
        self.var_statut.set(
            f"{n} villes generees. Choisissez un taux de mutation et cliquez sur Lancer.")
        self.mettre_a_jour_boutons()

    def effacer(self):
        self.coord = []
        self.noms  = []
        self.reinitialiser()
        self.canvas.delete("all")
        self.var_statut.set("Canvas vide. Generez des villes ou cliquez sur la carte.")
        self.mettre_a_jour_boutons()

    def reinitialiser(self):
        self.population      = []
        self.meilleur_trajet = []
        self.meilleure_dist  = 0.0
        self.dist_initiale   = 0.0
        self.numero_gen      = 0

    def basculer(self):
        if self.en_cours:
            self.en_cours = False
            self.mettre_a_jour_boutons()
            self.var_statut.set(self.texte_statut() + "  —  Arrete.")
        else:
            self.lancer()

    def lancer(self):
        if not self.population:
            self.population      = creer_population(len(self.coord))
            self.population      = quicksort(self.population, self.coord)
            premier              = self.population[0]
            self.meilleur_trajet = premier[:]
            self.dist_initiale   = distance_totale(premier, self.coord)
            self.meilleure_dist  = self.dist_initiale

        self.en_cours = True
        self.mettre_a_jour_boutons()
        threading.Thread(target=self.boucle, daemon=True).start()

    def boucle(self):
        taux   = self.var_mutation.get()
        if taux < MUTATION_MIN:
            taux = MUTATION_MIN
            self.var_mutation.set(taux)
        if taux > MUTATION_MAX:
            taux = MUTATION_MAX
            self.var_mutation.set(taux)
        taux   = taux / 100.0
        nb_gen = self.var_generations.get()
        if nb_gen < GENERATIONS_MIN:
            nb_gen = GENERATIONS_MIN
            self.var_generations.set(nb_gen)
        if nb_gen > GENERATIONS_MAX:
            nb_gen = GENERATIONS_MAX
            self.var_generations.set(nb_gen)
        while self.en_cours and self.numero_gen < nb_gen:
            self.population = generation_suivante(self.population, self.coord, taux)
            self.numero_gen = self.numero_gen + 1
            meilleur = self.population[0]
            for ind in self.population[1:]:
                if distance_totale(ind, self.coord) < distance_totale(meilleur, self.coord):
                    meilleur = ind
            d = distance_totale(meilleur, self.coord)
            if d < self.meilleure_dist:
                self.meilleure_dist  = d
                self.meilleur_trajet = meilleur[:]
            self.after(0, self.rafraichir)
        if self.numero_gen >= nb_gen:
            self.after(0, self.terminer)

    def terminer(self):
        self.en_cours = False
        self.mettre_a_jour_boutons()
        self.var_statut.set(
            self.texte_statut() +
            f"  —  Termine ({self.var_generations.get()} generations).")

    def rafraichir(self):
        self.dessiner()
        self.var_statut.set(self.texte_statut())

    def texte_statut(self):
        if self.dist_initiale > 0:
            taux     = self.var_mutation.get()
            nb_gen   = self.var_generations.get()
            amelio   = (1 - self.meilleure_dist / self.dist_initiale) * 100
            return (
                f"Mutation {taux:.1f}%   |   "
                f"Gen {self.numero_gen}/{nb_gen}   |   "
                f"Dist. initiale : {self.dist_initiale:.2f}   |   "
                f"Meilleure : {self.meilleure_dist:.2f}   |   "
                f"Amelioration : {amelio:.1f}%"
            )
        return ""

    def dessiner(self):
        self.canvas.delete("all")
        self.dessiner_trajet()
        self.dessiner_villes()

    def dessiner_trajet(self):
        if not self.meilleur_trajet or len(self.meilleur_trajet) < 2:
            return
        points = []
        for idx in self.meilleur_trajet:
            points.extend(self.vers_pixels(*self.coord[idx]))
        points.extend(self.vers_pixels(*self.coord[self.meilleur_trajet[0]]))
        self.canvas.create_line(points, fill=COULEUR_TRAJET, width=2)

    def dessiner_villes(self):
        for i in range(len(self.coord)):
            nx, ny = self.coord[i]
            px, py = self.vers_pixels(nx, ny)
            if self.meilleur_trajet and i == self.meilleur_trajet[0]:
                couleur = COULEUR_DEPART
            else:
                couleur = COULEUR_VILLE
            self.canvas.create_oval(
                px - RAYON_VILLE, py - RAYON_VILLE,
                px + RAYON_VILLE, py + RAYON_VILLE,
                fill=couleur, outline=couleur
            )
            nom = self.noms[i]
            self.canvas.create_text(
                px, py - 10, text=nom,
                font=("Arial", 7), fill=COULEUR_TEXTE, anchor="s"
            )