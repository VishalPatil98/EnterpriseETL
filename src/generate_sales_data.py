import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path

# Make generated data reproducible
random.seed(42)

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Output directory
OUTPUT_DIR = BASE_DIR / "Data" / "Incoming"

# Create output directory if it does not exist
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Branch master data
branches = [
    {"BranchID": f"BR{i:03}", "City": city}
    for i, city in enumerate([
        "Mumbai", "Pune", "Nashik", "Nagpur", "Thane",
        "Aurangabad", "Kolhapur", "Solapur", "Navi Mumbai",
        "Amravati", "Jalgaon", "Satara", "Sangli", "Latur",
        "Akola", "Ahmednagar", "Dhule", "Ratnagiri",
        "Wardha", "Chandrapur"
    ], start=1)
]

# Product master data
products = [
    {"ProductID": "P001", "ProductName": "Laptop", "Category": "Electronics", "UnitPrice": 55000},
    {"ProductID": "P002", "ProductName": "Mobile", "Category": "Electronics", "UnitPrice": 20000},
    {"ProductID": "P003", "ProductName": "Keyboard", "Category": "Accessories", "UnitPrice": 800},
    {"ProductID": "P004", "ProductName": "Mouse", "Category": "Accessories", "UnitPrice": 500},
    {"ProductID": "P005", "ProductName": "Monitor", "Category": "Electronics", "UnitPrice": 12000},
    {"ProductID": "P006", "ProductName": "Printer", "Category": "Electronics", "UnitPrice": 15000},
    {"ProductID": "P007", "ProductName": "Desk", "Category": "Furniture", "UnitPrice": 8000},
    {"ProductID": "P008", "ProductName": "Chair", "Category": "Furniture", "UnitPrice": 4000}
]

# Customer master data
customers = [
    {
        "CustomerID": f"C{i:04}",
        "CustomerName": f"Customer_{i:04}",
        "City": random.choice([b["City"] for b in branches])
    }
    for i in range(1, 1001)
]

def generate_transaction(branch, transaction_number):
    """Generate one sales transaction."""
    customer = random.choice(customers)
    product = random.choice(products)
    quantity = random.randint(1, 5)
    unit_price = product["UnitPrice"]
    sales_amount = quantity * unit_price
    transaction_date = datetime.now() - timedelta(days=random.randint(0, 90))

    return {
        "TransactionID": f"{branch['BranchID']}_T{transaction_number:06}",
        "TransactionLineID": 1,
        "TransactionDate": transaction_date.date(),
        "BranchID": branch["BranchID"],
        "CustomerID": customer["CustomerID"],
        "CustomerName": customer["CustomerName"],
        "City": customer["City"],
        "ProductID": product["ProductID"],
        "ProductName": product["ProductName"],
        "Category": product["Category"],
        "Quantity": quantity,
        "UnitPrice": unit_price,
        "SalesAmount": sales_amount,
        "SourceModifiedDate": datetime.now()
    }

# Generate Excel files for all branches
for branch in branches:
    records = []
    for transaction_number in range(1, 2501):
        record = generate_transaction(branch, transaction_number)
        records.append(record)
    df = pd.DataFrame(records)
    file_name = f"{branch['BranchID']}_Sales.xlsx"
    file_path = OUTPUT_DIR / file_name
    df.to_excel(file_path, index=False)
    print(f"Generated: {file_name} | Records: {len(df)}")

print("\nSales data generation completed!")

