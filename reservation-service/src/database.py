import os
import mysql.connector
from mysql.connector import Error


def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("RESERVATION_DB_HOST", "reservation-db"),
            port=int(os.getenv("RESERVATION_DB_PORT", "3306")),
            database=os.getenv("RESERVATION_DB_NAME"),
            user=os.getenv("RESERVATION_DB_USER"),
            password=os.getenv("RESERVATION_DB_PASSWORD"),
            connection_timeout=5
        )
        return connection

    except Error as error:
        print("Erreur de connexion à MySQL :", error)
        return None