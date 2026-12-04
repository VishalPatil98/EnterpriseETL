import uuid
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
from src.database.bulk_insert import load_raw_data
from src.database.audit import (
    get_running_etl_run,
    start_etl_run,
    update_load_stats,
    complete_etl_run,
    fail_etl_run
)
from src.database.validation import validate_sales_data
from src.reporting import (generate_business_reports,generate_etl_execution_report,generate_accepted_record_report,generate_rejected_record_report)

def generate_run_id():
    run_id = uuid.uuid4().int & 9223372036854775807
    return run_id if run_id > 0 else 1

def run_etl():
    process_name = "EnterpriseETL"
    audit_started = False
    print("=" * 50)
    print("ENTERPRISE ETL PROCESS STARTED")
    print("=" * 50)
    try:
        # Step 1: Check for an existing running ETL process
        run_id = get_running_etl_run(process_name)
        if run_id is not None:
            print("Recovery Mode: Resuming existing ETL run")
            print("Run ID:", run_id)
        else:
            # Step 2: Create a new ETL run
            run_id = generate_run_id()
            start_etl_run(run_id, process_name)
            print("New ETL Run Created")
        audit_started = True
        print("Run ID:", run_id)

        # Step 3: Load raw data
        load_stats = load_raw_data(run_id)
        update_load_stats(run_id,load_stats["total_files"],load_stats["total_records"])
        print("Raw Data Loaded Successfully")

        # Step 4: Validate data using SQL Server
        if load_stats["total_records"] > 0:
            validation_stats = validate_sales_data(run_id)
            print("SQL Validation Completed Successfully")
        else:
            print("No new records found. Skipping SQL validation.")      
            validation_stats = {"total_records": 0,"accepted_records": 0,"rejected_records": 0 }

        # Step 5: Complete audit record
        complete_etl_run(
            run_id,
            load_stats["total_files"],
            validation_stats["total_records"],
            validation_stats["accepted_records"],
            validation_stats["rejected_records"]
        )
        
    except Exception as e:

        print("\nETL PROCESS FAILED!")
        print("Error:", str(e))

        if audit_started:
            try:
                fail_etl_run(run_id, str(e))
            except Exception as audit_error:
                print("Audit update also failed:", str(audit_error))
        raise
    # Step 6: Generate Accepted and Rejected Excel Reports
    try:
        print("\n========== Validation Report Generation ==========")

        generate_accepted_record_report(run_id)
        generate_rejected_record_report(run_id)

        print("=================================")

    except Exception as e:
        print("Validation Report Generation Failed:", str(e))


     #Step 7: Generate Business Reports
    try:
        print("\n========== Business Report Generation ==========")
        generate_business_reports(run_id)
        print("=================================")
    except Exception as e:
        print("Business Report Generation Failed:", str(e))

    #Step 8: Generate ETL Execution Log
    try:
        print("\n========== ETL Execution Report Generation ==========")
        generate_etl_execution_report(run_id)
        print("=================================")
    except Exception as e:
        print("ETL Execution Report Generation Failed:", str(e))
    
    # Step 9: ETL Summary
    print("\n========== ETL SUMMARY ==========")
    print("Run ID:", run_id)
    print("Total Files:", load_stats["total_files"])
    print("Total Records:", validation_stats["total_records"])
    print("Accepted Records:", validation_stats["accepted_records"])
    print("Rejected Records:", validation_stats["rejected_records"])
    print("Status: SUCCESS")
    print("=================================")

if __name__ == "__main__":
    run_etl()
