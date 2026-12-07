# TP Cloud-Init KVM

Ce projet automatise le déploiement de VM KVM avec Cloud-Init.

## Structure
- `inventory/` : Définition des VM (RAM, CPU, hostname)
- `profiles/` : Rôles des VM (paquets, services)
- `templates/` : Modèles Jinja2
- `scripts/` : Scripts de génération et déploiement

## Utilisation
1. `python3 scripts/generate.py`
2. `sudo ./scripts/deploy.sh`
