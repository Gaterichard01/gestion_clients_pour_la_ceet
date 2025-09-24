Application de Gestion de Clients
Ce projet est une application web de gestion de clients, développée avec le framework Django. Elle permet de gérer les informations des clients, de suivre les statistiques en temps réel et d'exporter les données.

Fonctionnalités Clés
Tableau de Bord Dynamique : Affiche les statistiques des clients (total, propriétaires, locataires) avec des pourcentages de croissance mis à jour en temps réel.
Gestion des Clients :
Ajout de nouveaux clients.
Modification des informations des clients existants.
Suppression de clients (nécessite une autorisation).
Export de Données : Permet d'exporter la liste des clients au format Excel (.xlsx).
Interface Utilisateur : Interface simple et épurée, avec un fond d'écran personnalisé et des boutons aux couleurs de la CEET.
Technologies Utilisées
Backend : Python, Django
Frontend : HTML, CSS (Bootstrap), JavaScript (Chart.js pour les graphiques)
Base de Données : mysql
Versionning : Git & GitHub
Installation et Utilisation
Pour faire tourner l'application en local, suis les étapes suivantes :

1-Clone le dépôt :
git clone https://github.com/ton_nom_utilisateur/ton_projet.git
cd ton_projet

2-Crée un environnement virtuel et active-le :
python -m venv venv
# Sur Windows :
venv\Scripts\activate
3-Installe les dépendances :
pip install -r requirements.txt
4-Applique les migrations de la base de données :
python manage.py migrate
5-Crée un super-utilisateur (pour accéder à l'interface d'administration) :
python manage.py createsuperuser
6-Démarre le serveur de développement :
python manage.py runserver
-
L'application sera accessible à l'adresse suivante : http://127.0.0.1:8000/
-
