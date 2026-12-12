
import os
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

load_dotenv()


def get_engine():

    user = os.getenv("DB_USER")
    password = quote_plus(os.getenv("DB_PASSWORD", ""))
    host = os.getenv("DB_HOST")
    database = os.getenv("DB_NAME")

    connection_string = (
        f"mysql+pymysql://{user}:{password}@{host}/{database}"
    )

    engine = create_engine(
        connection_string,
        pool_pre_ping=True
    )

    return engine


def fetch_data(query, params=None):

    engine = get_engine()

    try:
        with engine.connect() as connection:

            df = pd.read_sql(
                text(query),
                connection,
                params=params
            )

        return df

    finally:
        engine.dispose()


if __name__ == "__main__":

    query = "SELECT * FROM customers LIMIT 10"

    df = fetch_data(query)

    print(df.head())
    print("\nShape:", df.shape)
