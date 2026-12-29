
# Changelog de tout le projet

## Description 

Cette page permet de de recenser toutes les évolutions mise en place depuis le début 

## Format 

### Majeur.Minor.Patch - Date
Chaque future version utilisera ce format simple :
Sécurité
- Éléments de sécurisation pour les utilisateurs ou l'infrastructure

Nouveautés
- Nouvelles fonctionnalités 

Améliorations
- Amélioration de fonctionnalités existantes

Modifications
- Changement de comportement 

Corrections
- Corrections de bugs ou d'anomalies

Fiabilité & Confiance
- Permet d'améliorer le déploiement, infrastructure et d'autres élément pour améliorer la fiabilité

------------------------------
## Historique

### 0.6.6 - 2026/12 :
Sécurité
- Mise à jours des dépendances

Corrections
- Changement de formule pour le calcul du CPU pour le monitoring 

### 0.6.5 - 2026/12 :
Corrections
- Correction CI/CD

### 0.6.4 - 2026/12 :
Corrections
- Correction CI/CD

### 0.6.3 - 2026/12 :
Corrections
- Correction CI/CD

### 0.6.2 - 2026/12 :
Sécurité
- Création d'un script pour mettre à jour automatiquement les dépendances à jours 

Modifications
- Changement de sens pour le changelog

Fiabilité & Confiance
- Mise en place d'un outils de monitoring afin de voir les ressources de l'infra

### 0.6.1 - 2026/12 :
Sécurité
- Mise à jour de sécurité

Nouveautés
- Ajout de lien permanent vers le site de feedback 
- Ajout d'un nouveau système de personnalisation afin de pouvoir commencer en cours
- Création d'une page de changelog

Corrections
- Correction d'un bug sur le dashboard pour le manager sur la sélection de la période

### 0.6.0 - 2026/12 :
Fiabilité & Confiance
- Montée de version de la base de données pour des raisons de performance et de sécurité

### 0.5.23 - 2026/11 : 
Nouveautés
- Ajout d'un bouton de preview sur la page de création de boutons 

Améliorations
- Amélioration des notifications pour avoir une version anglaise

Corrections
- Corrections des droits des fichiers audio qui ne sont pas récupérables via un script pour le backup automatique
- Corrections des notifications qui se cumulent lors de l'utilisation et s'affichent en masse après sur une nouvelle page

### 0.5.22 - 2026/11 : 
Sécurité
- Renforcement sécurité CSP

Nouveautés
- Ajout d'un bouton pour signaler la mauvaise labellisation 

Améliorations
- Rendu visuel pour le déclenchement des pistes en particulier.

Modifications
- Changement des icônes de soundboard et de boutons

Corrections
- Fix d'un effet "aléatoire" sur le déclenchement d'une piste en particulier.

### 0.5.21 - 2026/11 : 
Sécurité
- Mise à jour de dépendances

Améliorations
- Ajouts de traductions

Nouveautés
- Accessibilité de la labellisation à tout les utilisateurs

Corrections
- Fix de la tentative de retélécharger une piste audio via un lien pour un manager 

### 0.5.20 - 2026/11 : 
Sécurité
- Mise à jour de dépendances

Améliorations
- Ajouts de traductions
- Ajout de page pour suivre les téléchargements Asynchrones pour le manager
- Améliore l'affichage pour l'ajout de tag pour la modération

Corrections
- Fix du conteneur Playwright pour les tests E2E

### 0.5.19 - 2026/11 : 
Corrections
- Corrections déploiement HS

### 0.5.18 - 2026/11 : 
Sécurité
- Mise à jour de dépendances

Nouveautés
- Nouveau indicateur pour la modération

Améliorations
- Séparation du service Celery pour un redémarrage automatique

Fiabilité & Confiance
- Augmentations de la couverture de tests

### 0.5.17 - 2026/10 : 
Nouveautés
- Ajout d'un indicateur de stats sur la page d'accueil

Améliorations
- Amélioration de la gestion des mixers verticaux et couverture de tests 

Corrections
- Corrections de l'icône d'ajout après avoir créé un bouton depuis un soundboard en direct 
- Corrections des fadeout lorsqu'il est désactivé, le son commence désormais à la fin de la piste au lieu de commencer à la durée théorique du fondu de sortie
- Corrections des soundboards partagés qui n'étaient pas actualisés si on ajoutait un nouveau son via le mode édition. 
- Correction de l'affichage des boutons pour modifier le volume côté soundboards partagés  
- Corrections des sliders horizontaux à cause du visuel sous Firefox

### 0.5.16 - 2026/10
Corrections
- Restructuration pour une meilleure organisation des dossiers contenant les musiques 

### 0.5.15 - 2026/10
Améliorations
- Rendre la page d'organisation avancée responsive

Modifications
- Modification de la page avancer de soundboard pour un visuel sur téléphone

Corrections
- Permet d'ajouter une section si aucune n'est présente (par défaut)

### 0.5.14 - 2026/10
Sécurité
- Mise à jour de dépendances

Nouveautés
- Lien Instagram dans le footer
- Pouvoir ajouter un bouton de la communauté depuis la page d'organisation d'un soundboard
- Pouvoir intervertir 2 sections depuis la page d'organisation d'un soundboard

Améliorations
- Ajout de traductions 
- Ajout du SEO pour la page pricing 

Modifications
- Changement de label pour être plus explicite
- Changement de visuel pour les slider horizontaux des boutons

### 0.5.13 - 2026/10
Sécurité
- Mise à jour des dépendances

Corrections
- Corrections d'un bug lorsque l'on démarre un bouton et que l'on arrête très vite, cela cassait l'ensemble du soundboard
- Affichage d'une page d'erreur de base si l'URL est mal écrite (hors path static)

### 0.5.12 - 2026/10
Nouveautés
- Mise en place d'Ansible pour la mise à jour 

Modifications
- Modification de la structure des envois de mails 
- Ajout de token anti-spam sur la page support 

### 0.5.11 - 2026/10
Nouveautés
- Pouvoir avoir une écoute des sons en Edit mode pour les boutons partageables par la communauté

Modifications
- Refonte de la partie de la partie dynamique des formulaires pour les boutons  

Corrections
- Corrections erreurs 500
- Lorsque qu'un utilisateur chargeait un gros fichier et que l'erreur s'affichait, la modal Wait était toujours active
- Correction d'un log en erreur côté soundboard partagé 

Fiabilité & Confiance
- Amélioration de la sécurité dans la chaîne CI/CD 

### 0.5.10 - 2026/10
Sécurité
- Mise à jour des dépendances

Modifications
- Le partage de son est accessible pour tout le monde possedant un compte
- Mise à jour de la visite guidée

Améliorations
- Ajout de traductions sur les pages des paramètres et sidebar processor
- Ajout d'une moyen simple de créer des liens de partages pour la communication
- De la logique de la visite guidée car peu souple

Corrections
- Corrections des notifications qui était n'avait pas toujours le bon type/couleur*
- Rollback Docker digest update

### 0.5.9 - 2026/09
Sécurité
- Mise à jour des dépendances

Modifications
- Modification de procédure technique

Corrections
- Corrections de la page support 

### 0.5.8 - 2026/09
Améliorations
- Ajout de traductions
- Ajout d'un bouton pour ajouter le nombre de pistes audio lors du mode édition 
- Ajout d'une trace de l'activité pour les boutons dupliqués

Modifications
- Suppression des reliquats de Python 

Corrections
- Corrections d'un bug qui n'ajoutait pas les boutons dans les bonnes sections   

Fiabilité & Confiance
- Migrations de nginx à traefik 
- Augmentation de la couverture de tests

### 0.5.7 - 2026/09
Sécurité
- URL celery 

### 0.5.6 - 2026/09
Sécurité
- NPM clean install

### 0.5.5 - 2026/09
Fiabilité & Confiance
- correction doublons déploiement

### 0.5.4 - 2026/09
Sécurité
- Durcissement des packages pour un service 

Améliorations
- Ajout de traductions

Corrections
- bug de filtre les l'interface de modération

### 0.5.3 - 2026/09
Modifications
- Changement de structure entre les boutons et les soundboards
- Modification des pages pour que le centre des modifications soit le soundboard
- Mise à jour de SEO 

Correction :
- Ajout un systeme de cache pour éviter de créer à chaque log une socket. 

### 0.5.2 - 2026/09
Améliorations
- Amélioration de filtres sur les interfaces de modérations

Modifications
- L'ajout de tag n'est plus obligatoire lors de la création d'un bouton

Corrections
- Corrections d'une URL dans la page de FAQ qui provoque une erreur

Fiabilité & Confiance
- Préparation pour la migrations de structure des données pour les soundboards

### 0.5.1 - 2026/09
Corrections
- Corrige le logger graylogger

### 0.5.0 - 2026/09
Nouveautés
- Ajout de test E2E avec Playwright
- Mise en place du script de façon expérimentale pour les bêta-testeurs 

Nouveautés
- Affichage du nom et des tags au survol sur les soundboards publiques

Améliorations
- Amélioration de la place prise pour ajouter un bouton depuis un soundboard
- Ajouter la possibilité de dupliquer sans édition 

Modifications
- Changement d'outils pour la gestion des logs

Corrections
- Corrige le Drag&Drop sur les supports sans souris ( tablette, téléphone, ...)

### 0.4.15 - 2026/09
Sécurité
- Mise à jour des dépendances 

### 0.4.14 - 2026/08
Modifications
- Modification de la FAQ

Fiabilité & Confiance
- Ajout de tests E2E

### 0.4.14 - 2026/08
Sécurité
- Durcissement des packages pour un service 

Nouveautés
- Ajout de l'internationalisation 
- Ajout la possibilité de proposer des sons aux soundboards publiques
- Ajout d'accepter ou refuser la propositions d'ajouter un son aux soundboard
- Ajout de Plumber dans la CI

Modifications
- Changement de logo suite au sondage
- Changement du favicon pour passer par un SVG
- Après enregistrement du compte, la connexion est faite automatiquement
- La création de compte ne nécessite plus le nom est le prénom
- Modification de la home page pour le SEO 

Correction 
- Ajout d'une solution temporaire pour recharger le css en prod
- Corrections des traductions pour les mails qui n'était pas traduits 
- Remise en place de loki pour les logs
- Lorsque l'on passe en plein écran sur mobile, les tooltips peuvent rester présent

### 0.4.13 - 2026/08
Correction 
- Corrections sur les formulaires soundboard/playlist qui ajoute #NaNNaNNaN

### 0.4.12 - 2026/08
Nouveautés
- Ajout d'un monitoring pour avoir la liste des éléments en cours sur un soundboard
- Si un soundboard est vide, l'application propose d'ajouter des sons automatiquement
- Ajout d'un label pour indiquer les type de musique avec les codes couleurs

Améliorations
- Adapte la taille du texte en fonction de la taille des éléments pour les soundboard/playlist
- Ajout d'une fonction qui permet d'avoir une couleur plus douce
- Amélioration du listing des referer pour le manager

Modifications
- Remplacement du "mixer le son" par "Paramètre audio"
- Changement des couleurs par défaut
- Les tooltip des graphiques ignorent désormais les valeur à 0

Correction 
- Ajustement de l'affichage des sliders sous les boutons sur mobile
- Corrections du rendu des courbes pour les fondues au chargement de la page qui était plat
- Corrections du suivi des connexions du middleware

### 0.4.11 - 2026/08
Correction 
- Fix l'absence de traduction dans les mails envoyé 
- Fix de l'affichage des sliders sous les boutons

### 0.4.10 - 2026/08
Correction 
- Fix déploiement 

### 0.4.9 - 2026/08
Sécurité
- Mise à jour de sécurité

Nouveautés
- Ajout d'une page de FAQ

Corrections
- Fix lors de la duplication de boutons 

### 0.4.8 - 2026/08
Nouveautés
- Ajout de nouveaux workflows pour mettre à jour les SHA digest pour les Docker
- Ajout du lien de contact dans le footer
- Ajout de statistique pour le suivi des sources d'arrivées
- Ajout de tags par défaut pour un soundboard si aucun sélectionné 

Améliorations
- Ajout de champ utilisable pour l'internationalisation 

### 0.4.7 - 2026/08
Sécurité
- Mise à jour des dépendances 

Améliorations
- Améliorations des performances sur les soundboards
- Ajout de filtres pour le profil modérateur

Modifications
- Après création d'un soundboard l'application redirige automatiquement vers le soundboard en question
- Ajout de traductions anglaise

Corrections
- Fix sur des problèmes de lenteurs à cause d'un outil de journalisation

### 0.4.6 - 2026/07
Nouveautés
- Début de l'intégration de la CI

Corrections
- Corrections de l'erreur lors de l'ajout de piste audio à un bouton lorsque la limite est atteinte
- Corrections de l'arrêt des sons d'ambiance lorsque un délai est court

Améliorations
- Amélioration de l'observabilité du serveur
- Ajout de filtres côté modération
- Uniformatisation des filtres à travers l'application

### 0.4.5 - 2026/07
Corrections
- Corrections de l'outil qui gère les données de l'observabilité 

### 0.4.4 - 2026/07
Sécurité
- Mise à jour des dépendances 

### 0.4.3 - 2026/07
Sécurité
- Mise à jour des dépendances 

Nouveautés
- Mise en place de fixtures pour accélérer le développement
- Ajout d'un système de tag pour accélérer la recherche de playlist 
- Pouvoir télécharger une piste audio depuis YouTube 
- Ajout d'une page pour le téléchargement différé

Améliorations
- Chargement des composants dynamique lors d'une modal

### 0.4.2 - 2026/07
Corrections
- Mise à jour de NodeJs pour le build des fichiers du front

### 0.4.1 - 2026/07
Corrections
- Erreur lors du déploiement

### 0.4.0 - 2026/07
Sécurité
- Mise à jour des dépendances

Nouveautés
- Ajout d'une page de contact

Améliorations
- Modification des icônes dans la barre de navigation
- Modification de la page d'accueil
- Masque les boutons sur les soundboard publique sinon aucun son derrière 
- Amélioration des boucles/fade sur les petites pistes audio 

### 0.3.12 - 2026/07
Nouveautés
- Ajout d'un mode édition directement sur un soundboard privée, il permet d'ajouter directement les boutons copiables de la communauté ou ses boutons personnels
- Ajout de workflow pour valider de travail
- Ajout d'un nouveau type de fondu exponentiel

Corrections
- Éviter la concurrence pour la labellisation pour ne pas surcharger le serveur
- Correction d'un bugs lors 
- Décalage d'un processus de réduction du poids des fichiers audio ce qui provoquait des erreurs car en cours de réécriture

Améliorations
- Amélioration de la page d'organisation des soundboards
- Amélioration du processus de déploiement sans modifier les droits
- Ajout de fixture pour aider au développement
- Changement d'icône pour accéder à la liste des boutons privés

### 0.3.11 - 2026/06
Corrections
- Corrige le process qui lance les crons

### 0.3.10 - 2026/06
Corrections
- Corrige la fondu de sortie lorsque l'on arrête volontairement

### 0.3.9 - 2026/06
Corrections
- Corrige l'affichage de la notification en privé 
- Corrige le cron qui labelise les musiques

### 0.3.8 - 2026/06
Améliorations
- Ajout du service de pagination pour le labeler IA 

Corrections
- Corrige une erreur de date lors de statistique
- Corrige la documentation pour déployer Grafana
- Corrige le problème de perte de données entre release

### 0.3.7 - 2026/06
Modifications
- Modification de l'email du manager

### 0.3.6 - 2026/06
Corrections
- Correction de l'adresse email d'envoi pour le manager

### 0.3.5 - 2026/06
Nouveautés
- Ajout d'une coloration accessible uniquement pour les bêta-testeurs en violet
- Ajout d'une IA en local pour labelliser les pistes audios (BETA-TEST)
- Ajout d'une visite guidée 
- Ajout d'un fichier llms.txt pour SEO
- Ajout d'un visuel pour les fondues d'entrée et de sortie
- Ajout de statistique pour le Manager 
- Ajout de champ de description pour les soundboards 
 
Améliorations
- Les Soundboards publiques n'afficherons plus les soundboard sans boutons
- Pouvoir choisir le type de Fade IN/OUT sur un bouton
- Amélioration du SEO pour les soundboards publique

Modifications
- Un tag est désormais obligatoire pour un soundboard

Corrections
- Correction de la latence lors du premier lancement du fichier audio

### 0.3.4 - 2026/04
Corrections
- Récupération de l'email via OAuth de Google

### 0.3.3 - 2026/04
Corrections
- L'évolution du son n'était pas prise en compte sur les soundboards partagés
- Corrections de l'affichage des derniers son joué si le soundboard master est rechargé

Améliorations
- Permet de faire évoluer le volume du son en direct lors du déplacement des mixers
- Demande confirmation avant de supprimer une icône

Nouveautés
- Ajout d'un système de mailing pour la communication à disposition des managers
- Ajout d'un onglet pour le manager pour voir l'espace de stockage
- Toutes les playlists sont copiables par défaut
- Tous les soundboards sont publics par défaut
- Ajout de liste de sélection depuis le soundboard
- Authentification par Oauth2 de Google

### 0.3.2 - 2025/12
Améliorations
- Ajout d'une popup lors de la création d'une playlist via un soundboard
- Actualisation automatique du soundboard principal pour les playlist partagé
- Amélioration du visuel des messages de notifications générales

Corrections
- Corrections de messages de doublons sur la page des raccourcis clavier
- Correction de l'affichage des favoris lorsque la sidebar est ouverte

### 0.3.1 - 2025/12
Corrections
- Erreur 500 sur les playlist public

### 0.3.0 - 2025/12
Nouveautés
- Ajout d'une interface pour créer des notifications pour le manager
- Ajout la possibilité de rendre copiable un bouton par les autres utilisateurs
- Ajout d'une interface pour copier les boutons
- Ajout d'une interface pour la modération de blacklister les playlists
- Ajout de la couleur des icônes des mixers en fonction de la couleur des playlists 

Corrections
- Lors de l'ajout de bouton via la playlist, ajout à la dernière position 

### 0.2.5 - 2025/11
Nouveautés
- Ajout d'un système de raccourci clavier pour activer/désactiver les boutons de la playlist

Améliorations
- Afficher les mélangeurs des boutons de playlist partagé seulement si récemment activé afin de conserver l'effet de surprise 
- Ajout d'une bordure de couleur pour différencier les soundboard privé et publique

### 0.2.4 - 2025/11
Améliorations
- Ajout de traductions 

Corrections
- Bugs affichage sur les soundboards partagés 

### 0.2.4 - 2025/11
Corrections
- Correction d'un bug sur l'organisation des soundboards 

### 0.2.3 - 2025/11
Nouveautés
- Ajout du système de traduction pour les bêta-testeurs

Améliorations
- Ajout d'un texte pour informer la notion de temporaire pour la tarification
- Modification tarif pour le niveau de base

Corrections
- Fix l'erreur de page pour l'organisation des soundboard. 

### 0.2.2 - 2025/11
Nouveautés
- Ajout d'un filtre pour lister les boutons pour améliorer la recherche des boutons
- Amélioration de l'UX du dashboard Manager
- Ajout de statistique sur les soundboard publique pour les utilisateurs premium 
- Tests de traductions FR/EN

Améliorations
- Amélioration du SEO avec SERP
- Changement URL administrateur pour la sécurité
- Amélioration de la vitesse de génération de l'image docker de prod

### 0.2.1 - 2025/11
Améliorations
- Réduction du bouton pour afficher/masquer les mixers d'un bouton

Corrections
- Bugs lors de boutons pour remonter les mixers d'un soundboard public

### 0.2.0-beta.1 - 2025/11
Nouveautés
- Ajout d'analytics pour avoir des stats sur les utilisateurs (provenance et rétention)
- Ajout de fade-out court lorsque l'on stoppe une musique 
- Ajout d'un badge pour indiquer le nombre de musiques dans une playlist
- Rendre accessible le volume d'une playlist depuis les soundboards publics 
- Possibilité de choisir de sauvegarder le volume d'une playlist ou juste de le modifier pour cette partie
- Actualisation des volumes côté joueurs en cas de rechargement de la page maître 

### 0.1.0-beta.10 - 2025/10
Améliorations
- Utilisation de Redis pour le système de cache applicatif

Nouveautés
- Ajout de paramètres de customisation pour les fondus d'entrée et de sortie

Fiabilité & Confiance
- Modification de la structure pour respecter le DDD

### 0.1.0-beta.9 - 2025/10
Corrections
- Fix de l'affichage du bouton pour le réglage du son des musiques partagées

### 0.1.0-beta.8 - 2025/10
Améliorations
- Ajout de la gestion du son sur un soundboard partagé (stocké uniquement côté support via un cookie)
- Sauvegarde des durées des musiques en BDD pour gagner en performance. 

Corrections
- Fix sur les images des contenus reportables qui n'apparaissaient pas
- Ajout de logs pour corriger des bugs de production sur les pistes de musique
- tentative de correction des fadeOut en prod

Fiabilité & Confiance
- Augmentation de la couverture des tests unitaires
- Création de tests d'intégration pour les routes

### 0.1.0-beta.7 - 2025/10
Corrections
- Correction de bugs sur les délais

### 0.1.0-beta.6 - 2025/10
Améliorations
- Connexion des logs à Loki pour Grafana

### 0.1.0-beta.5 - 2025/10
Améliorations
- Amélioration du logger pour bêta-testeur
- Affichage du nom du soundboard

Nouveautés
- Ajout de Grafana pour la gestion des logs en production

### 0.1.0-beta.4 - 2025/10
Nouveautés
- Possibilité de sélectionner des boutons qui peuvent être joués par les joueurs

Améliorations
- Amélioration du visuel pour organiser les boutons d'une playlist
- Ajout de tooltip sur les mixers
- Ajout d'une mise à jour des dates de connexion avec la variable de session

Corrections
- Fix du script de déploiement qui ne récupérait pas le dernier tag. 

### 0.1.0-beta.3 - 2025/10
Nouveautés
- Ajout des préférences selon le type de support
- Ajout des sections pour les playlists pour l'organisation et la lecture des playlists

Améliorations
- Amélioration de l'esthétique des pages d'erreurs
- Amélioration du logger pour bêta-testeur

Fiabilité & Confiance
- Refactorisation pour utiliser des repositories au lieu des models

Corrections
- Correction de l'anomalie qui augmentait progressivement lorsque l'utilisateur souhaitait reporter du contenu

### 0.1.0-beta.2 - 2025/09
Corrections
- Fix du script de déploiement

### 0.1.0-beta.1 - 2025/09
Nouveautés
- Création de soundboards personnalisés (nom, couleurs, icône, public/privé)
- Organisation de plusieurs playlists par soundboard (ordre défini)
- Trois types de playlists : Ambiance continue, Effets instantanés, Musiques
- Upload de sons & musiques (ajout direct dans une playlist)
- Ajout de liens vers fichier en ligne
- Ajout de liens vers streaming (radio)
- Ajustement du volume global d’une playlist appliqué automatiquement aux sons
- Tags sur les soundboards + filtrage par tag dans l’interface
- Ajout de soundboards publics en favoris
- Mode plein écran pour se concentrer sur l’écoute / préparation
- Notifications d’information avec possibilité de masquer ce qui a été lu
- Signalement (report) d’un soundboard ou d’une playlist (interface guidée)
- Partage public d’un soundboard (lien accessible)
- Première version de session partagée en temps réel (mise à jour live précoce)
- Base des tiers utilisateurs (sans paiement)


