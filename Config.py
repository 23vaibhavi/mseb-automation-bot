import pyodbc
# config.py
LOGIN_URL_HT = "https://wss.mahadiscom.in/wss/wss?uiActionName=getCustAccountLogin"
LOGIN_URL_LT = "https://wss.mahadiscom.in/wss/wss?uiActionName=getViewPayBill"
PDF_URL = "https://wss.mahadiscom.in/wss/HTBillPDF/645_490019042060_202502.PDF"
OCR_API_KEY ="K81781469488957"

DB_CONFIG = {
    "server": "localhost",
    "database": "DButilities",
    "username": "sa",
    "password": "sa@123",
    "port": 1433
}

# Function to establish a database connection
def get_db_connection():
    try:
        connection = pyodbc.connect(
            f"DRIVER={{SQL Server}};"
            f"SERVER={DB_SERVER};"
            f"DATABASE={DB_DATABASE};"
            f"UID={DB_USERNAME};"
            f"PWD={DB_PASSWORD};"
        )
        print("Database connection successful!")
        return connection
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return None

# ✅ Define the missing function
def get_pdf_url():
    return PDF_URL