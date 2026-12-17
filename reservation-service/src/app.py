from flask import Flask, jsonify, request
from database import get_db_connection
from functools import wraps
from datetime import datetime, timedelta
import jwt
import os
import requests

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

def club_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):

        if request.current_user.get("role") != "club":
            return jsonify({
                "error": "Accès réservé aux clubs"
            }), 403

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

def verifier_equipement(equipement_id):

    catalogue_url = os.getenv(
        "CATALOGUE_SERVICE_URL",
        "http://catalogue-service:5001"
    )

    try:
        response = requests.get(
            f"{catalogue_url}/api/equipements/{equipement_id}",
            timeout=5
        )

        if response.status_code == 200:
            return True, "Équipement disponible"

        if response.status_code == 404:
            return False, "Équipement introuvable ou désactivé"

        return None, "Erreur du service Catalogue"

    except requests.RequestException:
        return None, "Service Catalogue indisponible"


def verifier_chevauchement(
    cursor,
    equipement_id,
    date_debut,
    date_fin
):
    cursor.execute("""
        SELECT id
        FROM reservations
        WHERE equipement_id = %s
          AND statut = 'confirmee'
          AND date_debut < %s
          AND date_fin > %s
        LIMIT 1
    """, (equipement_id, date_fin, date_debut))

    return cursor.fetchone() is not None


@app.route("/api/reservations", methods=["POST"])
@token_required
@club_required
def create_reservation():

    data = request.get_json()

    if not data:
        return jsonify({"error": "Données manquantes"}), 400

    equipement_id = data.get("equipement_id")
    date_debut_str = data.get("date_debut")
    date_fin_str = data.get("date_fin")

    if not equipement_id or not date_debut_str or not date_fin_str:
        return jsonify({
            "error": "L'équipement, la date de début et la date de fin sont obligatoires"
        }), 400

    try:
        equipement_id = int(equipement_id)

        date_debut = datetime.strptime(
            date_debut_str, "%Y-%m-%d %H:%M"
        )

        date_fin = datetime.strptime(
            date_fin_str, "%Y-%m-%d %H:%M"
        )

    except (ValueError, TypeError):
        return jsonify({
            "error": "Format invalide. Utilisez YYYY-MM-DD HH:MM"
        }), 400

    valide, message = verifier_dates(date_debut, date_fin)

    if not valide:
        return jsonify({"error": message}), 400

    equipement_valide, message = verifier_equipement(equipement_id)

    if equipement_valide is None:
        return jsonify({"error": message}), 503

    if not equipement_valide:
        return jsonify({"error": message}), 404

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "error": "Base de données indisponible"
        }), 503

    try:
        cursor = connection.cursor(dictionary=True)

        chevauchement = verifier_chevauchement(
            cursor,
            equipement_id,
            date_debut,
            date_fin
        )

        if chevauchement:
            return jsonify({
                "error": "Cet équipement est déjà réservé sur ce créneau"
            }), 409

        club_id = request.current_user.get("user_id")

        if club_id is None:
            return jsonify({
                "error": "Identifiant utilisateur absent du jeton"
            }), 401

        cursor.execute("""
            INSERT INTO reservations (
                club_id,
                equipement_id,
                date_debut,
                date_fin
            )
            VALUES (%s, %s, %s, %s)
        """, (
            club_id,
            equipement_id,
            date_debut,
            date_fin
        ))

        connection.commit()

        reservation_id = cursor.lastrowid

        return jsonify({
            "message": "Réservation créée avec succès",
            "reservation_id": reservation_id
        }), 201

    finally:
        cursor.close()
        connection.close()


@app.route("/api/reservations/mes", methods=["GET"])
@token_required
@club_required
def get_my_reservations():

    # Récupérer l'identifiant du club connecté
    club_id = request.current_user.get("user_id")

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "error": "Base de données indisponible"
        }), 503

    try:
        cursor = connection.cursor(dictionary=True)

        # Récupérer uniquement les réservations de ce club
        cursor.execute("""
            SELECT
                id,
                equipement_id,
                date_debut,
                date_fin,
                statut,
                created_at
            FROM reservations
            WHERE club_id = %s
            ORDER BY date_debut DESC
        """, (club_id,))

        reservations = cursor.fetchall()

        return jsonify({
            "reservations": reservations
        }), 200

    finally:
        cursor.close()
        connection.close()


@app.route("/api/reservations/<int:reservation_id>", methods=["DELETE"])
@token_required
@club_required
def cancel_reservation(reservation_id):

    # Récupérer l'identifiant du club connecté
    club_id = request.current_user.get("user_id")

    # Se connecter à la base de données
    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "error": "Base de données indisponible"
        }), 503

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        # Rechercher la réservation appartenant à ce club
        cursor.execute("""
            SELECT id, date_debut, statut
            FROM reservations
            WHERE id = %s AND club_id = %s
        """, (reservation_id, club_id))

        reservation = cursor.fetchone()

        if reservation is None:
            return jsonify({
                "error": "Réservation introuvable"
            }), 404

        # Vérifier que la réservation n'est pas déjà annulée
        if reservation["statut"] == "annulee":
            return jsonify({
                "error": "Cette réservation est déjà annulée"
            }), 400

        # Récupérer la date et l'heure actuelles
        maintenant = datetime.now()

        # Calculer le délai avant le début de la réservation
        delai_avant_reservation = reservation["date_debut"] - maintenant

        # Refuser l'annulation si le délai est de 48 heures ou moins
        if delai_avant_reservation <= timedelta(hours=48):
            return jsonify({
                "error": "Annulation impossible : la réservation commence dans 48 heures ou moins"
            }), 400

        # Mettre à jour le statut de la réservation
        cursor.execute("""
            UPDATE reservations
            SET statut = 'annulee'
            WHERE id = %s AND club_id = %s
        """, (reservation_id, club_id))

        connection.commit()

        return jsonify({
            "message": "Réservation annulée avec succès",
            "reservation_id": reservation_id
        }), 200

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()



@app.route("/api/reservations", methods=["GET"])
@token_required
@admin_required
def get_all_reservations():

    equipement = request.args.get("equipement")
    date = request.args.get("date")

    conditions = []
    params = []

    if equipement:
        try:
            equipement = int(equipement)
        except ValueError:
            return jsonify({"error": "Identifiant équipement invalide"}), 400

        conditions.append("equipement_id = %s")
        params.append(equipement)

    if date:
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return jsonify({"error": "Format de date invalide (AAAA-MM-JJ)"}), 400

        conditions.append("DATE(date_debut) = %s")
        params.append(date)

    sql = """
        SELECT id, club_id, equipement_id, date_debut,
               date_fin, statut, created_at
        FROM reservations
    """

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " ORDER BY date_debut DESC"

    connection = get_db_connection()

    if connection is None:
        return jsonify({"error": "Base de données indisponible"}), 503

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(sql, tuple(params))
        reservations = cursor.fetchall()

        return jsonify({"reservations": reservations}), 200

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()



def verifier_dates(date_debut, date_fin):
    maintenant = datetime.now()

    if date_debut <= maintenant:
        return False, "La réservation doit commencer dans le futur."

    if date_debut > maintenant + timedelta(days=60):
        return False, "La réservation ne peut pas dépasser 60 jours."

    if date_fin <= date_debut:
        return False, "La date de fin doit être après le début."

    duree = date_fin - date_debut
    if duree < timedelta(hours=1) or duree > timedelta(hours=8):
        return False, "La durée doit être comprise entre 1 et 8 heures."

    ouverture = date_debut.replace(hour=7, minute=0, second=0, microsecond=0)
    fermeture = date_debut.replace(hour=22, minute=0, second=0, microsecond=0)

    if date_debut < ouverture or date_debut >= fermeture or date_fin > fermeture:
        return False, "Les réservations sont autorisées entre 7h et 22h."

    return True, "Dates et horaires valides."

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "service": "reservation-service",
        "status": "ok"
    }), 200


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Bienvenue sur le service Reservation ReuniSport"
    }), 200