## —— Gestion  ————————————————————————————————————————————————————————————————
init:
	@# Help: Initialiser les ressources de l'application
	@if [ ! -f ".env" ]; then \
		@cp .env.dev.sample .env; \
	fi

init-prod:
	@# Help: Initialiser les ressources de l'application en mode production
	@if [ ! -f ".env" ]; then \
		@cp .env.prod.sample .env; \
	fi
	@if [ ! -f "nginx/cert.pem" ] || [ ! -f "nginx/key.pem" ]; then \
		echo "[ERREUR] Certificat SSL manquant : nginx/cert.pem ou nginx/key.pem"; \
		echo "Générez un certificat SSL avant de lancer la production (voir documentation)"; \
		exit 1; \
	else \
		echo "[OK] Certificats SSL trouvés."; \
	fi

## —— Docker  ————————————————————————————————————————————————————————————————
restart: down up
	@# Help: Redémarrer les ressources de l'application

build:
	@# Help: Construire les ressources de l'application
	@FRONT_UID=$$(id -u) FRONT_GID=$$(id -g) docker compose build --no-cache

build-prod:
	@# Help: Construire les ressources de l'application en mode production
	@cd app && ./build-prod.sh

up: clear-old-containers
	@# Help: Demarrer les ressources de l'application
	@FRONT_UID=$$(id -u) FRONT_GID=$$(id -g) docker compose up -d
	@FRONT_UID=$$(id -u) FRONT_GID=$$(id -g) docker compose logs -f back front db cronjob celery celery-music-labeler

log:
	@# Help: Afficher les logs des conteneurs Docker
	@docker compose logs -f back cronjob celery celery-music-labeler music-labeler

log-all:
	@# Help: Afficher les logs de tous les conteneurs Docker
	@docker compose logs -f

clear-old-containers:
	@# Help: Supprimer les anciens conteneurs Docker (garde le cache/images des 7 derniers jours)
	@docker system prune -a -f --filter "until=168h"
	@docker volume prune -f
	@docker builder prune -a -f --filter "until=168h"

down:
	@# Help: Arrêter les ressources de l'application
	@docker compose down

enter:
	@# Help: Entrer dans un conteneur Docker (usage: make enter nom_du_service [I=1])
	@if [ -z "$(word 2,$(MAKECMDGOALS))" ]; then \
		echo "Erreur: Vous devez spécifier un service. Usage: make enter nom_du_service [I=1]"; \
		exit 1; \
	fi
	@I=$${I:-1}; \
	SERVICE="$(word 2,$(MAKECMDGOALS))"; \
	CONTAINER_NAME="ambianceboard-$$SERVICE-$$I"; \
	echo "Connexion au conteneur $$CONTAINER_NAME..."; \
	docker exec -it $$CONTAINER_NAME sh

images-size:
	@# Help: Afficher le poids des images Docker du projet (trié par nom)
	@echo "Poids des images Docker du projet :"
	@docker compose config --images | xargs -I{} docker image inspect {} --format '{{.RepoTags}} {{.Id}}' 2>/dev/null | \
		awk '{id=$$NF; tags=$$0; sub(/ [^ ]+$$/, "", tags); print tags, id}' | \
		while read tags id; do \
			docker image ls --no-trunc --format "{{.Repository}}:{{.Tag}}\t{{.Size}}\t{{.ID}}" | \
			grep "$$id" | awk -v t="$$tags" '{printf "%-50s %s\n", t, $$2}'; \
		done | sort
	@echo "---"
	@echo "Total des images :"
	@docker compose config --images | xargs docker image inspect --format '{{.Size}}' 2>/dev/null | \
		awk '{sum+=$$1} END {printf "%.2f MB\n", sum/1024/1024}'

## —— MISE À JOUR  ————————————————————————————————————————————————————————————————
UPDATE_DEP_FORCE := $(filter --force,$(MAKECMDGOALS))

ifneq ($(UPDATE_DEP_FORCE),)
ifeq ($(filter update-dep,$(MAKECMDGOALS)),)
$(error --force doit être utilisé avec update-dep : make update-dep -- --force)
endif
endif

ifeq ($(UPDATE_DEP_FORCE),)
UPDATE_DEP_BACK_AGE_PREFIX = /opt/pdm-venv/bin/pdm config strategy.exclude-newer 3d &&
UPDATE_DEP_LABELER_AGE_PREFIX = /opt/venv/bin/pdm config strategy.exclude-newer 3d &&
UPDATE_DEP_NPM_AGE_ARG = --before=$$(date -u -d -3days +%Y-%m-%dT%H:%M:%SZ)
else
UPDATE_DEP_BACK_AGE_PREFIX =
UPDATE_DEP_LABELER_AGE_PREFIX =
UPDATE_DEP_NPM_AGE_ARG =
endif

.PHONY: update-dep --force
update-dep:
	@# Help: Mettre à jour les dépendances (3 jours minimum ; ignorer avec make update-dep -- --force)
	@echo "$(GREEN)Mise à jour des dépendances Python du backend...$(NC)"
	@docker compose run --rm --no-deps --entrypoint sh back -c '$(UPDATE_DEP_BACK_AGE_PREFIX) exec /opt/pdm-venv/bin/pdm update -d --update-all --unconstrained --no-sync'
	@echo "$(GREEN)Mise à jour des dépendances Python du music-labeler...$(NC)"
	@docker compose run --rm --no-deps --entrypoint sh music-labeler -c '$(UPDATE_DEP_LABELER_AGE_PREFIX) exec /opt/venv/bin/pdm update -d --update-all --unconstrained --no-sync'
	@echo "$(GREEN)Mise à jour des dépendances npm du frontend...$(NC)"
	@docker compose run --rm --no-deps --entrypoint sh front -c 'exec npm update --package-lock-only $(UPDATE_DEP_NPM_AGE_ARG)'
	@echo "$(GREEN)Dépendances et fichiers de verrouillage mis à jour.$(NC)"
	make restart

--force:
	@:


## —— DEBUG  ————————————————————————————————————————————————————————————————
debug-fix-front-perms:
	@# Help: Réparer les permissions du frontend (node_modules) pour l'utilisateur node
	@echo "Réparation des permissions frontend..."
	@docker compose exec -u root front sh -lc 'chown -R node:node /app 2>/dev/null || true'
	@docker compose exec front sh -lc 'id && ls -ld /app /app/node_modules 2>/dev/null || true'
