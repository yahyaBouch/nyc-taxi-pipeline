from pyspark.sql import SparkSession
from pyspark.sql import functions as F

DISTANCE_MAX_MILES = 100


def nettoyer_spark(df, debut, fin):
    depart = F.col("tpep_pickup_datetime")
    arrivee = F.col("tpep_dropoff_datetime")
    debut_ts = F.lit(debut).cast("timestamp_ntz")
    fin_ts = F.lit(fin).cast("timestamp_ntz")

    raison = (
        F.when(arrivee < depart, "arrivee_avant_depart")
        .when((depart < debut_ts) | (depart >= fin_ts), "hors_periode")
        .when(F.col("fare_amount") < 0, "montant_negatif")
        .when(
            (F.col("trip_distance") <= 0) & (F.col("fare_amount") <= 0),
            "distance_et_prix_nuls",
        )
        .when(F.col("trip_distance") > DISTANCE_MAX_MILES, "distance_aberrante")
    )

    avec_raison = df.withColumn("raison_rejet", raison)
    propres = avec_raison.filter(F.col("raison_rejet").isNull()).drop("raison_rejet")
    rejets = avec_raison.filter(F.col("raison_rejet").isNotNull())
    return propres, rejets


if __name__ == "__main__":
    spark = SparkSession.builder.master("local[*]").appName("nettoyer").getOrCreate()
    df = spark.read.parquet("data/raw/yellow_tripdata_2025-01.parquet")
    propres, rejets = nettoyer_spark(df, "2025-01-01", "2025-02-01")
    print("Propres  :", propres.count())
    print("Rejetées :", rejets.count())
    rejets.groupBy("raison_rejet").count().orderBy("raison_rejet").show()
    spark.stop()