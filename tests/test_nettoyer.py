from datetime import datetime

import polars as pl

from nettoyer import nettoyer


def test_nettoyer_trie_les_sept_cas():
    df = pl.DataFrame({
        "tpep_pickup_datetime": [
            datetime(2025, 1, 10, 8, 0), datetime(2025, 1, 10, 8, 0),
            datetime(2025, 2, 5, 8, 0), datetime(2025, 1, 10, 8, 0),
            datetime(2025, 1, 10, 8, 0), datetime(2025, 1, 10, 8, 0),
            datetime(2025, 1, 10, 8, 0),
        ],
        "tpep_dropoff_datetime": [
            datetime(2025, 1, 10, 8, 20), datetime(2025, 1, 10, 7, 0),
            datetime(2025, 2, 5, 8, 20), datetime(2025, 1, 10, 8, 20),
            datetime(2025, 1, 10, 8, 20), datetime(2025, 1, 10, 8, 20),
            datetime(2025, 1, 10, 8, 20),
        ],
        "fare_amount": [10.0, 10.0, 10.0, -5.0, 0.0, 8.0, 10.0],
        "trip_distance": [2.0, 2.0, 2.0, 1.0, 0.0, 0.0, 500.0],
    })

    propres, rejets = nettoyer(df, datetime(2025, 1, 1), datetime(2025, 2, 1))

    assert propres.height == 2
    assert rejets.height == 5
    assert sorted(rejets["raison_rejet"].to_list()) == [
        "arrivee_avant_depart",
        "distance_aberrante",
        "distance_et_prix_nuls",
        "hors_periode",
        "montant_negatif",
    ]
    assert propres["distance_nulle"].to_list() == [False, True]