import os

import boto3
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
