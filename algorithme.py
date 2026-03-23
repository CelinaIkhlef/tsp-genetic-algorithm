import random
import math
from constantes import TAILLE_POPULATION, ELITISME, TAILLE_TOURNOI


def distance(ville1, ville2):
    dx = ville1[0] - ville2[0]
    dy = ville1[1] - ville2[1]
    return math.sqrt(dx * dx + dy * dy)


def distance_totale(individu, coord):
    nb = len(individu)
    total = 0.0
    for i in range(nb):
        a = coord[individu[i]]
        b = coord[individu[(i + 1) % nb]]
        total = total + distance(a, b)
    return total


def creer_individu(nb_villes):
    individu = list(range(nb_villes))
    random.shuffle(individu)
    return individu


def creer_population(nb_villes):
    population = []
    for i in range(TAILLE_POPULATION):
        population.append(creer_individu(nb_villes))
    return population


def quicksort(pop, coord):
    if len(pop) <= 1:
        return pop
    pivot = pop[len(pop) // 2]
    pivot_dist = distance_totale(pivot, coord)
    gauche = []
    milieu = []
    droite = []
    for ind in pop:
        d = distance_totale(ind, coord)
        if d < pivot_dist:
            gauche.append(ind)
        elif d > pivot_dist:
            droite.append(ind)
        else:
            milieu.append(ind)
    return quicksort(gauche, coord) + milieu + quicksort(droite, coord)


def selection(population, coord):
    nb = len(population)
    indices = random.sample(range(nb), TAILLE_TOURNOI)
    meilleur = population[indices[0]]
    for k in indices[1:]:
        if distance_totale(population[k], coord) < distance_totale(meilleur, coord):
            meilleur = population[k]
    return meilleur[:]


def croisement(parent1, parent2):
    nb = len(parent1)
    i = random.randint(0, nb - 2)
    j = random.randint(i + 1, nb - 1)
    enfant = [-1] * nb
    enfant[i:j + 1] = parent1[i:j + 1]
    villes_placees = set(enfant[i:j + 1])
    pos = (j + 1) % nb
    for gene in parent2[j + 1:] + parent2[:j + 1]:
        if gene not in villes_placees:
            enfant[pos] = gene
            villes_placees.add(gene)
            pos = (pos + 1) % nb
    return enfant


def mutation1(individu, taux):
    individu = individu[:]
    if random.random() < taux:
        i = random.randint(0, len(individu) - 1)
        j = random.randint(0, len(individu) - 1)
        individu[i], individu[j] = individu[j], individu[i]
    return individu


def mutation2(individu, taux):
    individu = individu[:]
    if random.random() < taux / 2:
        i = random.randint(0, len(individu) - 2)
        j = random.randint(i + 1, len(individu) - 1)
        individu[i:j + 1] = reversed(individu[i:j + 1])
    return individu


def generation_suivante(population, coord, taux):
    pop_triee = quicksort(population, coord)
    nouvelle = []
    for i in range(ELITISME):
        nouvelle.append(pop_triee[i])
    while len(nouvelle) < TAILLE_POPULATION:
        parent1 = selection(pop_triee, coord)
        parent2 = selection(pop_triee, coord)
        enfant = croisement(parent1, parent2)
        enfant = mutation1(enfant, taux)
        enfant = mutation2(enfant, taux)
        nouvelle.append(enfant)
    return nouvelle