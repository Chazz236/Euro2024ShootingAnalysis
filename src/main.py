from extract import extract_match_data
from transform import transform_match_data
from validate import validate_data


def run_pipeline():
    print("Extracting data...")
    raw_data = extract_match_data()
    print(f"Extracted {len(raw_data)} matches\n")

    print("Transforming data...")
    data = transform_match_data(raw_data)
    print("Transformation done\n")

    print("Validating data...")
    validate_data(data)
    print("All validation assertions passed")


if __name__ == "__main__":
    run_pipeline()