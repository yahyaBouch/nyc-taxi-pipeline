from bronze import envoyer_brut, telecharger
from qualite import verifier_mois
from silver import traiter_mois

MOIS = [(2025, m) for m in range(1, 13)]


def lancer(mois_a_traiter):
    for annee, mois in mois_a_traiter:
        fichier = telecharger(annee, mois)
        cle_raw = envoyer_brut(fichier)
        traiter_mois(cle_raw)
        verifier_mois(f"{annee}-{mois:02d}")


if __name__ == "__main__":
    lancer(MOIS)