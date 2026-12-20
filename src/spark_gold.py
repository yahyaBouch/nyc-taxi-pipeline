from functools import reduce

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from periodes import MOIS, bornes
from spark_nettoyer import nettoyer_spark


def resumer_jours_spark(propres):
    return (
        propres.withColumn("jour", F.to_date("tpep_pickup_datetime"))
        .groupBy("jour")
        .agg(
            F.count("*").alias("nb_courses"),
            F.round(F.sum("total_amount"), 2).alias("chiffre_affaires"),
            F.round(F.avg("trip_distance"), 2).alias("distance_moyenne"),
            F.round(F.sum("tip_amount"), 2).alias("pourboires"),
        )
        .orderBy("jour")
    )


def gold_spark_annee(spark):
    resumes = []
    for mois in MOIS:
        df = spark.read.parquet(f"data/raw/yellow_tripdata_{mois}.parquet")
        debut, fin = bornes(mois)
        propres, _ = nettoyer_spark(df, debut, fin)
        resumes.append(resumer_jours_spark(propres))
    return reduce(DataFrame.unionByName, resumes).orderBy("jour")