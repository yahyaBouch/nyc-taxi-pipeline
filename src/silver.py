from datetime import datetime
from pathlib import Path

import polars as pl
from nettoyer import nettoyer


def traiter_mois(fichier_raw):
    nom = fichier_raw.stem.split("_")[-1]
    annee = int(nom[:4])
    mois = int(nom[5:7])
    debut = datetime(annee, mois, 1)
    fin = datetime(annee + 1, 1, 1) if mois == 12 else datetime(annee, mois + 1, 1)

    sortie_silver = Path("data/silver") / f"yellow_{nom}.parquet"
    sortie_rejets = Path("data/quarantaine") / f"yellow_{nom}.parquet"
    if sortie_silver.exists() and sortie_rejets.exists():
        print("Déjà traité :", nom)
        return

    df = pl.read_parquet(fichier_raw)
    propres, rejets = nettoyer(df, debut, fin)
    assert propres.height + rejets.height == df.height

    sortie_silver.parent.mkdir(parents=True, exist_ok=True)
    sortie_rejets.parent.mkdir(parents=True, exist_ok=True)
    propres.write_parquet(sortie_silver)
    rejets.write_parquet(sortie_rejets)
    print(nom, ": propres", propres.height, "| rejetées", rejets.height)


if __name__ == "__main__":
    for fichier in sorted(Path("data/raw").glob("yellow_tripdata_*.parquet")):
        traiter_mois(fichier)