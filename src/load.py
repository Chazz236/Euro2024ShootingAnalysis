import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from extract import extract_match_data
from transform import transform_match_data
from validate import validate_match_data

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

DB_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

def create_tables():
    engine = create_engine(DB_URL)

    with engine.begin() as connection:
        with open("sql/schema.sql", "r", encoding="utf-8") as file:
            schema = file.read()

        connection.exec_driver_sql(schema)
    
    print("Database schema created")

def load_match_data(data):
    engine = create_engine(DB_URL)
    load_order = ["teams", "matches", "players", "events", "shots"]

    with engine.begin() as connection:
        for table in load_order:
            df = data[table]
            df.to_sql(
                name=table,
                con=connection,
                if_exists="append",
                index=False
            )

if __name__ == "__main__":
    raw_data = extract_match_data()
    data = transform_match_data(raw_data)
    validate_match_data(data)
    print("All validation assertions passed")
    create_tables()
    load_match_data(data)
    print("Loaded data")