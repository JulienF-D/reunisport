
import os
import bcrypt

from database import get_db_connection


def create_user(connection, username, password, role):
    """
    Crée un utilisateur avec un mot de passe haché.
    """

    cursor = connection.cursor()

    # Vérifie si le nom d'utilisateur existe déjà
    cursor.execute(
        "SELECT id FROM users WHERE username = %s",
        (username,)
    )

    if cursor.fetchone():
        print(f"Le compte {username} existe déjà.")
        cursor.close()
        return

    # Hache le mot de passe avec bcrypt
    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    # Enregistre le compte dans MySQL
    cursor.execute(
        """
        INSERT INTO users (username, password_hash, role)
        VALUES (%s, %s, %s)
        """,
        (username, password_hash, role)
    )

    connection.commit()

    print(f"Compte {username} créé avec le rôle {role}.")

    cursor.close()


def seed_users():
    """
    Crée les trois comptes initiaux de RéuniSport.
    """

    connection = get_db_connection()

    if connection is None:
        print("Impossible de se connecter à la base de données.")
        return

    try:
        users = [
            (
                os.getenv("ADMIN_USERNAME"),
                os.getenv("ADMIN_PASSWORD"),
                "admin"
            ),
            (
                os.getenv("CLUB1_USERNAME"),
                os.getenv("CLUB1_PASSWORD"),
                "club"
            ),
            (
                os.getenv("CLUB2_USERNAME"),
                os.getenv("CLUB2_PASSWORD"),
                "club"
            )
        ]

        for username, password, role in users:
            if not username or not password:
                raise ValueError(
                    "Une variable de compte initial est manquante."
                )

            create_user(connection, username, password, role)

    finally:
        connection.close()


if __name__ == "__main__":
    seed_users()
