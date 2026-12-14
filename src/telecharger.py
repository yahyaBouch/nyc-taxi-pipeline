from pathlib import Path

import requests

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


if __name__ == "__main__":
    telecharger(2025, 2)