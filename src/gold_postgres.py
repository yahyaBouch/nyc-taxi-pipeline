from sqlalchemy import text

from pg_client import creer_moteur
from s3_client import creer_client, lire_parquet

CREER_TABLE = text("""
    CREATE TABLE IF NOT EXISTS gold_resume_journalier (
        jour DATE PRIMARY KEY,
        nb_courses INTEGER NOT NULL,
        chiffre_affaires NUMERIC(14, 2) NOT NULL,
        distance_moyenne NUMERIC(6, 2) NOT NULL,
        pourboires NUMERIC(14, 2) NOT NULL
    )
""")

INSERER = text("""
    INSERT INTO gold_resume_journalier
        (jour, nb_courses, chiffre_affaires, distance_moyenne, pourboires)
    VALUES
        (:jour, :nb_courses, :chiffre_affaires, :distance_moyenne, :pourboires)
    ON CONFLICT (jour) DO UPDATE SET
        nb_courses = EXCLUDED.nb_courses,
        chiffre_affaires = EXCLUDED.chiffre_affaires,
        distance_moyenne = EXCLUDED.distance_moyenne,
        pourboires = EXCLUDED.pourboires
""")


def charger_gold():
    gold = lire_parquet(creer_client(), "gold/resume_journalier.parquet")
    lignes = gold.to_dicts()
    with creer_moteur().begin() as connexion:
        connexion.execute(CREER_TABLE)
        connexion.execute(INSERER, lignes)
    return len(lignes)


if __name__ == "__main__":
    print("Lignes chargées dans PostgreSQL :", charger_gold())