from flask import Flask, jsonify, request
from dotenv import load_dotenv
from database import get_db_connection

import os
import bcrypt
import jwt
from datetime import datetime, timedelta, timezone
from functools import wraps


# Charge les variables du fichier .env
load_dotenv()

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "service": "auth-service",
        "status": "ok"
    }), 200


@app.route("/health/db", methods=["GET"])
def database_health():
    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "service": "auth-service",
            "database": "error",
            "message": "Connexion à MySQL impossible"
        }), 503

    connection.close()

    return jsonify({
        "service": "auth-service",
        "database": "connected"
    }), 200


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Bienvenue sur le service d'authentification ReuniSport"
    }), 200


def token_required(f):
    """
    Vérifie la validité du JWT envoyé par l'utilisateur.
    """

    @wraps(f)
    def decorated(*args, **kwargs):

        # Récupère l'en-tête Authorization
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({
                "error": "Jeton d'authentification manquant"
            }), 401

        # Vérifie le format Bearer
        parts = auth_header.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({
                "error": "Format du jeton invalide"
            }), 401

        token = parts[1]

        try:
            # Vérifie la signature et l'expiration du JWT
            data = jwt.decode(
                token,
                os.getenv("JWT_SECRET"),
                algorithms=["HS256"]
            )

        except jwt.ExpiredSignatureError:
            return jsonify({
                "error": "Jeton expiré"
            }), 401

        except jwt.InvalidTokenError:
            return jsonify({
                "error": "Jeton invalide"
            }), 401

        # Transmet les informations du compte à la route protégée
        request.current_user = data

        return f(*args, **kwargs)

    return decorated
    
    

@app.route("/api/auth/login", methods=["POST"])
def login():
    # Récupère les données envoyées par l'utilisateur
    data = request.get_json()

    if not data:
        return jsonify({"error": "Données JSON manquantes"}), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "error": "Identifiant et mot de passe obligatoires"
        }), 400

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "error": "Base de données indisponible"
        }), 503

    try:
        cursor = connection.cursor(dictionary=True)

        # Recherche le compte dans la base de données
        cursor.execute(
            """
            SELECT id, username, password_hash, role, is_active
            FROM users
            WHERE username = %s
            """,
            (username,)
        )

        user = cursor.fetchone()

        cursor.close()

        # Vérifie que le compte existe et est actif
        if user is None or not user["is_active"]:
            return jsonify({
                "error": "Identifiant ou mot de passe incorrect"
            }), 401

        # Vérifie le mot de passe avec bcrypt
        password_is_valid = bcrypt.checkpw(
            password.encode("utf-8"),
            user["password_hash"].encode("utf-8")
        )

        if not password_is_valid:
            return jsonify({
                "error": "Identifiant ou mot de passe incorrect"
            }), 401

        # Crée un jeton JWT valable une heure
        token = jwt.encode(
            {
                "user_id": user["id"],
                "username": user["username"],
                "role": user["role"],
                "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
            },
            os.getenv("JWT_SECRET"),
            algorithm="HS256"
        )

        return jsonify({
            "message": "Connexion réussie",
            "token": token,
            "user": {
                "id": user["id"],
                "username": user["username"],
                "role": user["role"]
            }
        }), 200

    finally:
        connection.close()


@app.route("/api/auth/users", methods=["POST"])
@token_required
def create_user():

    # Vérifie que l'utilisateur connecté est administrateur
    if request.current_user["role"] != "admin":
        return jsonify({
            "error": "Accès interdit : droits insuffisants"
        }), 403

    # Récupère les informations du nouveau compte
    data = request.get_json()

    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"error": "Identifiant et mot de passe obligatoires"}), 400

    username = data["username"]
    password = data["password"]
    role = "club"

    # Connexion à la base de données
    connection = get_db_connection()

    if connection is None:
        return jsonify({"error": "Base de données indisponible"}), 503

    cursor = connection.cursor()

    # Vérifie si le compte existe déjà
    cursor.execute(
        "SELECT id FROM users WHERE username = %s",
        (username,)
    )

    if cursor.fetchone():
        cursor.close()
        connection.close()
        return jsonify({"error": "Cet identifiant existe déjà"}), 409

    # Hache le mot de passe avant de l'enregistrer
    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    # Enregistre le nouveau compte dans MySQL
    cursor.execute(
        """
        INSERT INTO users (username, password_hash, role)
        VALUES (%s, %s, %s)
        """,
        (username, password_hash, role)
    )

    connection.commit()
    cursor.close()
    connection.close()

    return jsonify({
        "message": "Compte club créé avec succès"
    }), 201
    
@app.route("/api/auth/me", methods=["GET"])
@token_required
def get_current_user():
    return jsonify({
        "user_id": request.current_user["user_id"],
        "username": request.current_user["username"],
        "role": request.current_user["role"]
    }), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
