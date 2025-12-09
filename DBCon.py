import pyodbc
from Config import DB_CONFIG
# ✅ Function to establish a database connection
def connect_to_db():
    """Establish connection to SQL Server database."""
    try:
        conn = pyodbc.connect(
            f"DRIVER={{SQL Server}};"
            f"SERVER={DB_CONFIG['server']};"
            f"DATABASE={DB_CONFIG['database']};"
            f"UID={DB_CONFIG['username']};"
            f"PWD={DB_CONFIG['password']};"
        )
        return conn
    except Exception as e:
        print(f"❌ Database Connection Error: {str(e)}")
        return None
# ✅ Function to fetch HT consumers
def get_consumer_data():
    """Fetch only HT consumer details from the database."""
    conn = connect_to_db()
    if not conn:
        return []

    cursor = conn.cursor()
    # query = "SELECT consumer_number, username, password, connection_type FROM Mseb_Credentials WHERE connection_type='HT'"
    # query = "SELECT consumer_number, username, password, connection_type FROM Mseb_Credentials WHERE consumer_number=186840537907"
    query = "SELECT consumer_number, username, password, connection_type FROM Mseb_Credentials"
    cursor.execute(query)

    consumers = [
        {"consumer_no": row[0], "username": row[1], "password": row[2], "type": row[3]}
        for row in cursor.fetchall()
    ]

    cursor.close()
    conn.close()
    return consumers

# ✅ Function to fetch consumers not yet processed today (using stored procedure)
def get_unprocessed_consumers():
    """Fetch consumers whose bills have not been recorded today."""
    conn = connect_to_db()
    if not conn:
        return []

    cursor = conn.cursor()

    try:
        cursor.execute("EXEC DButilities..GetConsumersToProcess")

        consumers = [
            {
               "consumer_no": row[0],
               "username": row[1],
               "password": row[2],
               "type": row[3]
            }
            for row in cursor.fetchall()
        ]

    except Exception as e:
        print(f"❌ Error executing stored procedure: {str(e)}")
        consumers = []

    cursor.close()
    conn.close()
    return consumers

