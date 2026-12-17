import io
import os

import boto3
import polars as pl
from botocore.exceptions import ClientError
from dotenv import load_dotenv


def creer_client():
    load_dotenv()
    return boto3.client(
        "s3",
        endpoint_url=os.environ["S3_ENDPOINT"],
        aws_access_key_id=os.environ["S3_ACCESS_KEY"],
        aws_secret_access_key=os.environ["S3_SECRET_KEY"],
        region_name="us-east-1",
    )


def nom_bucket():
    load_dotenv()
    return os.environ["S3_BUCKET"]


def existe(s3, cle):
    try:
        s3.head_object(Bucket=nom_bucket(), Key=cle)
        return True
    except ClientError as erreur:
        if erreur.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            return False
        raise


def lire_parquet(s3, cle):
    objet = s3.get_object(Bucket=nom_bucket(), Key=cle)
    contenu = objet["Body"].read()
    return pl.read_parquet(io.BytesIO(contenu))


def ecrire_parquet(s3, df, cle):
    tampon = io.BytesIO()
    df.write_parquet(tampon)
    s3.put_object(Bucket=nom_bucket(), Key=cle, Body=tampon.getvalue())