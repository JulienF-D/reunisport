
from database import get_db_connection


def initialize_database():
    """
    Crée la table des équipements si elle n'existe pas.
    """

    connection = get_db_connection()

    if connection is None:
        print("Impossible de se connecter à la base Catalogue.")
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS equipements (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nom VARCHAR(150) NOT NULL,
                description TEXT,
                categorie VARCHAR(100) NOT NULL,
                is_active BOOLEAN NOT NULL DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()
        cursor.close()

        print("Table equipements créée avec succès.")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
