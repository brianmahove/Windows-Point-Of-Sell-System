import mysql.connector
from mysql.connector import Error

def test_mysql_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",        # your MySQL username
            password="123456",  # your MySQL password
            database="pos_db"   # your database name
        )

        if connection.is_connected():
            print("✅ Successfully connected to MySQL database!")
            # Optional: print server info
            db_info = connection.get_server_info()
            print(f"MySQL Server version: {db_info}")
        else:
            print("❌ Connection failed.")

    except Error as e:
        print(f"❌ Error connecting to MySQL: {e}")

    finally:
        if 'connection' in locals() and connection.is_connected():
            connection.close()
            print("Connection closed.")

if __name__ == "__main__":
    test_mysql_connection()
