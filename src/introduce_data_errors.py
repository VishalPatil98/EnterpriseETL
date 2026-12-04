import pandas as pd
import random
from pathlib import Path
random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_DIR = BASE_DIR / "Data" / "Incoming"
OUTPUT_DIR = BASE_DIR / "Data" / "test_data"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

for file_path in SOURCE_DIR.glob("*.xlsx"):
    df = pd.read_excel(file_path)

    # 1. Introduce NULL CustomerID
    null_indexes = random.sample(list(df.index), 10)
    df.loc[null_indexes, "CustomerID"] = None

    # 2. Introduce negative quantities
    negative_indexes = random.sample(list(df.index), 10)
    df.loc[negative_indexes, "Quantity"] = -5

    # 3. Introduce incorrect sales amounts
    amount_indexes = random.sample(list(df.index), 10)
    df.loc[amount_indexes, "SalesAmount"] = 999999

    # 4. Introduce invalid dates
    date_indexes = random.sample(list(df.index), 10)
    df["TransactionDate"] = df["TransactionDate"].astype(object)
    df.loc[date_indexes, "TransactionDate"] = "INVALID_DATE"

    # 5. Introduce duplicate records
    duplicate_records = df.sample(10, random_state=42)
    df = pd.concat([df, duplicate_records], ignore_index=True)
    output_file = OUTPUT_DIR / file_path.name

    df.to_excel(output_file, index=False)
    print(f"Corrupted file created: {file_path.name}")
print("\nData-quality issues introduced successfully!")
