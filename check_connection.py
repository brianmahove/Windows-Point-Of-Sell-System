import mysql.connector

# --- REPLACE THESE VALUES WITH YOUR CREDENTIALS ---
MYSQL_USER = "root"
MYSQL_PASSWORD = "123456"
MYSQL_DATABASE = "pos_db"

def check_db_connection():
    """
    Attempts to connect to the MySQL database and prints the result.
    """
    connection = None
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        if connection.is_connected():
            print("SUCCESS: The application is successfully connecting to MySQL.")
            print(f"Connected to database: {MYSQL_DATABASE}")
            return True
        else:
            print("FAILURE: Connection to MySQL database failed.")
            return False

    except mysql.connector.Error as err:
        print("FAILURE: An error occurred while trying to connect to MySQL.")
        print(f"Error: {err}")
        return False

    finally:
        if connection and connection.is_connected():
            connection.close()
            print("Connection closed.")

if __name__ == "__main__":
    check_db_connection()