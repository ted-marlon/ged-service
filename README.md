# Backend GED ERP - Documentation Service

Ce projet est un backend Django pour la gestion de la documentation d'un ERP de construction, utilisant MinIO pour le stockage des fichiers et Django REST Framework pour l'API SOA.

## Démarrage rapide

1. Installez les dépendances (déjà installées via pip).
2. Configurez MinIO dans les paramètres Django.
3. Lancez le serveur Django :
   ```cmd
   python manage.py runserver
   ```

## Structure du projet
- backend/ : Projet Django principal
- .github/copilot-instructions.md : Instructions pour Copilot

## Prochaines étapes
- Créer une app Django pour la gestion des documents
- Ajouter la configuration MinIO
- Exposer des endpoints REST pour l'upload, le téléchargement et la gestion des métadonnées
