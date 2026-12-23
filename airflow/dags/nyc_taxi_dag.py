from datetime import datetime, timedelta

from airflow.sdk import Param, dag, get_current_context, task


@dag(
    dag_id="nyc_taxi_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    params={"mois": Param("2025-01", type="string")},
    default_args={"retries": 2, "retry_delay": timedelta(minutes=1)},
)
def nyc_taxi_pipeline():
    @task
    def bronze():
        from bronze import envoyer_brut, telecharger

        mois = get_current_context()["params"]["mois"]
        annee, numero = map(int, mois.split("-"))
        fichier = telecharger(annee, numero, dossier="/opt/airflow/data/raw")
        return envoyer_brut(fichier)

    @task
    def silver(cle_raw):
        from silver import traiter_mois

        traiter_mois(cle_raw)

    @task
    def qualite():
        from qualite import verifier_mois

        verifier_mois(get_current_context()["params"]["mois"])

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