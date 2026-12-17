
import os
import json
import urllib.request
import urllib.error
from app import app

# 1. Connexion administrateur
client = app.test_client()

login = client.post(
    "/api/auth/login",
    json={
        "username": os.getenv("ADMIN_USERNAME"),
        "password": os.getenv("ADMIN_PASSWORD")
    }
)

if login.status_code != 200:
    print("Erreur de connexion admin :", login.status_code)
    print(login.get_json())
    raise SystemExit(1)

token = login.get_json()["token"]

base = "http://catalogue-service:5001/api/equipements"


# 2. Fonction pour communiquer avec le catalogue
def requete(url, method="GET", data=None):
    headers = {
        "Authorization": "Bearer " + token
    }

    contenu = None

    if data is not None:
        headers["Content-Type"] = "application/json"
        contenu = json.dumps(data).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=contenu,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(req) as response:
            resultat = response.read().decode("utf-8")
            return response.status, json.loads(resultat) if resultat else {}

    except urllib.error.HTTPError as erreur:
        print("Erreur API :", erreur.code)
        print(erreur.read().decode("utf-8"))
        return erreur.code, {}

    except urllib.error.URLError as erreur:
        print("Catalogue inaccessible :", erreur)
        return 503, {}


# 3. Récupération des équipements existants
status, resultat = requete(base)

if status != 200:
    print("Impossible de récupérer le catalogue.")
    raise SystemExit(1)

if isinstance(resultat, list):
    equipements = resultat
else:
    equipements = resultat.get("equipements", [])

print("Équipements actifs actuellement :", len(equipements))

noms = {
    e.get("nom", "").strip().lower()
    for e in equipements
}


# 4. Équipements à ajouter
candidats = [
    {
        "nom": "Ballon de basketball",
        "description": "Ballon pour les entraînements de basketball",
        "categorie": "Basketball"
    },
    {
        "nom": "Filet de volleyball",
        "description": "Filet pour les entraînements de volleyball",
        "categorie": "Volleyball"
    },
    {
        "nom": "Ballon de handball",
        "description": "Ballon pour les entraînements de handball",
        "categorie": "Handball"
    },
    {
        "nom": "Raquette de tennis",
        "description": "Raquette pour les entraînements de tennis",
        "categorie": "Tennis"
    },
    {
        "nom": "Tapis de gymnastique",
        "description": "Tapis pour les exercices de gymnastique",
        "categorie": "Gymnastique"
    }
]


# 5. Ajout jusqu'à obtenir 5 équipements actifs
for equipement in candidats:

    if len(equipements) >= 5:
        break

    if equipement["nom"].lower() in noms:
        continue

    code, resultat = requete(base, "POST", equipement)

    if code in (200, 201):
        print("Équipement ajouté :", equipement["nom"])
        equipements.append(equipement)
        noms.add(equipement["nom"].lower())
    else:
        print("Échec de l'ajout :", equipement["nom"])


# 6. Bilan
print("--------------------------------")
print("TOTAL DES ÉQUIPEMENTS ACTIFS :", len(equipements))
print("--------------------------------")

if len(equipements) >= 5:
    print("SUCCÈS : le catalogue contient au moins 5 équipements.")
else:
    print("ATTENTION : il manque encore des équipements.")
