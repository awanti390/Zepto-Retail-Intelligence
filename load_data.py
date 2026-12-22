import pandas as pd
from pathlib import Path
from database import engine

data_path = Path(__file__).resolve().parent / "data" / "cleaned"

tables = [
    "customers",
    "products",
    "stores",
    "promotions",
    "payments",
    "sales"
]

try:
    with engine.begin() as connection:

        for table in tables:

            df = pd.read_csv(data_path / f"{table}.csv")

            print(f"Loading {table}...")

            df.to_sql(
                name=table,
                con=connection,
                if_exists="append",
                index=False,
                chunksize=5000
            )

            print(f"{len(df)} records loaded into {table}")

    print("\nAll datasets loaded successfully!")

except Exception as e:
    print("Error loading data:", e)