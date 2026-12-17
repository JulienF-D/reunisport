import os
import bcrypt
from database import get_db_connection

connection = get_db_connection()
cursor = connection.cursor()

comptes = [
    ("ADMIN_USERNAME", "ADMIN_PASSWORD"),
    ("CLUB1_USERNAME", "CLUB1_PASSWORD"),
    ("CLUB2_USERNAME", "CLUB2_PASSWORD"),
]

for user_var, password_var in comptes:
    username = os.getenv(user_var)
    password = os.getenv(password_var)

    if not username or not password:
        print("Variable manquante :", user_var)
        continue

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    cursor.execute(
        "UPDATE users SET password_hash = %s WHERE username = %s",
        (password_hash, username)
    )

    print(username, ":", cursor.rowcount, "compte(s) modifié(s)")

connection.commit()
cursor.close()
connection.close()
