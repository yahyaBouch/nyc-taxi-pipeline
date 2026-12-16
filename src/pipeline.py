from silver import traiter_mois
from telecharger import telecharger

MOIS = [(2025, m) for m in range(1, 13)]


def lancer(mois_a_traiter):
    for annee, mois in mois_a_traiter:
        fichier = telecharger(annee, mois)
        traiter_mois(fichier)


if __name__ == "__main__":
    lancer(MOIS)