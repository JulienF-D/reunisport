
import os
import mysql.connector
from mysql.connector import Error


def get_db_connection():
    """
    Ouvre une connexion à la base de données MySQL
    du microservice d'authentification.
    """

    try:
        connection = mysql.connector.connect(
            host=os.getenv("AUTH_DB_HOST", "auth-db"),
            port=int(os.getenv("AUTH_DB_PORT", "3306")),
            database=os.getenv("AUTH_DB_NAME"),
            user=os.getenv("AUTH_DB_USER"),
            password=os.getenv("AUTH_DB_PASSWORD"),
            connection_timeout=5
        )

        return connection

    except Error as error:
        print("Erreur de connexion à MySQL :", error)
        return None
