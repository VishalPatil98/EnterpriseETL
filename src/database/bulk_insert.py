import pandas as pd
from decimal import Decimal
from pathlib import Path
import hashlib
from src.database.connection import get_connection
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
# Folder setup
BASE_DIR = Path(__file__).resolve().parents[2]
SOURCE_DIR = BASE_DIR / "Data" / "test_data"

# Handle null values and dates
def clean_value(value):
    if pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()
    return value
#File hasihing
def calculate_file_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()

# Load raw data into SQL Server
def load_raw_data(run_id):

    conn = get_connection()
    cursor = conn.cursor()
    cursor.fast_executemany = True
    total_loaded = 0

    insert_query = """
        INSERT INTO stg.SalesRaw
        (
            RunID,
            BatchID,
            TransactionID,
            TransactionLineID,
            TransactionDate,
            BranchID,
            CustomerID,
            CustomerName,
            City,
            ProductID,
            ProductName,
            Category,
            Quantity,
            UnitPrice,
            SalesAmount,
            SourceModifiedDate,
            SourceFileName,
            SourceRowNumber,
            FileHash
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    try:
        # Step 1: Read source files
        files = sorted(SOURCE_DIR.glob("*.xlsx"))
        if not files:
            raise FileNotFoundError(f"No Excel files found in {SOURCE_DIR}")

        ## Step 2: Identify files already loaded using SHA-256
        files_to_load = []
        processed_hashes = set()
        for file_path in files:        
            file_hash = calculate_file_hash(file_path)
            # Avoid duplicate files within the current input folder
            if file_hash in processed_hashes:
                print(f"Skipping duplicate content: {file_path.name}")
                continue
            processed_hashes.add(file_hash)
            cursor.execute("""SELECT TOP 1 1 FROM stg.SalesRaw WHERE FileHash = ? """, (file_hash,) )
            if cursor.fetchone():
                print(f"Skipping previously loaded file: {file_path.name}")
            else:
                files_to_load.append((file_path, file_hash))

        # Step 3: Get next BatchID for this RunID
        cursor.execute(
            """
            SELECT ISNULL(MAX(BatchID), 0) + 1
            FROM stg.SalesRaw
            WHERE RunID = ?
            """,
            (run_id,)
        )
        batch_id = cursor.fetchone()[0]

        # Step 4: Load only new files
        for file_path, file_hash in files_to_load:
            df = pd.read_excel(file_path)
            records = []

            for row_number, row in enumerate(df.to_dict("records"), start=2):
                transaction_date = clean_value(row["TransactionDate"])
                if isinstance(transaction_date, pd.Timestamp):
                    transaction_date = transaction_date.strftime("%Y-%m-%d")

                elif transaction_date is not None:
                    transaction_date = str(transaction_date)

                record = (
                    run_id,
                    batch_id,
                    clean_value(row["TransactionID"]),
                    clean_value(row["TransactionLineID"]),
                    transaction_date,
                    clean_value(row["BranchID"]),
                    clean_value(row["CustomerID"]),
                    clean_value(row["CustomerName"]),
                    clean_value(row["City"]),
                    clean_value(row["ProductID"]),
                    clean_value(row["ProductName"]),
                    clean_value(row["Category"]),
                    clean_value(row["Quantity"]),
                    Decimal(str(row["UnitPrice"]))
                    if pd.notna(row["UnitPrice"]) else None,
                    Decimal(str(row["SalesAmount"]))
                    if pd.notna(row["SalesAmount"]) else None,
                    clean_value(row["SourceModifiedDate"]),
                    file_path.name,
                    row_number,
                    file_hash
                )
                records.append(record)
            cursor.executemany(insert_query, records)
            total_loaded += len(records)
            print(f"Loaded {file_path.name}: {len(records)} records")
            batch_id += 1

        # Step 5: Commit loading transaction
        conn.commit()

        # Step 6: Get total statistics for this RunID
        cursor.execute(
            """
            SELECT
                COUNT(DISTINCT SourceFileName),
                COUNT(*)
            FROM stg.SalesRaw
            WHERE RunID = ?
            """,
            (run_id,)
        )
        total_files, total_records = cursor.fetchone()
        print("\nTotal files for this RunID:", total_files)
        print("Total raw records for this RunID:", total_records)
        return { "total_files": total_files,"total_records": total_records}

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()