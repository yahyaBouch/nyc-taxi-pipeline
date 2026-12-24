from prefect import flow, task

from bronze import envoyer_brut, telecharger
from gold import construire_gold_journalier
from gold_postgres import charger_gold
from qualite import verifier_mois
from silver import traiter_mois


@task(retries=2, retry_delay_seconds=60)
def bronze(mois):
    annee, numero = map(int, mois.split("-"))
    fichier = telecharger(annee, numero)
    return envoyer_brut(fichier)


@task
def silver(cle_raw):
    traiter_mois(cle_raw)


@task
def qualite(mois):
    verifier_mois(mois)


@task
def gold():
    construire_gold_journalier()


@task
def postgres():
    return charger_gold()


@flow(name="nyc-taxi-pipeline", log_prints=True)
def pipeline_mensuel(mois: str = "2025-01"):
    cle_raw = bronze(mois)
    silver(cle_raw)
    qualite(mois)
    gold()
    print("Lignes chargées :", postgres())


if __name__ == "__main__":
    pipeline_mensuel()