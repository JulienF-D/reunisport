
import os
import mysql.connector
from mysql.connector import Error


def get_db_connection():
    """
    Ouvre une connexion à la base de données MySQL
    du microservice Catalogue.
    """

    try:
        connection = mysql.connector.connect(
            host=os.getenv("CATALOGUE_DB_HOST", "catalogue-db"),
            port=int(os.getenv("CATALOGUE_DB_PORT", "3306")),
            database=os.getenv("CATALOGUE_DB_NAME"),
            user=os.getenv("CATALOGUE_DB_USER"),
            password=os.getenv("CATALOGUE_DB_PASSWORD"),
            connection_timeout=5
        )

        return connection

    except Error as error:
        print("Erreur de connexion à MySQL :", error)
        return None
