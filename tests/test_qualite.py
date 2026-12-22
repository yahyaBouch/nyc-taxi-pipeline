from datetime import datetime

import pandas as pd

from qualite import controler, taux_anormal


def test_taux_anormal():
    assert not taux_anormal(95, 5)
    assert taux_anormal(99, 1)
    assert taux_anormal(80, 20)


def test_controler_detecte_un_montant_negatif():
    df = pd.DataFrame(
        {
            "VendorID": [1],
            "tpep_pickup_datetime": [datetime(2025, 1, 1, 10, 0)],
            "tpep_dropoff_datetime": [datetime(2025, 1, 1, 10, 20)],
            "PULocationID": [1],
            "DOLocationID": [2],
            "trip_distance": [3.0],
            "total_amount": [-4.0],
            "fare_amount": [-4.0],
        }
    )
    assert not controler(df).success