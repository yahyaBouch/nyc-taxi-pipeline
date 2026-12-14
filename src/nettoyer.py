from datetime import datetime
from pathlib import Path

import polars as pl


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


if __name__ == "__main__":
    df = pl.read_parquet("data/raw/yellow_tripdata_2025-01.parquet")
    propres, rejets = nettoyer(df, datetime(2025, 1, 1), datetime(2025, 2, 1))

    assert propres.height + rejets.height == df.height

    print("Lignes au départ :", df.height)
    print("Lignes propres   :", propres.height)
    print("Lignes rejetées  :", rejets.height)
    print(rejets.group_by("raison_rejet").len().sort("len", descending=True))

    Path("data/silver").mkdir(parents=True, exist_ok=True)
    Path("data/quarantaine").mkdir(parents=True, exist_ok=True)
    propres.write_parquet("data/silver/yellow_2025-01.parquet")
    rejets.write_parquet("data/quarantaine/yellow_2025-01.parquet")