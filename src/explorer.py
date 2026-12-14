from datetime import datetime

import polars as pl

df = pl.read_parquet("data/raw/yellow_tripdata_2025-01.parquet")

print("Lignes :", df.height)
print("Montant négatif :", df.filter(pl.col("fare_amount") < 0).height)
print("Distance nulle ou négative :", df.filter(pl.col("trip_distance") <= 0).height)
print(
    "Arrivée avant départ :",
    df.filter(pl.col("tpep_dropoff_datetime") < pl.col("tpep_pickup_datetime")).height,
)
print(
    "Départ hors janvier 2025 :",
    df.filter(
        (pl.col("tpep_pickup_datetime") < datetime(2025, 1, 1))
        | (pl.col("tpep_pickup_datetime") >= datetime(2025, 2, 1))
    ).height,
)
print("Passagers vides :", df["passenger_count"].null_count())