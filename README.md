# RéuniSport

## Présentation

RéuniSport est une application web qui permet aux clubs sportifs de consulter et de réserver du matériel sportif. Un administrateur peut gérer les équipements et les comptes des clubs.

## Fonctionnalités

- Connexion et déconnexion.
- Consultation du catalogue des équipements.
- Ajout, modification et désactivation des équipements par l'administrateur.
- Création de comptes clubs.
- Création et consultation des réservations.
- Annulation des réservations par les clubs.
- Consultation et filtrage des réservations par l'administrateur.

## Technologies utilisées

- HTML, CSS et JavaScript pour le frontend.
- Python et Flask pour les API.
- MySQL pour les bases de données.
- Nginx pour la passerelle.
- Docker et Docker Compose pour les conteneurs.
- JWT pour l'authentification.
- bcrypt pour le hachage des mots de passe.

## Architecture

Le projet est composé de 8 conteneurs Docker :

1. gateway
2. front
3. auth-service
4. catalogue-service
5. reservation-service
6. auth-db
7. catalogue-db
8. reservation-db

Chaque service possède sa propre base de données. Le navigateur communique uniquement avec la passerelle gateway.

## Installation et lancement

1. Créer un fichier `.env` à partir de `.env.example`.
2. Renseigner les variables d'environnement nécessaires.
3. Démarrer le projet avec :

   `docker compose up -d --build`

4. Ouvrir l'application dans le navigateur :

   http://localhost:8080

## Tests

Pour lancer les tests des règles de réservation :

`docker compose exec reservation-service python /app/test_regles.py`

## Codes HTTP utilisés

| Code | Signification |
|---|---|
| 200 | Requête réussie |
| 201 | Ressource créée |
| 204 | Succès sans contenu |
| 400 | Requête invalide |
| 401 | Utilisateur non authentifié |
| 403 | Accès interdit |
| 404 | Ressource introuvable |
| 409 | Conflit de réservation |
| 503 | Service indisponible |

## Documentation

- Documentation des API : `docs/api.yaml`
- Registre RGPD : `docs/registre-rgpd.md`

## Sécurité

- Les mots de passe sont hachés avec bcrypt.
- Les API protégées vérifient les jetons JWT et les rôles.
- Les bases de données ne sont pas directement accessibles depuis le poste hôte.
- Les informations sensibles sont configurées dans le fichier `.env`.

---

Projet pédagogique : RéuniSport.
