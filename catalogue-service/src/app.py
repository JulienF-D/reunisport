
from flask import Flask, jsonify, request
from database import get_db_connection
from functools import wraps
import jwt
import os

app = Flask(__name__)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):

        token = None

        # Récupérer le jeton dans l'en-tête Authorization
        if "Authorization" in request.headers:
            auth_header = request.headers["Authorization"]

            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]

        # Vérifier que le jeton existe
        if not token:
            return jsonify({
                "error": "Jeton manquant"
            }), 401

        try:
            # Vérifier la signature et l'expiration du jeton
            data = jwt.decode(
                token,
                os.getenv("JWT_SECRET"),
                algorithms=["HS256"]
            )

            request.current_user = data

        except jwt.ExpiredSignatureError:
            return jsonify({
                "error": "Jeton expiré"
            }), 401

        except jwt.InvalidTokenError:
            return jsonify({
                "error": "Jeton invalide"
            }), 401

        return f(*args, **kwargs)

    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):

        if request.current_user.get("role") != "admin":
            return jsonify({
                "error": "Accès réservé aux administrateurs"
            }), 403

        return f(*args, **kwargs)

    return decorated

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "service": "catalogue-service",
        "status": "ok"
    }), 200


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Bienvenue sur le service Catalogue ReuniSport"
    }), 200


@app.route("/api/equipements", methods=["GET"])
def get_equipements():
    """
    Retourne la liste des équipements actifs.
    """

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "error": "Impossible de se connecter à la base de données"
        }), 503

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, nom, description, categorie, is_active, created_at
            FROM equipements
            WHERE is_active = TRUE
        """)

        equipements = cursor.fetchall()

        cursor.close()

        return jsonify(equipements), 200

    finally:
        connection.close()


@app.route("/api/equipements/<int:equipement_id>", methods=["GET"])
def get_equipement(equipement_id):
    """
    Retourne un équipement actif à partir de son identifiant.
    """

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "error": "Impossible de se connecter à la base de données"
        }), 503

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, nom, description, categorie, is_active, created_at
            FROM equipements
            WHERE id = %s AND is_active = TRUE
        """, (equipement_id,))

        equipement = cursor.fetchone()

        cursor.close()

        if equipement is None:
            return jsonify({
                "error": "Équipement introuvable"
            }), 404

        return jsonify(equipement), 200

    finally:
        connection.close()


@app.route("/api/equipements", methods=["POST"])
@token_required
@admin_required
def create_equipement():

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Données manquantes"
        }), 400

    nom = data.get("nom")
    categorie = data.get("categorie")
    description = data.get("description", "")

    if not nom or not categorie:
        return jsonify({
            "error": "Le nom et la catégorie sont obligatoires"
        }), 400

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "error": "Impossible de se connecter à la base de données"
        }), 503

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO equipements (nom, description, categorie)
            VALUES (%s, %s, %s)
        """, (nom, description, categorie))

        connection.commit()

        equipement_id = cursor.lastrowid

        cursor.close()

        return jsonify({
            "message": "Équipement créé avec succès",
            "id": equipement_id
        }), 201

    finally:
        connection.close()


@app.route("/api/equipements/<int:equipement_id>", methods=["PUT"])
@token_required
@admin_required
def update_equipement(equipement_id):

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Données manquantes"
        }), 400

    nom = data.get("nom")
    categorie = data.get("categorie")
    description = data.get("description", "")

    if not nom or not categorie:
        return jsonify({
            "error": "Le nom et la catégorie sont obligatoires"
        }), 400

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "error": "Impossible de se connecter à la base de données"
        }), 503

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE equipements
            SET nom = %s,
                description = %s,
                categorie = %s
            WHERE id = %s AND is_active = TRUE
        """, (nom, description, categorie, equipement_id))

        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({
                "error": "Équipement introuvable"
            }), 404

        cursor.close()

        return jsonify({
            "message": "Équipement modifié avec succès"
        }), 200

    finally:
        connection.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)

@app.route("/api/equipements/<int:equipement_id>/desactiver", methods=["PUT"])
@token_required
@admin_required
def deactivate_equipement(equipement_id):

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "error": "Impossible de se connecter à la base de données"
        }), 503

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE equipements
            SET is_active = FALSE
            WHERE id = %s AND is_active = TRUE
        """, (equipement_id,))

        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({
                "error": "Équipement introuvable ou déjà désactivé"
            }), 404

        cursor.close()

        return jsonify({
            "message": "Équipement désactivé avec succès"
        }), 200

    finally:
        connection.close()