import polars as pl


DISTANCE_MAX_MILES = 100


def nettoyer(df, debut, fin):
    df = df.with_columns(
        pl.when(pl.col("tpep_dropoff_datetime") < pl.col("tpep_pickup_datetime"))
        .then(pl.lit("arrivee_avant_depart"))
        .when(
            (pl.col("tpep_pickup_datetime") < debut)
            | (pl.col("tpep_pickup_datetime") >= fin)
        )
        .then(pl.lit("hors_periode"))
        .when(pl.col("fare_amount") < 0)
        .then(pl.lit("montant_negatif"))
        .when((pl.col("trip_distance") <= 0) & (pl.col("fare_amount") <= 0))
        .then(pl.lit("distance_et_prix_nuls"))
        .when(pl.col("trip_distance") > DISTANCE_MAX_MILES)
        .then(pl.lit("distance_aberrante"))
        .otherwise(None)
        .alias("raison_rejet")
    )
    rejets = df.filter(pl.col("raison_rejet").is_not_null())
    propres = (
        df.filter(pl.col("raison_rejet").is_null())
        .drop("raison_rejet")
        .with_columns((pl.col("trip_distance") <= 0).alias("distance_nulle"))
    )
    return propres, rejets