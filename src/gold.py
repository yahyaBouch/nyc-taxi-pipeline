import polars as pl

from s3_client import creer_client, ecrire_parquet, lire_parquet, nom_bucket


def resumer_jours(df):
    return (
        df.with_columns(pl.col("tpep_pickup_datetime").dt.date().alias("jour"))
        .group_by("jour")
        .agg(
            pl.len().alias("nb_courses"),
            pl.col("total_amount").sum().round(2).alias("chiffre_affaires"),
            pl.col("trip_distance").mean().round(2).alias("distance_moyenne"),
            pl.col("tip_amount").sum().round(2).alias("pourboires"),
        )
    )


def construire_gold_journalier():
    s3 = creer_client()
    reponse = s3.list_objects_v2(Bucket=nom_bucket(), Prefix="silver/")
    cles = sorted(objet["Key"] for objet in reponse.get("Contents", []))
    resumes = [resumer_jours(lire_parquet(s3, cle)) for cle in cles]
    resume = pl.concat(resumes).sort("jour")
    ecrire_parquet(s3, resume, "gold/resume_journalier.parquet")
    return resume


if __name__ == "__main__":
    print(construire_gold_journalier())