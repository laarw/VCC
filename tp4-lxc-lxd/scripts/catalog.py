import json
import re
import subprocess
import sys
from pathlib import Path

import yaml
from jinja2 import Template

ROOT = Path(__file__).resolve().parent.parent
PROFILES = {"small", "medium", "large"}
IMAGES = {"ubuntu:24.04", "bd2c-ubuntu"}


def validate(req, products):
    fields = ("product", "name", "profile", "image")
    if not isinstance(req, dict) or not all(isinstance(req.get(k), str) for k in fields):
        raise ValueError("champs obligatoires : product, name, profile, image")
    if req["product"] not in products:
        raise ValueError(f"produit inconnu : {req['product']}")
    if not re.fullmatch(r"[a-z]([a-z0-9-]{0,50}[a-z0-9])?", req["name"]):
        raise ValueError("nom invalide")
    if req["profile"] not in PROFILES:
        raise ValueError(f"profil inconnu : {req['profile']}")
    if req["image"] not in IMAGES:
        raise ValueError(f"image non autorisée : {req['image']}")
    return req


def run(path, lxc, instances, deploy, get_ip):
    result = {"status": "ECHEC"}
    try:
        products = yaml.safe_load((ROOT / "config/products.yml").read_text())["products"]
        req = validate(yaml.safe_load(Path(path).read_text()), products)
        name, product = req["name"], req["product"]
        result.update(name=name, product=product)

        existing = instances().get(name)
        if existing and existing["config"].get("user.product") != product:
            raise ValueError("ce nom est déjà utilisé par une autre instance")

        key = (Path.home() / ".ssh/bd2c_tp2.pub").read_text().strip()
        template = (ROOT / "cloud-init/templates/user-data.yml.j2").read_text()
        try:
            deploy(req, Template(template).render(ssh_public_key=key))
        finally:
            if existing is None and name in instances():
                lxc("config", "set", name, f"user.product={product}")

        mount = products[product].get("volume_path")
        if mount:
            volume = f"{name}-data"
            found = subprocess.run(["lxc", "storage", "volume", "show", "default", volume],
                                   capture_output=True).returncode == 0
            if not found:
                lxc("storage", "volume", "create", "default", volume)
            if volume not in instances()[name]["expanded_devices"]:
                lxc("storage", "volume", "attach", "default", volume, name, mount)

        ip = get_ip(name)
        host = {"ansible_host": ip, "ansible_user": "clouduser",
                "ansible_ssh_private_key_file": "~/.ssh/bd2c_tp2"}
        inventory = {"all": {"children": {products[product]["group"]: {"hosts": {name: host}}}}}
        inv_path = ROOT / f"inventory/request-{name}.yml"
        inv_path.write_text(yaml.safe_dump(inventory))

        subprocess.run(["ansible-playbook", "-i", str(inv_path), "ansible/site.yml",
                        "tests/test-services.yml", "--ask-vault-pass"], check=True, cwd=ROOT)
        result.update(status="OK", ip=ip)
    except subprocess.CalledProcessError as e:
        result["error"] = f"échec de la commande {e.cmd[0]}"
    except (ValueError, OSError, yaml.YAMLError, SystemExit) as e:
        result["error"] = str(e)
    print(json.dumps(result, ensure_ascii=False))
    sys.exit(0 if result["status"] == "OK" else 1)
