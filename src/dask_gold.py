import dask
import dask.dataframe as dd
import pandas as pd

from pandas_gold import COLONNES, nettoyer_pandas
from periodes import MOIS, bornes


def resumer_jours_dask(propres):
    return (
        propres.assign(jour=propres["tpep_pickup_datetime"].dt.floor("D"))
        .groupby("jour")
        .agg(
            {
                "total_amount": ["size", "sum"],
                "trip_distance": ["mean"],
                "tip_amount": ["sum"],
            }
        )
    )


def gold_dask_annee():
    resumes = []
    for mois in MOIS:
        df = dd.read_parquet(
            f"data/raw/yellow_tripdata_{mois}.parquet", columns=COLONNES
        )
        debut, fin = bornes(mois)
        propres, _ = nettoyer_pandas(df, debut, fin)
        resumes.append(resumer_jours_dask(propres))

    resultats = dask.compute(*resumes)

    gold = pd.concat(resultats)
    gold.columns = ["nb_courses", "chiffre_affaires", "distance_moyenne", "pourboires"]
    gold = gold.round(2).reset_index()
    gold["jour"] = gold["jour"].dt.date
    return gold.sort_values("jour").reset_index(drop=True)


if __name__ == "__main__":
    gold = gold_dask_annee()
    print("Jours :", len(gold))
    print("Total courses :", gold["nb_courses"].sum())
    print(gold.head())