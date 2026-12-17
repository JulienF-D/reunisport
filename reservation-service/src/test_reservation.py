
import requests
import getpass
from datetime import datetime, timedelta

# Adresses des services Docker
AUTH_URL = "http://auth-service:5000"
RESERVATION_URL = "http://localhost:5002"

# Demander le mot de passe sans l'afficher
password = getpass.getpass("Mot de passe du compte club1 : ")

# Préparer les identifiants
identifiants = {
    "username": "club1",
    "password": password
}

# Étape 1 : connexion au service Auth
response = requests.post(
    f"{AUTH_URL}/api/auth/login",
    json=identifiants,
    timeout=5
)

print("Connexion - Code HTTP :", response.status_code)

if response.status_code != 200:
    print("Échec de la connexion :", response.json())
    raise SystemExit

# Récupérer le JWT sans l'afficher
token = response.json()["token"]
print("Connexion réussie. Jeton JWT récupéré.")

# Étape 2 : préparer une réservation pour demain à 9 h
date_debut = (
    datetime.now() + timedelta(days=1)
).replace(hour=9, minute=0, second=0, microsecond=0)

date_fin = date_debut + timedelta(hours=2)

donnees_reservation = {
    "equipement_id": 1,
    "date_debut": date_debut.strftime("%Y-%m-%d %H:%M"),
    "date_fin": date_fin.strftime("%Y-%m-%d %H:%M")
}

# Étape 3 : envoyer la demande au service Réservation
entetes = {
    "Authorization": f"Bearer {token}"
}

response = requests.post(
    f"{RESERVATION_URL}/api/reservations",
    json=donnees_reservation,
    headers=entetes,
    timeout=5
)

print("Création réservation - Code HTTP :", response.status_code)
print("Réponse :", response.json())
