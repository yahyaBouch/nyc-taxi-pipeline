import great_expectations as gx

from s3_client import creer_client, lire_parquet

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


if __name__ == "__main__":
    s3 = creer_client()
    df = lire_parquet(s3, "silver/yellow_2025-01.parquet").to_pandas()
    resultat = controler(df)
    for r in resultat.results:
        statut = "OK" if r.success else "ECHEC"
        colonne = r.expectation_config.kwargs.get("column", "doublons")
        fautives = r.result.get("unexpected_count")
        print(statut, r.expectation_config.type, colonne, "| fautives :", fautives)
    print("Lignes :", len(df), "| Succès global :", resultat.success)