# EnterpriseETL – Enterprise Data Migration and ETL Automation Platform

## Project Overview

EnterpriseETL is a Microsoft SQL Server-focused data migration and ETL automation platform designed to process, validate, and transform Excel-based sales data received from multiple branches.

The platform uses Python for ETL orchestration and Excel file processing, while SQL Server and T-SQL handle data staging, data quality validation, record classification, and business reporting.

The solution loads raw records into SQL Server staging tables, applies business rules through stored procedures, and separates accepted and rejected records along with their respective rejection reasons.

It also includes file-level duplicate detection, ETL execution auditing, recovery handling, and automated generation of business reports in Excel.

The project demonstrates practical implementation of SQL Server development, T-SQL programming, ETL processes, data quality management, and Python-based automation.

## Project Structure

```text
EnterpriseETL/
│
├── .vscode/
│
├── Data/
│   ├── Incoming/
│   └── test_data/
│
├── Logs/
│   ├── Business Reports/
│   ├── ETL Execution Reports/
│   └── Validation Reports/
│       ├── Accepted Records/
│       └── Rejected Records/
│
├── SQL/
│   ├── Business Report/
│   │   ├── Branchwise Sales Summary.sql
│   │   ├── Branchwise Daily Sales Trend.sql
│   │   ├── Branchwise Monthly Sales Trend.sql
│   │   ├── Category wise sale.sql
│   │   ├── Top Performance Ranking.sql
│   │   └── Top10 Products By Revenue.sql
│   │
│   ├── Database Definition/
│   │   ├── Database Creation.sql
│   │   ├── Staging Tables.sql
│   │   ├── USP Validate Sales Data.sql
│   │   └── Create ETL Audit Table.sql
│   │
│   ├── ETL Execution/
│   │   └── ETL Execution Summary.sql
│   │
│   └── Validation Exports/
│       ├── Accepted Records.sql
│       └── Rejected Records.sql
│
├── src/
│   ├── database/
│   │   ├── audit.py
│   │   ├── bulk_insert.py
│   │   ├── connection.py
│   │   └── validation.py
│   │
│   ├── generate_sales_data.py
│   ├── introduce_data_errors.py
│   ├── main.py
│   ├── reporting.py
│   └── run_etl.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL orchestration and automation |
| Pandas | Excel file reading and data processing |
| PyODBC | Python-to-SQL Server connectivity |
| Microsoft SQL Server | Data storage, staging, and validation |
| T-SQL | Data quality checks, stored procedures, and reporting |
| Excel | Source data and generated business reports |
| Git | Source code version control |

## Key Features

### 1. Automated Data Extraction and Loading
- Reads sales data from multiple Excel source files.
- Processes files using Python and Pandas.
- Loads raw records into SQL Server staging tables using PyODBC.
- Uses bulk insertion for efficient data loading.

### 2. SHA-256 File-Level Duplicate Detection
- Calculates SHA-256 hashes for incoming Excel files.
- Identifies previously processed files using their file hashes.
- Skips files with matching content.
- Prevents duplicate file loading.

### 3. SQL-Based Data Validation
- Validates raw records using a SQL Server stored procedure.
- Identifies missing, invalid, and duplicate transaction records.
- Separates accepted and rejected records.
- Captures rejection reasons for data quality issues.

### 4. ETL Audit and Execution Tracking
- Generates a unique Run ID for each ETL execution.
- Tracks file and record loading statistics.
- Records accepted and rejected record counts.
- Supports recovery of existing running ETL executions.

### 5. Automated Business Reporting
- Generates business reports using SQL queries.
- Exports report results into Excel files.
- Organizes generated reports by report category and execution timestamp.

### 6. Error Handling and Transaction Management
- Implements Python exception handling.
- Uses SQL Server transactions for validation operations.
- Supports rollback when database operations fail.
- Tracks ETL execution failures through audit records.

## Business Reports

EnterpriseETL generates six business reports from validated sales records.

| No. | Report Name | Business Purpose |
|---|---|---|
| 1 | Branchwise Sales Summary | Analyzes sales performance across branches. |
| 2 | Branchwise Daily Sales Trend | Tracks daily sales revenue and compares it with the previous available sales date. |
| 3 | Branchwise Monthly Sales Trend | Analyzes monthly sales performance by branch. |
| 4 | Category-wise Sales | Provides sales performance across product categories. |
| 5 | Branch Performance Ranking | Ranks branches based on total sales revenue using DENSE_RANK(). |
| 6 | Top 10 Products by Revenue | Identifies the highest-revenue products. |

All business reports are generated using SQL queries and exported to Excel.

## Data Validation Rules

The SQL Server validation procedure applies the following data quality checks:

| Field | Validation Rule |
|---|---|
| TransactionID | Must not be NULL or blank. |
| TransactionLineID | Must not be NULL. |
| TransactionDate | Must contain a valid date. |
| BranchID | Must not be NULL or blank. |
| CustomerID | Must not be NULL or blank. |
| CustomerName | Must not be NULL or blank. |
| ProductID | Must not be NULL or blank. |
| ProductName | Must not be NULL or blank. |
| Category | Must not be NULL or blank. |
| Quantity | Must be greater than zero. |
| UnitPrice | Must not be NULL or negative. |
| SalesAmount | Must match Quantity × UnitPrice within a tolerance of 0.01. |
| Duplicate Transactions | Duplicate BranchID, TransactionID, and TransactionLineID combinations are rejected. |

Records passing all validation rules are inserted into the accepted records table. Records failing one or more checks are inserted into the rejected records table with their rejection reasons.

SourceModifiedDate is optional and is not used as a mandatory validation field.

## ETL Architecture and Workflow

EnterpriseETL follows a structured Extract, Transform, and Load workflow.

### ETL Execution Flow

1. **Source File Detection**
   - Identifies Excel files available in the source directory.

2. **File-Level Duplicate Detection**
   - Calculates SHA-256 hash values.
   - Checks whether file contents have already been loaded.
   - Skips previously processed files.

3. **Raw Data Loading**
   - Reads Excel data using Pandas.
   - Loads records into the SQL Server staging table.
   - Assigns Run ID, Batch ID, source filename, source row number, and file hash.

4. **Data Validation**
   - Executes the SQL Server stored procedure `stg.usp_ValidateSalesData`.
   - Applies data quality and duplicate transaction checks.

5. **Data Classification**
   - Stores valid records in `stg.SalesValidated`.
   - Stores invalid records in `stg.SalesRejected`, along with rejection reasons.

6. **Validation Report Generation**
   - Exports accepted and rejected records into Excel reports.

7. **Business Report Generation**
   - Executes six SQL business report queries.
   - Exports the results into Excel files.

8. **ETL Execution Reporting**
   - Generates the ETL execution summary.
   - Records execution statistics and status.

9. **Audit Completion**
   - Marks the ETL run as completed after all mandatory reporting stages succeed.
   - Records failure status when the core process or mandatory reporting fails.

## Database Design

The project uses SQL Server staging tables to manage raw, validated, and rejected sales records.

| Table | Purpose |
|---|---|
| stg.SalesRaw | Stores raw records extracted from Excel files. |
| stg.SalesValidated | Stores records that pass validation. |
| stg.SalesRejected | Stores rejected records and their rejection reasons. |

The project also uses ETL audit tables to track execution details, loading statistics, and processing status.

### Data Integrity

- Uses RawID to associate raw records with their validation results.
- Uses unique indexes on RawID in the validated and rejected tables.
- Uses SHA-256 file hashes for file-level duplicate detection.
- Uses SQL Server transactions to maintain validation consistency.

## Installation and Configuration

### Prerequisites

Ensure the following software is installed:

- Python 3.x
- Microsoft SQL Server
- SQL Server Management Studio (SSMS)
- Microsoft ODBC Driver for SQL Server
- Visual Studio Code (recommended)

### 1. Clone or Download the Project

Place the EnterpriseETL project folder on your local machine.

### 2. Create a Virtual Environment

Open the project directory in the terminal:

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Database Connectivity

Update the SQL Server connection settings in:

```text
src/database/connection.py
```

Configure the appropriate SQL Server instance, database, ODBC driver, and authentication details.

Ensure the required database and staging objects are created using the SQL scripts available in the `SQL` directory.

## Running the ETL Process

Once the database connection and source data are configured, execute:

```bash
python -m src.run_etl
```

The application performs the complete ETL workflow:

- Detects and processes new Excel files.
- Loads raw records into SQL Server.
- Validates records using the SQL stored procedure.
- Generates accepted and rejected record reports.
- Generates six business reports.
- Generates the ETL execution report.
- Updates the ETL audit status.

## Generated Outputs

The generated reports are organized under the `Logs` directory:

| Directory | Output |
|---|---|
| Business Reports | Six automated business reports |
| Validation Reports | Accepted and rejected record reports |
| ETL Execution Reports | ETL execution summary |

Generated report files include execution timestamps to help organize outputs from different runs.

## Project Limitations

- Duplicate detection is based on the binary content of source files, not logical Excel row contents.
- A re-saved Excel workbook may be processed again if its SHA-256 hash changes.
- The project currently processes Excel (`.xlsx`) source files.
- Database connectivity requires a correctly configured SQL Server environment.

## Sample Execution Results

The following results are from a successful end-to-end ETL execution.

### ETL Execution Summary

| Metric | Result |
|---|---:|
| Files Loaded | 19 |
| Total Raw Records | 47,690 |
| Accepted Records | 46,743 |
| Rejected Records | 947 |
| Acceptance Rate | 98.02% |
| Rejection Rate | 1.98% |
| Execution Status | SUCCESS |

### Business Report Generation

| Business Report | Records Generated |
|---|---:|
| Branchwise Sales Summary | 19 |
| Branchwise Daily Sales Trend | 1,729 |
| Branchwise Monthly Sales Trend | 76 |
| Category-wise Sales | 3 |
| Branch Performance Ranking | 19 |
| Top 10 Products by Revenue | 8 |

### Key Project Highlights

- Automated Excel-to-SQL Server data migration.
- SHA-256-based source file duplicate detection.
- SQL Server stored procedure for data validation.
- Accepted and rejected record classification with validation reasons.
- ETL execution auditing and failure handling.
- Automated business report generation and Excel exports.
- SQL query development using joins, aggregations, CTEs, and window functions.
