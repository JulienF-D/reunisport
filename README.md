# RéuniSport

## Présentation
RéuniSport est une application web de gestion et de réservation de matériel sportif destinée aux clubs.

## Fonctionnalités
- Connexion et déconnexion des utilisateurs.
- Consultation publique du catalogue des équipements actifs.
- Gestion des équipements par l'administrateur.
- Création de réservations par les clubs.
- Consultation et annulation des réservations par leur club.
- Consultation et filtrage des réservations par l'administrateur.

## Technologies
- Frontend : HTML, CSS, JavaScript.
- Passerelle : Nginx.
- Backend : Python et Flask.
- Bases de données : MySQL.
- Conteneurisation : Docker et Docker Compose.
- Authentification : JWT et bcrypt.

## Architecture
L'application est composée de huit conteneurs :
1. gateway
2. front
3. auth-service
4. catalogue-service
5. reservation-service
6. auth-db
7. catalogue-db
8. reservation-db

Le navigateur communique uniquement avec la passerelle gateway. Les services communiquent entre eux sur le réseau Docker.

## Lancement du projet
1. Créer le fichier `.env` à partir de `.env.example`.
2. Renseigner les variables d'environnement nécessaires.
3. Démarrer les conteneurs avec :

`docker compose up -d --build`

4. Accéder à l'application : http://localhost:8080

## Tests
Exécuter les tests des règles de réservation :

`docker compose exec reservation-service python /app/test_regles.py`

## Documentation
- API : `docs/api.yaml`
- Registre RGPD : `docs/registre-rgpd.md`

## Sécurité
Les mots de passe sont hachés avec bcrypt. Les services vérifient les jetons JWT et les rôles. Les bases de données ne sont pas exposées directement sur le poste hôte.

Projet pédagogique RéuniSport.


Les erreurs HTTP:
Code	Signification	Exemple dans ton projet
200	Succès	Connexion ou consultation réussie
201	Création réussie	Compte ou réservation créé
204	Succès sans contenu	Annulation réussie
400	Mauvaise requête	Date invalide
401	Non authentifié	JWT absent ou invalide
403	Accès interdit	Un club tente de créer un compte
404	Introuvable	Équipement inexistant
409	Conflit	Réservation qui chevauche une autre
503	Service indisponible	Catalogue en panne
