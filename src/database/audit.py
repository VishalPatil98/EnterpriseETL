from src.database.connection import get_connection
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
def get_running_etl_run(process_name):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            SELECT TOP 2 RunID
            FROM dbo.ETLRunAudit
            WHERE ProcessName = ?
              AND RunStatus = ?
            ORDER BY StartTime DESC
        """
        cursor.execute(query, (process_name, "Running"))
        running_runs = cursor.fetchall()

        if len(running_runs) > 1:
            raise ValueError(
                "Multiple running ETL records found. "
                "Please investigate before resuming."
            )

        if len(running_runs) == 1:
            run_id = running_runs[0][0]
            print(f"Existing ETL Run Found: {run_id}")
            return run_id
        return None

    finally:
        cursor.close()
        conn.close()

def start_etl_run(run_id, process_name):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            INSERT INTO dbo.ETLRunAudit
            (
                RunID,
                ProcessName,
                StartTime,
                RunStatus
            )
            VALUES (?, ?, SYSDATETIME(), ?)
        """
        cursor.execute(query, (run_id, process_name, "Running"))
        conn.commit()
        print(f"ETL Run Started: {run_id}")

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

def update_load_stats(run_id, total_files, total_records):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            UPDATE dbo.ETLRunAudit
            SET TotalFiles = ?, TotalRecords = ?
            WHERE RunID = ?
              AND RunStatus = ?
        """
        cursor.execute(query,(total_files, total_records, run_id, "Running"))
        if cursor.rowcount != 1:
            raise ValueError(f"No active audit record found for RunID: {run_id}")
        conn.commit()
        print(f"Raw load statistics recorded: {run_id}")

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

def complete_etl_run(run_id,total_files,total_records,accepted_records,rejected_records):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            UPDATE dbo.ETLRunAudit
            SET
                EndTime = SYSDATETIME(),
                TotalFiles = ?,
                TotalRecords = ?,
                AcceptedRecords = ?,
                RejectedRecords = ?,
                RunStatus = ?
            WHERE RunID = ?
              AND RunStatus = ?
        """
        cursor.execute(query,(total_files,total_records,accepted_records,rejected_records,"Success",run_id,"Running"))

        if cursor.rowcount != 1:
            raise ValueError(f"No active audit record found for RunID: {run_id}" )
        conn.commit()
        print(f"ETL Run completed successfully: {run_id}")

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def fail_etl_run(run_id, error_message):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            UPDATE dbo.ETLRunAudit
            SET
                EndTime = SYSDATETIME(),
                RunStatus = ?,
                ErrorMessage = ?
            WHERE RunID = ?
              AND RunStatus = ?
        """
        cursor.execute(query,("Failed",str(error_message)[:8000],run_id,"Running"))

        if cursor.rowcount != 1:
            raise ValueError(f"No active audit record found for RunID: {run_id}")
        conn.commit()
        print(f"ETL Run Failed: {run_id}")

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()
