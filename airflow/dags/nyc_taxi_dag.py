from datetime import datetime, timedelta

from airflow.sdk import Param, dag, get_current_context, task


def mois_a_traiter():
    contexte = get_current_context()
    mois = contexte["params"]["mois"]
    if mois:
        return mois
    return contexte["logical_date"].strftime("%Y-%m")


@dag(
    dag_id="nyc_taxi_pipeline",
    start_date=datetime(2025, 1, 1),
    end_date=datetime(2025, 12, 1),
    schedule="@monthly",
    catchup=False,
    max_active_runs=1,
    params={"mois": Param(None, type=["null", "string"])},
    default_args={"retries": 2, "retry_delay": timedelta(minutes=1)},
)
def nyc_taxi_pipeline():
    @task
    def bronze():
        from bronze import envoyer_brut, telecharger

        annee, numero = map(int, mois_a_traiter().split("-"))
        fichier = telecharger(annee, numero, dossier="/opt/airflow/data/raw")
        return envoyer_brut(fichier)

    @task
    def silver(cle_raw):
        from silver import traiter_mois

        traiter_mois(cle_raw)

    @task
    def qualite():
        from qualite import verifier_mois

        verifier_mois(mois_a_traiter())

    @task
    def gold():
        from gold import construire_gold_journalier

        construire_gold_journalier()

    @task
    def postgres():
        from gold_postgres import charger_gold

        print("Lignes chargées :", charger_gold())

    silver(bronze()) >> qualite() >> gold() >> postgres()


nyc_taxi_pipeline()