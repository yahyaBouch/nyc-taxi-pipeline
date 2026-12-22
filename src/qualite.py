import great_expectations as gx

from periodes import MOIS
from s3_client import creer_client, lire_parquet

TAUX_MIN = 0.02
TAUX_MAX = 0.10
REGLES_AVERTISSEMENT = ["expect_compound_columns_to_be_unique"]

COLONNES_UNIQUES = [
    "VendorID",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "PULocationID",
    "DOLocationID",
    "trip_distance",
    "total_amount",
]


def controler(df):
    contexte = gx.get_context(mode="ephemeral")
    source = contexte.data_sources.add_pandas("pipeline")
    actif = source.add_dataframe_asset(name="silver")
    definition = actif.add_batch_definition_whole_dataframe("mois")
    lot = definition.get_batch(batch_parameters={"dataframe": df})

    regles = gx.ExpectationSuite(name="regles_silver")
    regles.add_expectation(
        gx.expectations.ExpectColumnValuesToNotBeNull(column="tpep_pickup_datetime")
    )
    regles.add_expectation(
        gx.expectations.ExpectColumnValuesToBeBetween(column="fare_amount", min_value=0)
    )
    regles.add_expectation(
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="trip_distance", min_value=0, max_value=100
        )
    )
    regles.add_expectation(
        gx.expectations.ExpectCompoundColumnsToBeUnique(column_list=COLONNES_UNIQUES)
    )
    return lot.validate(regles)


def taux_anormal(nb_propres, nb_rejets):
    taux = nb_rejets / (nb_propres + nb_rejets)
    return not TAUX_MIN <= taux <= TAUX_MAX


def verifier_mois(mois):
    s3 = creer_client()
    propres = lire_parquet(s3, f"silver/yellow_{mois}.parquet")
    nb_rejets = lire_parquet(s3, f"quarantaine/yellow_{mois}.parquet").height

    if taux_anormal(propres.height, nb_rejets):
        taux = nb_rejets / (propres.height + nb_rejets)
        print(f"AVERTISSEMENT {mois} : taux de rejet {taux:.1%} hors bornes")

    resultat = controler(propres.to_pandas())
    echecs = []
    for r in resultat.results:
        if r.success:
            continue
        regle = r.expectation_config.type
        if regle in REGLES_AVERTISSEMENT:
            nb = r.result["unexpected_count"]
            print(f"AVERTISSEMENT {mois} : {nb} lignes en doublon")
        else:
            echecs.append(regle)

    if echecs:
        raise ValueError(f"Contrôle qualité en échec pour {mois} : {echecs}")
    print(mois, ": qualité OK")


if __name__ == "__main__":
    for mois in MOIS:
        verifier_mois(mois)