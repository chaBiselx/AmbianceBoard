# Architecture et analyse d'AmbianceBoard

Etat observe le 2026-10-04. Cette documentation decrit le code existant,
pas une architecture cible. Les sources restent la reference en cas d'ecart.

## Vue d'ensemble

L'application permet d'organiser et de jouer des boutons audio, de publier des
soundboards et de partager une session de lecture. Le depot est un monorepo :

| Zone | Role | Point d'entree |
| --- | --- | --- |
| `app/` | Backend Django, HTTP, persistance, temps reel | [manage.py](../app/manage.py) |
| `frontend/` | Interactions TypeScript, audio, styles, bundles Vite | [package.json](../frontend/package.json) |
| `music-labeler/` | API FastAPI de classification audio | [main.py](../music-labeler/main.py) |
| `makeFileFolder/` | Commandes de developpement et tests | [Makefile](../Makefile) |
| `_procedure/` | Procedures d'exploitation | [Deploiement](../_procedure/DEPLOY-PROD.MD) |

## Backend : couches et dependances reelles

| Repertoire | Responsabilite actuelle |
| --- | --- |
| [interface](../app/main/interface/) | Controleurs/vues, formulaires et templates Django |
| [domain](../app/main/domain/) | Services metier, DTO, enums, exceptions, strategies et crons |
| [application](../app/main/application/) | Notamment integration d'authentification et adaptateurs de compte |
| [architecture](../app/main/architecture/) | Persistance ORM, repositories, migrations et integrations techniques |
| [parameters](../app/parameters/) | Configuration Django, URLs, ASGI et routage temps reel |
| [TNR](../app/main/TNR/) | Tests unitaires, integration et fixtures |

```mermaid
flowchart LR
    HTTP[Requete HTTP] --> UI[Controleur Django]
    UI --> S[Service metier]
    S --> R[Repository]
    R --> ORM[Modeles ORM Django]
    ORM --> DB[(PostgreSQL)]
    UI --> T[Template Django]
    T --> JS[Modules TypeScript]
```

Un flux concret est l'affichage d'un soundboard :
`showSoundboardViews.py::soundboard_show` appelle `SoundBoardService` et
`SharedSoundboardService`, qui s'appuient sur les repositories et modeles.
La duplication d'une playlist passe notamment par `PlaylistDuplicationService`
pour les verifications de copiabilite, l'historique et la copie transactionnelle.

Cette organisation est inspiree de l'architecture hexagonale, mais n'est pas
une separation stricte des dependances : des services du domaine recoivent une
`HttpRequest`, utilisent Django et creent leurs repositories directement.
La couche `application` ne porte pas uniformement tous les cas d'usage.
Il ne faut donc pas deduire les dependances a partir du seul nom des dossiers.

## Modele metier

- **User** : identite, droits, tiers et quotas.
- **SoundBoard** : espace sonore d'un proprietaire, public/prive, avec
  personnalisation et tags.
- **SoundboardSection** : organisation des boutons dans un soundboard.
- **SoundboardPlaylist** : association d'une playlist a une section, avec
  ordre, raccourci et activation par les joueurs.
- **Playlist** : bouton/collection audio de type effet instantane, ambiance
  ou musique ; volume, delais, fondus et regles de copie.
- **Music / LinkMusic** : pistes issues d'un fichier ou d'un lien externe.

Les relations ont evolue vers les sections. Verifier les
[modeles actuels](../app/main/architecture/persistence/models/) avant de
modifier une requete : ne pas supposer une ancienne association directe
SoundBoard/Playlist. Toute evolution persistante demande une migration et
des tests d'integration adaptes.

## Frontend et temps reel

Les notifications generales actives sont fournies par le
[context processor](../app/main/architecture/contextProcessors/general_information_processor.py)
au [template des notifications](../app/main/interface/ui/templates/Html/partial/structure/utils/message.html),
sans ajout au stockage des messages Django. Les rendus de fragments AJAX ne
les accumulent donc pas pour la navigation suivante. Les messages ponctuels
continuent d'utiliser le stockage Django ; les UUID et liens de fermeture des
notifications generales conservent leur contrat frontend.

Les pages sont rendues par Django puis enrichies par des points d'entree
TypeScript. Ce n'est pas une SPA React. Les entrees et le build sont definis
dans [vite.config.ts](../frontend/vite.config.ts) ; les composants reutilisables
se trouvent dans [src/modules](../frontend/src/modules/) et les styles dans
[scss](../frontend/scss/).

Le moteur audio utilise notamment des adaptateurs et strategies de fondus.
Les interactions locales, l'etat de lecture et les messages de session
partagee doivent conserver des contrats compatibles entre maitre et joueurs.
Le temps reel repose sur Django Channels, Daphne et Redis ; son routage est
defini dans [routing.py](../app/parameters/routing.py).

En mode edition prive, les playlists communautaires proposent une liste de
pistes repliee par defaut. `SoundboardEditMode` initialise un groupe local de
`PlayerCustom` : chargement au clic, un seul son de preecoute a la fois, sans
fondu ni message WebSocket et sans modifier le mix du soundboard. Le repli,
le changement d'onglet, de filtre ou de page, la copie et la fermeture arretent
la preecoute ; les lecteurs sont detruits avant remplacement du contenu.
La route `soundboardEditModeCommunityTrackStream` exige une session authentifiee,
le droit sur le soundboard cible et une piste appartenant a une playlist
copiable non bannie. Elle reutilise le streaming des fichiers et liens
existants, sans exposer leur URL directe dans le template. Cette protection
ne rend pas prives les liens externes deja publics et ne modifie pas les
autres routes audio.

Les traductions Django sont conservees dans [locale](../app/locale/).
Preserver le mecanisme de traduction existant, y compris pour les templates,
messages et textes utilises par le frontend ; ne pas introduire un second
systeme i18n sans besoin explicite.

La page publique `/changelog` affiche le fichier `TAGS.md` de la branche
`master` sur GitHub. Son service limite la taille et la duree de telechargement,
convertit le Markdown, nettoie le HTML et met le resultat en cache une heure.
En cas d'indisponibilite de la source, la page retourne une erreur 503.

La visite guidee est initialisee par
[OnboardingManager](../frontend/src/modules/OnboardingManager.ts) dans le point
d'entree global. L'attribut `data-user-authenticated` du
[template commun](../app/main/interface/ui/templates/Html/partial/structure/base.html)
est rendu depuis `request.user.is_authenticated` ; les noms des etapes ne
permettent pas de deduire l'authentification. Cet indicateur frontend ne
remplace pas les controles d'autorisation backend.

[OnboardingInvitation](../frontend/src/modules/General/OnboardingInvitation.ts)
propose aux visiteurs anonymes une notification d'action apres le delai defini
par le gestionnaire (actuellement 30 secondes). Le temps ecoule est cumule
entre les pages chargeant le point d'entree global. La cle
`ambiance_onboarding_invitation` de `sessionStorage` conserve l'horodatage initial
et distingue une proposition affichee (`prompted`) d'une proposition traitee
(`dismissed`), independamment de l'etat Shepherd. Une notification en attente
reapparait apres rechargement ou navigation, sans recommencer le delai. Seules
sa fermeture explicite ou une visite lancee/acceptee/reprise empechent son
retour dans cette session d'onglet. Le delai mesure
le temps ecoule, pas l'inactivite ; le navigateur peut differer le timer dans
un onglet masque. Sans acces au stockage, le delai fonctionne localement,
mais l'unicite entre pages ne peut pas etre garantie.

L'action de la notification et le bouton `start-onboarding-btn` appellent le
meme lancement de visite. Aucun utilisateur ne demarre automatiquement une
visite inachevee depuis l'etat local. La seule reprise automatique consomme
le marqueur `ambiance_shepherd_session` si `inProgress` vaut `true`, si
`redirectPath` correspond a la page courante et si `currentStep` designe une
etape existante. Shepherd enregistre la destination lors d'une redirection ;
un simple demarrage enregistre une destination nulle et ne permet donc pas
de reprise au rechargement. Le marqueur est consomme une seule fois et efface
a la fin de la visite ou lors d'une annulation. Aucune
invitation n'est affichee si le contexte API est indisponible/invalide, si la
fonctionnalite est desactivee ou si la visite n'est pas utilisable. Les textes
FR/EN de cette notification utilisent le module frontend
[Translation](../frontend/src/modules/Util/Translation.ts).

## Labellisation et infrastructure

Le [service music-labeler](../music-labeler/) expose une API FastAPI de
classification audio basee sur CLAP. Le backend lui transmet les pistes via
une integration HTTP ; des traitements asynchrones et crons participent a
l'orchestration. Les workers Celery sont des services Compose independants :
`celery` traite les files par defaut et `celery-music-labeler` traite la file
de labellisation sequentiellement par defaut. Leur politique
`restart: unless-stopped` permet a Docker de relancer un worker dont le
processus s'arrete, sans redemarrer le backend. Les migrations restent gerees
par le backend ; les workers les ignorent au demarrage. Distinguer transport
HTTP, preparation audio et inference. Les tests doivent isoler les integrations
lourdes lorsque le comportement verifie ne necessite pas un modele reel.
Le demarrage (worker pret) et l'arret gracieux sont egalement journalises via
le logger applicatif sous le logger `celery`, avec le nom du worker pour
faciliter la recherche dans Graylog. Un arret brutal peut ne pas emettre
l'evenement d'arret ; le demarrage suivant signale alors la reprise.

[docker-compose.yml](../docker-compose.yml) et
[docker-compose.prod.yml](../docker-compose.prod.yml) definissent les services
d'execution locaux et de production : backend, frontend, service WebSocket,
PostgreSQL, Redis, RabbitMQ, workers Celery, labeler, proxy et services
auxiliaires. Le nom du service ne suffit pas a identifier son executable :
consulter sa commande et sa configuration. Les medias, donnees persistantes et
sorties de build ne sont pas du code source.

## Analyse et principes d'evolution

Les separations controleurs/services/repositories, les strategies audio et les
tests par service offrent des points d'appui pour des changements localises.
Les zones de vigilance sont le couplage Django du domaine, l'instanciation
directe de dependances et la compatibilite des relations metier et messages
temps reel. Ce constat est une analyse structurelle, pas un audit exhaustif
de qualite, de securite ou de performance.

Appliquer SRP aux nouvelles modifications : ne pas melanger rendu HTTP,
regles metier, acces aux donnees et integrations externes dans une meme
responsabilite. Extraire seulement quand la separation est utile et testable.
Appliquer SOLID lorsque les variantes et contrats existent deja : reutiliser
les strategies, garder des interfaces petites et injecter les dependances
remplacables. Ne pas imposer de nouveaux use cases, interfaces ou conteneurs
d'injection a tout le depot pour obtenir une architecture ideale.

Voir [les consignes des agents](../AGENTS.md) et [la strategie de tests](TESTS.md).