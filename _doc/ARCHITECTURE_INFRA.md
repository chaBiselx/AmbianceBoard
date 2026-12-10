# Architecture — AmbianceBoard, sauvegardes et supervision

## Vue d'ensemble

```mermaid
flowchart LR
    User[Utilisateur] -->|HTTPS| Traefik

    subgraph VPS["VPS IONOS"]
        subgraph Prod["Docker Compose production"]
            Traefik["Traefik<br/>reverse proxy"]
            App["AmbianceBoard<br/>Django, WebSocket, workers"]
            Static["Caddy<br/>fichiers statiques"]
            DB[("PostgreSQL<br/>service db")]
            Media[("mediafiles<br/>production")]
            Redis[("Redis")]
            Rabbit[("RabbitMQ")]
            Labeler["Music Labeler"]
            NodeProd["Node Exporter<br/>production"]
            Graylog["Graylog"]
            Mongo[("MongoDB")]
            OpenSearch[("OpenSearch")]

            Traefik --> App
            Traefik --> Static
            Traefik --> Graylog
            App --> DB
            App --> Media
            App --> Redis
            App --> Rabbit
            App --> Labeler
            Graylog --> Mongo
            Graylog --> OpenSearch
        end
    end

    subgraph MiniPC["Mini PC — supervision et sauvegardes"]
        subgraph Dev["Docker Compose développement"]
            NodeDev["Node Exporter<br/>development"]
        end

        subgraph Monitoring["Supervision"]
            Grafana["Grafana"]
            Prom["Prometheus"]
            Cadvisor["cAdvisor local"]
            Blackbox["Blackbox Exporter"]

            Grafana -->|interroge| Prom
            Prom -->|scrape local| NodeDev
            Prom -->|scrape via WireGuard| NodeProd
            Prom -->|scrape local| Cadvisor
            Prom -->|sondes HTTP| Blackbox
        end

        Backup["Sauvegarde systemd<br/>timer quotidien à 02:30"]
    end

    Backup <-->|SSH et rsync via WireGuard| VPS
    Admin[Administrateur] -->|Accès Grafana via VPN| Grafana
    Admin -.->|Accès au VPS<br/>méthode à préciser| VPS
```
