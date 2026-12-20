import time
from statistics import median

from pyspark.sql import SparkSession

from dask_gold import gold_dask_annee
from pandas_gold import gold_pandas_annee
from polars_gold import gold_polars_annee
from spark_gold import gold_spark_annee

REPETITIONS = 3
TOLERANCE = 0.01
MONTANTS = ("chiffre_affaires", "distance_moyenne", "pourboires")


def compter_ecarts(lignes, reference):
    par_jour = {ligne["jour"]: ligne for ligne in reference}
    ecarts = abs(len(lignes) - len(reference))
    for ligne in lignes:
        ref = par_jour.get(ligne["jour"])
        if ref is None or ligne["nb_courses"] != ref["nb_courses"]:
            ecarts += 1
            continue
        if any(abs(ligne[c] - ref[c]) > TOLERANCE for c in MONTANTS):
            ecarts += 1
    return ecarts


def chronometrer(fonction):
    depart = time.perf_counter()
    resultat = fonction()
    return resultat, time.perf_counter() - depart


if __name__ == "__main__":
    spark = SparkSession.builder.master("local[*]").appName("benchmark").getOrCreate()

    outils = {
        "Polars": lambda: gold_polars_annee().to_dicts(),
        "PySpark": lambda: [
            ligne.asDict() for ligne in gold_spark_annee(spark).collect()
        ],
        "Pandas": lambda: gold_pandas_annee().to_dict("records"),
        "Dask": lambda: gold_dask_annee().to_dict("records"),
    }

    reference = None
    resultats = []
    for nom, fonction in outils.items():
        durees = []
        for _ in range(REPETITIONS):
            lignes, duree = chronometrer(fonction)
            durees.append(duree)
        if reference is None:
            reference = lignes
        ecarts = compter_ecarts(lignes, reference)
        resultats.append((nom, min(durees), median(durees), ecarts))
        print(f"{nom} terminé : {min(durees):.1f} s, {ecarts} écart(s)")

    spark.stop()

    print()
    print(f"{'Outil':<10}{'Meilleur (s)':>14}{'Médian (s)':>12}{'Écarts':>8}")
    for nom, meilleur, med, ecarts in resultats:
        print(f"{nom:<10}{meilleur:>14.1f}{med:>12.1f}{ecarts:>8}")