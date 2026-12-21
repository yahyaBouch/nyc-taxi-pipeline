import pandas as pd

from periodes import MOIS, bornes

DISTANCE_MAX_MILES = 100
COLONNES = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "fare_amount",
    "trip_distance",
    "total_amount",
    "tip_amount",
]


def nettoyer_pandas(df, debut, fin):
    depart = df["tpep_pickup_datetime"]
    arrivee = df["tpep_dropoff_datetime"]
    rejet = (
        (arrivee < depart)
        | (depart < pd.Timestamp(debut))
        | (depart >= pd.Timestamp(fin))
        | (df["fare_amount"] < 0)
        | ((df["trip_distance"] <= 0) & (df["fare_amount"] <= 0))
        | (df["trip_distance"] > DISTANCE_MAX_MILES)
    )
    return df[~rejet], df[rejet]


def resumer_jours_pandas(propres):
    return (
        propres.assign(jour=propres["tpep_pickup_datetime"].dt.date)
        .groupby("jour")
        .agg(
            nb_courses=("total_amount", "size"),
            chiffre_affaires=("total_amount", "sum"),
            distance_moyenne=("trip_distance", "mean"),
            pourboires=("tip_amount", "sum"),
        )
        .round(2)
        .reset_index()
    )


def gold_pandas_annee():
    resumes = []
    for mois in MOIS:
        df = pd.read_parquet(
            f"data/raw/yellow_tripdata_{mois}.parquet", columns=COLONNES
        )
        debut, fin = bornes(mois)
        propres, _ = nettoyer_pandas(df, debut, fin)
        resumes.append(resumer_jours_pandas(propres))
    return pd.concat(resumes).sort_values("jour").reset_index(drop=True)


if __name__ == "__main__":
    gold = gold_pandas_annee()
    print("Jours :", len(gold))
    print("Total courses :", gold["nb_courses"].sum())
    print(gold.head())