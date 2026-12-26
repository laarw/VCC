# TP4 : catalogue de conteneurs LXD (FSACCloud)

## Prérequis
Ubuntu avec LXD, Ansible, python3-venv, clé ~/.ssh/bd2c_tp2, mot de passe Vault.
Hors Git, dans tp3-ansible/roles/minio/files : minio, mc et minio.license.

## Installation
    sudo lxd init --preseed < lxd-preseed.yml
    for p in small medium large; do lxc profile create $p; lxc profile edit $p < profiles/$p.yml; done
    ./scripts/create-image.sh
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt

## Utilisation
    python scripts/deploy-containers.py                  # config/containers.yml
    python scripts/deploy-containers.py --request config/request-nginx.yml

Produits : ubuntu, nginx, postgresql, minio. Résultat en JSON, code 1 si échec.
Limite : Rocky Linux (extension) n'est pas proposé.
