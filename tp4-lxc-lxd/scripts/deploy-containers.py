#!/usr/bin/env python3
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import yaml
from jinja2 import Template

ROOT = Path(__file__).resolve().parent.parent
PROFILES = {"small", "medium", "large"}
GROUPS = {"nginx": "webservers", "postgresql": "dbservers", "minio": "objectstorage"}
FIELDS = ("name", "image", "profile", "role")


def load(path):
    data = yaml.safe_load(path.read_text())
    if not isinstance(data, dict) or not isinstance(data.get("containers"), list):
        sys.exit("Erreur : la liste 'containers' est absente")
    seen = set()
    for c in data["containers"]:
        if not isinstance(c, dict) or not all(isinstance(c.get(k), str) for k in FIELDS):
            sys.exit(f"Erreur : champ manquant ou invalide : {c}")
        if not re.fullmatch(r"[a-z]([a-z0-9-]{0,61}[a-z0-9])?", c["name"]):
            sys.exit(f"Erreur : nom invalide : {c['name']}")
        if c["name"] in seen:
            sys.exit(f"Erreur : nom en double : {c['name']}")
        if c["profile"] not in PROFILES:
            sys.exit(f"Erreur : profil inconnu : {c['profile']}")
        if c["role"] not in GROUPS:
            sys.exit(f"Erreur : rôle inconnu : {c['role']}")
        seen.add(c["name"])
    return data["containers"]


def lxc(*args, **kwargs):
    return subprocess.run(["lxc", *args], check=True, text=True, **kwargs)


def instances():
    out = lxc("list", "--format=json", capture_output=True).stdout
    return {i["name"]: i for i in json.loads(out)}


def get_ip(name):
    for _ in range(30):
        network = (instances()[name].get("state") or {}).get("network") or {}
        for addr in network.get("eth0", {}).get("addresses", []):
            if addr["family"] == "inet" and addr["scope"] == "global":
                return addr["address"]
        time.sleep(2)
    sys.exit(f"Erreur : pas d'adresse IP pour {name}")


def deploy(c, user_data):
    name = c["name"]
    existing = instances().get(name)
    if existing is None:
        print(f"[{name}] création")
        lxc("init", c["image"], name, "-p", "default", "-p", c["profile"])
        lxc("config", "set", name, "cloud-init.user-data", "-", input=user_data)
        lxc("start", name)
    elif existing["status"] != "Running":
        print(f"[{name}] existe : démarrage")
        lxc("start", name)
    else:
        print(f"[{name}] existe : rien à créer")
    lxc("exec", name, "--", "cloud-init", "status", "--wait")


def main():
    containers = load(ROOT / "config/containers.yml")
    key = (Path.home() / ".ssh/bd2c_tp2.pub").read_text().strip()
    template = (ROOT / "cloud-init/templates/user-data.yml.j2").read_text()
    user_data = Template(template).render(ssh_public_key=key)

    groups = {}
    for c in containers:
        deploy(c, user_data)
        ip = get_ip(c["name"])
        groups.setdefault(GROUPS[c["role"]], {"hosts": {}})["hosts"][c["name"]] = {"ansible_host": ip}
        print(f"[{c['name']}] IP : {ip}")

    inventory = {"all": {"vars": {"ansible_user": "clouduser",
                                  "ansible_ssh_private_key_file": "~/.ssh/bd2c_tp2"},
                         "children": groups}}
    (ROOT / "inventory").mkdir(exist_ok=True)
    (ROOT / "inventory/hosts.yml").write_text(yaml.safe_dump(inventory, sort_keys=False))
    print("Inventaire écrit : inventory/hosts.yml")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--request":
        from catalog import run
        run(sys.argv[2], lxc, instances, deploy, get_ip)
    elif len(sys.argv) > 1:
        sys.exit("Usage : deploy-containers.py [--request fichier.yml]")
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(f"Erreur LXD : la commande '{' '.join(e.cmd)}' a échoué")
