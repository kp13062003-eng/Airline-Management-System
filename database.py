import mysql.connector
import os
from dotenv import load_dotenv
load_dotenv()

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ.get("MYSQL_PASSWORD"),
        database="airline_db"
    )
    return connection

if __name__ == "__main__":

    connection = get_db_connection()

    print("Database Connected Successfully")

    connection.close()