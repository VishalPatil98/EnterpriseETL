from src.database.connection import get_connection
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
try:
    conn= get_connection()
    print('Database Connection Successfully Opened')
    cursor = conn.cursor()
    cursor.execute("select name from sys.schemas where name in ('etl','stg','dw','rpt')")
    for row in cursor.fetchall():
        print(row[0])

except Exception as e:
    print('Error Occured',e)

finally:
    if cursor:
        cursor.close()
    if conn:
        conn.close()
        print("Database connection successfully closed.")
