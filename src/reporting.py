import pandas as pd 
from pathlib import Path
from src.database.connection import get_connection
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
def generate_business_reports(run_id):

    BASE_DIR = Path(__file__).resolve().parents[1]

    sql_folder = BASE_DIR / "SQL" / "Business Reports"
    log_folder = BASE_DIR / "Logs" / "Business Reports"

    output_file = log_folder / f"Business Report_{pd.Timestamp.today().strftime('%Y%m%d_%H%M%S')}.xlsx"

    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Step 1: Create output folder if it does not exist
        log_folder.mkdir(parents=True, exist_ok=True)

        # Step 2: Get all SQL report scripts
        sql_scripts = sorted(sql_folder.glob("*.sql"))
        if not sql_scripts:
            raise FileNotFoundError(f"No SQL report scripts found in: {sql_folder}")
        
        # Step 3: Read, Execute & Genearte Report
        with pd.ExcelWriter(output_file,engine="openpyxl",mode="w") as writer:
            for sql_script in sql_scripts:
                print("Running Script:", sql_script.name)
                # Read SQL query
                query = sql_script.read_text(encoding="utf-8")
                # Replace RunID
                query = query.replace("{RUN_ID}", str(run_id))
                # Execute SQL query
                df = pd.read_sql_query(query, conn)
                # Generate worksheet
                sheet_name = sql_script.stem[:31]
                df.to_excel(writer,sheet_name=sheet_name,index=False )
                print(f"Report Generated: {sheet_name}")
                print(f"Total Records: {len(df)}")
        print("\nBusiness Reports Generated Successfully")

    except Exception:
        raise
    finally:
        cursor.close()
        conn.close()

def generate_etl_execution_report(run_id):

    BASE_DIR = Path(__file__).resolve().parents[1]

    sql_folder = BASE_DIR / "SQL" / "ETL Execution"
    log_folder = BASE_DIR / "Logs" / "ETL Execution Reports"

    output_file = log_folder / "ETL_Execution Report.xlsx"
    sql_script = sql_folder / "ETL Execution Summary.sql"
   
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Step 1: Create log folder if it does not exist
        log_folder.mkdir(parents=True, exist_ok=True)

        # Step 2: Read SQL query
        print("Running Script : ",sql_script )
        with open(sql_script, "r", encoding="utf-8") as f:
            query = f.read()
        query = query.replace("{RUN_ID}", str(run_id))

        # Step 3: Execute SQL query
        df = pd.read_sql(query, conn)
        if df.empty:
            raise ValueError(f"No execution record found for RunID: {run_id}")

        # Step 4: Check whether workbook already exists
        if output_file.exists():
            existing_df = pd.read_excel(output_file,sheet_name="ETL_Execution_Log")
        
            # Step 5: Prevent duplicate RunID
            if existing_df["RunID"].astype(str).eq(str(run_id)).any():
                print("RunID already exists in execution log:", run_id)
                return

            # Step 6: Append new record
            with pd.ExcelWriter(output_file, mode="a" ,engine="openpyxl", if_sheet_exists="overlay") as writer:
                df.to_excel(writer,sheet_name="ETL_Execution_Log", index=False, header=False, startrow=len(existing_df) + 1)
        else:
            # Step 7: Create new workbook
            with pd.ExcelWriter(output_file, mode="w" ,engine="openpyxl",) as writer:
                df.to_excel(writer,sheet_name="ETL_Execution_Log", index=False)
        print("ETL Execution Report Updated Successfully")
               
    except Exception:
        raise
    finally:
        cursor.close()
        conn.close()

def generate_accepted_record_report(run_id):

    BASE_DIR = Path(__file__).resolve().parents[1]
    sql_folder = BASE_DIR / "SQL" / "Validation Exports"
    log_folder = BASE_DIR / "Logs" / "Validation Exports" /  "Accepted Records"
    sql_script = sql_folder / "Accepted Records.sql"
    output_file = log_folder / f"Accepted Records_{pd.Timestamp.today().strftime('%Y%m%d_%H%M%S')}.xlsx"

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Step 1: Create output folder if it does not exist
        log_folder.mkdir(parents=True, exist_ok=True)

        # Step 2: Read SQL query
        print("Running Script : ",sql_script )
        with open(sql_script, "r", encoding="utf-8") as f:
            query = f.read()
        query = query.replace("{RUN_ID}", str(run_id))

        # Step 3: Execute SQL query
        df = pd.read_sql(query, conn)
        if df.empty:
            raise ValueError(f"No execution record found for RunID: {run_id}")
        
        # Step 4: Generate Accepted Records Report
        with pd.ExcelWriter(output_file, engine="openpyxl", mode="w") as writer:
            df.to_excel(writer,sheet_name="Accepted Records", index=False)
        print("\n Report Generated Successfully")

    except Exception:
        raise

    finally:
        cursor.close()
        conn.close()

def generate_rejected_record_report(run_id):

    BASE_DIR = Path(__file__).resolve().parents[1]
    sql_folder = BASE_DIR / "SQL" / "Validation Exports"
    log_folder = BASE_DIR / "Logs" / "Validation Exports" /  "Rejected Records"
    sql_script = sql_folder / "Rejected Records.sql"
    output_file = log_folder / f"Rejected Records_{pd.Timestamp.today().strftime('%Y%m%d_%H%M%S')}.xlsx"

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Step 1: Create output folder if it does not exist
        log_folder.mkdir(parents=True, exist_ok=True)

        # Step 2: Read SQL query
        print("Running Script : ",sql_script )
        with open(sql_script, "r", encoding="utf-8") as f:
            query = f.read()
        query = query.replace("{RUN_ID}", str(run_id))

        # Step 3: Execute SQL query
        df = pd.read_sql(query, conn)
        if df.empty:
            raise ValueError(f"No execution record found for RunID: {run_id}")
        
        # Step 4: Generate Accepted Records Report
        with pd.ExcelWriter(output_file, engine="openpyxl", mode="w") as writer:
            df.to_excel(writer,sheet_name="Rejected Records", index=False)
        print("\n Report Generated Successfully")

    except Exception:
        raise

    finally:
        cursor.close()
        conn.close()