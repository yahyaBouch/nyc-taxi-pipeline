from datetime import datetime

import polars as pl

from gold import resumer_jours
from nettoyer import nettoyer
from pandas_gold import COLONNES
from periodes import MOIS, bornes


def gold_polars_annee():
    resumes = []
    for mois in MOIS:
        df = pl.read_parquet(
            f"data/raw/yellow_tripdata_{mois}.parquet", columns=COLONNES
        )
        debut_txt, fin_txt = bornes(mois)
        debut = datetime.fromisoformat(debut_txt)
        fin = datetime.fromisoformat(fin_txt)
        propres, _ = nettoyer(df, debut, fin)
        resumes.append(resumer_jours(propres))
    return pl.concat(resumes).sort("jour")


if __name__ == "__main__":
    gold = gold_polars_annee()
    print("Jours :", gold.height)
    print("Total courses :", gold["nb_courses"].sum())
    print(gold.head(5))