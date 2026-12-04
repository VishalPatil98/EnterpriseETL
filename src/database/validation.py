from src.database.connection import get_connection
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
def validate_sales_data(run_id):
    conn= get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("EXEC stg.usp_ValidateSalesData @RunID = ?", (run_id,))
        result = cursor.fetchone()
        if result is None:
            raise ValueError(f"Validation procedure did not return a result.")
        conn.commit()
        return {"run_id" : result[0], "total_records": result[1], "accepted_records":result[2], "rejected_records":result[3]}

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()