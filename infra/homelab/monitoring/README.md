# Monitoring Ubuntu avec Grafana, Prometheus, Node Exporter et cAdvisor

Cette pile de supervision est indépendante des compose applicatifs. Prometheus et cAdvisor utilisent le réseau hôte pour scruter les métriques locales. Grafana écoute sur l'adresse WireGuard indiquée dans `.env` ; un proxy écoute sur l'adresse LAN et transmet les requêtes à Grafana.

Les services `node-exporter` sont définis uniquement dans les compose applicatifs
à la racine : le compose dev expose le port sur `127.0.0.1`, et le compose prod
sur l'adresse WireGuard du VPS. Prometheus scrute ces deux services. La règle
CPU Grafana ne cible que la production; cAdvisor reste local au mini-PC.

## 1. Prérequis et vérifications

- Docker Engine et Docker Compose plugin v2.23.1 ou plus récent (pour les configurations interpolées).
- WireGuard actif sur l'hôte.
- Vérifier l'adresse WireGuard : `ip -4 addr show dev wg0`
- Vérifier que le port ${GRAFANA_PORT} est libre sur les IP WireGuard et LAN, ainsi que les ports ${CADVISOR_PORT}, ${PROMETHEUS_PORT} et ${NODE_EXPORTER_PORT}.
- Le subnet / l'adresse WireGuard doivent être joignables depuis le client VPN.

Si ton interface WireGuard ne s'appelle pas `wg0`, ce n'est pas bloquant : seule l'adresse IPv4 réelle doit être mise dans `.env`.

## 2. Installation

Copier ce dossier sur le serveur, puis :

```bash
cd grafana-ubuntu-monitoring
cp .env.example .env
nano .env
```

Remplacer `WG_IP` par l'IPv4 WireGuard du serveur, `GRAFANA_LAN_IP` par son IPv4 LAN et définir un mot de passe Grafana long et unique. Les deux adresses doivent être présentes sur le serveur et distinctes.

Configurer `HEALTHCHECK_URLS` dans `.env` avec une ou plusieurs URL HTTP(S), séparées par des virgules :

```dotenv
HEALTHCHECK_URLS=https://ambianceboard.com/healthcheck,https://example.com/healthcheck
```

Sur le mini-PC qui héberge le compose dev, démarrer également son node-exporter :

```bash
cd /chemin/vers/AmbianceBoard
docker compose up -d node-exporter
```

Le service de développement écoute par défaut uniquement sur `127.0.0.1:9100`.

Définir `PROD_NODE_EXPORTER_TARGET` sur l'IP WireGuard du VPS et le port
publié par son node-exporter, par exemple `10.10.10.1:9100`.

Définir `PROD_CADVISOR_TARGET` sur l'IP WireGuard du VPS et le port publié par
son cAdvisor, par exemple `10.10.10.1:8080`.

Dans le `.env` utilisé par `docker-compose.prod.yml`, définir
`NODE_EXPORTER_BIND_IP` avec l'IP WireGuard du VPS. Le port 9100 de l'hôte est
ainsi exposé uniquement sur WireGuard, pas sur les interfaces publiques.
Définir aussi `CADVISOR_BIND_IP` pour exposer le port 8080 uniquement sur
WireGuard.
Déployer le compose de production avec cette configuration, puis vérifier
depuis le mini-PC que `http://<PROD_NODE_EXPORTER_TARGET>/metrics` est joignable.

Docker Compose injecte les variables du `.env` dans les configurations Prometheus et Grafana. Après modification du `.env`, relance `docker compose up -d` pour appliquer les changements.

Configurer `ALERT_EMAIL` et les paramètres SMTP dans `.env` pour les alertes.
`SMTP_HOST` doit inclure le port, par exemple `smtp.gmail.com:587`.
Le point de contact envoie les alertes par email et Discord : définir aussi
`DISCORD_WEBHOOK_URL` dans `.env`. Les règles Grafana surveillent l'occupation
de la partition racine (`/`) : alerte au-dessus de 80 % en `production` et de
90 % en `development`, si le seuil est dépassé pendant une minute. Elles
s'appuient sur les labels d'environnement des cibles Node Exporter.

Pour un volume Grafana existant, renseigner dans `GRAFANA_PROMETHEUS_UID` l'UID
de la source Prometheus déjà créée, plutôt que la valeur `prometheus` utilisée
pour une nouvelle installation. Cet UID est visible dans Grafana, dans les
paramètres de la source de données. Si Grafana ne démarre pas, le retrouver
sans modifier sa base SQLite :

```bash
VOLUME=$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/var/lib/grafana"}}{{.Name}}{{end}}{{end}}' monitoring-grafana)
DB="$(docker volume inspect -f '{{.Mountpoint}}' "$VOLUME")/grafana.db"
sudo -A python3 -c 'import sqlite3,sys; c=sqlite3.connect("file:" + sys.argv[1] + "?mode=ro", uri=True); print("\n".join(row[0] for row in c.execute("SELECT uid FROM data_source WHERE name = ? AND org_id = 1", ("Prometheus",))))' "$DB"
```

Si aucune source n'existe encore, conserver `GRAFANA_PROMETHEUS_UID=prometheus`.
Ne pas supprimer le volume pour contourner cette vérification.

## 3. Démarrer la stack

```bash
docker compose config --quiet
docker compose pull
docker compose up -d
docker compose ps
```

Ouvrir depuis un appareil connecté au VPN :

`http://ADRESSE_WIREGUARD_DU_SERVEUR:${GRAFANA_PORT}`

Ou depuis le réseau local : `http://ADRESSE_LAN_DU_SERVEUR:${GRAFANA_PORT}`.

Identifiant : `admin`; mot de passe : celui défini dans `.env`.

## 4. Vérifications

Sur le mini-PC de développement :

```bash
curl -fsS http://127.0.0.1:${PROMETHEUS_PORT}/-/ready
curl -fsS http://127.0.0.1:${NODE_EXPORTER_PORT}/metrics | grep node_memory_MemAvailable_bytes
curl -fsS http://127.0.0.1:${CADVISOR_PORT}/metrics | grep container_memory_working_set_bytes | head
```

Dans Prometheus, vérifier `http://127.0.0.1:${PROMETHEUS_PORT}/targets` : les
jobs `node-development`, `node-production` et `cadvisor` doivent être UP.
Le dashboard permet de filtrer `development` ou `production`. Les panneaux
cAdvisor n'ont des données que pour `development`.

Pour valider les fichiers Compose sans afficher leurs variables interpolées,
exécuter depuis la racine du dépôt :

```bash
docker compose -f docker-compose.prod.yml config --quiet
docker compose -f docker-compose.yml config --quiet
docker compose -f infra/homelab/monitoring/docker-compose.yml config --quiet
```

## 5. Dashboards

Deux dashboards sont provisionnés dans le dossier `Serveur` :

- `AmbianceBoard - Supervision Dev` : ressources de l'hôte et conteneurs du
  compose de développement.
- `AmbianceBoard - Supervision Production` : ressources du VPS et
  conteneurs du compose de production.

## 6. Sécurité et exploitation

- Grafana est lié à l'IP WireGuard et le proxy à l'IP LAN. Ne remplace pas ces adresses par `0.0.0.0`. L'écoute sur l'IP LAN ne filtre pas l'origine des clients : limite le port Grafana au réseau autorisé dans le pare-feu.
- Prometheus, cAdvisor et le Node Exporter de développement sont liés à
  `127.0.0.1`. Le Node Exporter de production est publié uniquement sur l'IP
  WireGuard du VPS.
- cAdvisor fonctionne avec `privileged: true` et des montages hôte en lecture seule : c'est un composant sensible, à conserver à jour.
- Le répertoire `.env` contient le mot de passe : protège-le (`chmod 600 .env`) et ne le committe pas dans Git.
- La rétention Prometheus est de 30 jours avec une limite supplémentaire de 8 Go. Ajuste cette limite si ton volume de métriques le nécessite.
- Sauvegarder les volumes `prometheus-data` et `grafana-data`.
- Les tags `latest` facilitent le premier déploiement mais ne garantissent pas des mises à jour reproductibles. Après validation, épingle les versions d'images et planifie leurs mises à jour.

## 7. Commandes utiles

```bash
docker compose logs -f
docker compose restart
docker compose down                 # conserve les volumes
docker compose down -v              # SUPPRIME les données persistantes
```

Ne lance pas `docker compose down -v` sauf si tu veux réellement effacer l'historique Prometheus et la configuration Grafana.


pour recharger le provisionning des alertes. la commande va demander le MDP Admin
```bash
curl --fail -X POST --user admin http://192.168.1.14:3002/api/admin/provisioning/alerting/reload
```
