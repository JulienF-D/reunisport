from database import get_db_connection


def initialize_database():
    connection = get_db_connection()

    if connection is None:
        print("Impossible de se connecter à la base Réservation.")
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                id INT AUTO_INCREMENT PRIMARY KEY,
                club_id INT NOT NULL,
                equipement_id INT NOT NULL,
                date_debut DATETIME NOT NULL,
                date_fin DATETIME NOT NULL,
                statut ENUM('confirmee', 'annulee') NOT NULL DEFAULT 'confirmee',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()
        cursor.close()

        print("Table reservations créée avec succès.")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()