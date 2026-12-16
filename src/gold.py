from pathlib import Path

import polars as pl


def construire_gold_journalier():
    resume = (
        pl.scan_parquet("data/silver/*.parquet")
        .with_columns(pl.col("tpep_pickup_datetime").dt.date().alias("jour"))
        .group_by("jour")
        .agg(
            pl.len().alias("nb_courses"),
            pl.col("total_amount").sum().round(2).alias("chiffre_affaires"),
            pl.col("trip_distance").mean().round(2).alias("distance_moyenne"),
            pl.col("tip_amount").sum().round(2).alias("pourboires"),
        )
        .sort("jour")
        .collect()
    )
    Path("data/gold").mkdir(parents=True, exist_ok=True)
    resume.write_parquet("data/gold/resume_journalier.parquet")
    return resume


if __name__ == "__main__":
    print(construire_gold_journalier())