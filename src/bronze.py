from pathlib import Path

import requests
from botocore.exceptions import ClientError

from s3_client import creer_client, nom_bucket

URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_{annee}-{mois:02d}.parquet"


def telecharger(annee, mois, dossier="data/raw"):
    fichier = Path(dossier) / f"yellow_tripdata_{annee}-{mois:02d}.parquet"
    if fichier.exists():
        print("Déjà présent :", fichier)
        return fichier

    fichier.parent.mkdir(parents=True, exist_ok=True)
    reponse = requests.get(URL.format(annee=annee, mois=mois), stream=True, timeout=60)
    reponse.raise_for_status()

    temporaire = fichier.with_suffix(".part")
    with open(temporaire, "wb") as f:
        for morceau in reponse.iter_content(chunk_size=1024 * 1024):
            f.write(morceau)
    temporaire.replace(fichier)

    print("Téléchargé :", fichier)
    return fichier


def existe(s3, cle):
    try:
        s3.head_object(Bucket=nom_bucket(), Key=cle)
        return True
    except ClientError as erreur:
        if erreur.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            return False
        raise


def envoyer_brut(fichier):
    s3 = creer_client()
    cle = f"raw/{Path(fichier).name}"
    if existe(s3, cle):
        print("Déjà dans S3 :", cle)
        return cle
    s3.upload_file(str(fichier), nom_bucket(), cle)
    print("Envoyé dans S3 :", cle)
    return cle