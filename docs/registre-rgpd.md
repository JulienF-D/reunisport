# Registre de traitement des données personnelles — RéuniSport

## 1. Responsable du traitement
Responsable : équipe projet RéuniSport (projet pédagogique).

## 2. Objectif du traitement
Gérer les comptes utilisateurs, le catalogue de matériel sportif et les réservations effectuées par les clubs.

## 3. Personnes concernées
- Administrateurs de la plateforme.
- Utilisateurs des clubs.

## 4. Données collectées
- Identifiant et nom d'utilisateur.
- Mot de passe sous forme de hash sécurisé (bcrypt).
- Rôle de l'utilisateur (administrateur ou club).
- Identifiant du club associé à une réservation.
- Équipement réservé.
- Dates et heures de réservation.
- Statut de la réservation.
- Journaux de connexion : date, identifiant et adresse IP.

Aucun mot de passe en clair ne doit être enregistré dans les journaux.

## 5. Durée de conservation
Les données sont conservées pendant la durée nécessaire au fonctionnement et au suivi des réservations dans le cadre du projet pédagogique. Une politique de suppression devra être définie pour une mise en production.

## 6. Destinataires
Les données sont accessibles uniquement aux services applicatifs autorisés :
- Service d'authentification.
- Service catalogue.
- Service réservation.
- Administrateur, selon ses droits.

Un club ne peut consulter que ses propres réservations.

## 7. Mesures de sécurité
- Mots de passe hachés avec bcrypt.
- Authentification par jeton JWT signé et limité dans le temps.
- Vérification du rôle et du jeton par les services.
- Accès aux routes protégé selon les permissions.
- Requêtes SQL paramétrées.
- Fichier .env exclu du dépôt Git.
- Bases de données non exposées directement sur Internet.
- Communication avec les services internes via le réseau Docker.
- Données affichées côté navigateur sans insertion HTML non sécurisée.

## 8. Droits des personnes
Dans une mise en production, les utilisateurs devront pouvoir exercer leurs droits d'accès, de rectification et d'effacement selon les règles applicables. Une procédure de traitement des demandes devra être mise en place.

## 9. Révision du registre
Ce registre devra être actualisé en cas de modification des données collectées, des finalités ou des mesures de sécurité.

Document établi dans le cadre du projet pédagogique RéuniSport.
