import os

from dotenv import load_dotenv
from sqlalchemy import create_engine


def creer_moteur():
    load_dotenv()
    return create_engine(os.environ["PG_URL"])