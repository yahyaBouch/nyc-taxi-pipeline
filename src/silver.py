from datetime import datetime
from pathlib import Path

from nettoyer import nettoyer
from s3_client import creer_client, ecrire_parquet, existe, lire_parquet, nom_bucket


def traiter_mois(cle_raw):
    s3 = creer_client()
    nom = Path(cle_raw).stem.split("_")[-1]
    annee = int(nom[:4])
    mois = int(nom[5:7])
    debut = datetime(annee, mois, 1)
    fin = datetime(annee + 1, 1, 1) if mois == 12 else datetime(annee, mois + 1, 1)

    cle_silver = f"silver/yellow_{nom}.parquet"
    cle_rejets = f"quarantaine/yellow_{nom}.parquet"
    if existe(s3, cle_silver) and existe(s3, cle_rejets):
        print("Déjà traité :", nom)
        return

    df = lire_parquet(s3, cle_raw)
    propres, rejets = nettoyer(df, debut, fin)
    assert propres.height + rejets.height == df.height

    ecrire_parquet(s3, propres, cle_silver)
    ecrire_parquet(s3, rejets, cle_rejets)
    print(nom, ": propres", propres.height, "| rejetées", rejets.height)


if __name__ == "__main__":
    s3 = creer_client()
    reponse = s3.list_objects_v2(Bucket=nom_bucket(), Prefix="raw/")
    for cle in sorted(objet["Key"] for objet in reponse.get("Contents", [])):
        traiter_mois(cle)