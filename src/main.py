from extract import extract_match_data
from transform import transform_match_data
from validate import validate_match_data
from load import load_match_data, create_tables

def run_pipeline():
    print("Creating database tables...")
    create_tables()
    
    print("Extracting data...")
    raw_data = extract_match_data()
    print(f"Extracted {len(raw_data)} matches\n")

    print("Transforming data...")
    data = transform_match_data(raw_data)
    print("Transformation done\n")

    print("Validating data...")
    validate_match_data(data)
    print("All validation assertions passed\n")

    print("Loading data...")
    load_match_data(data)
    print("Loaded data into PostgreSQL")


if __name__ == "__main__":
    run_pipeline()