import yaml
from jinja2 import Environment, FileSystemLoader
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INVENTORY_FILE = BASE_DIR / 'inventory' / 'vms.yaml'
PROFILES_DIR = BASE_DIR / 'profiles'
TEMPLATES_DIR = BASE_DIR / 'templates'
OUTPUT_DIR = BASE_DIR / 'output'

def main():
    with open(INVENTORY_FILE, 'r') as f:
        inventory = yaml.safe_load(f)

    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR), trim_blocks=True, lstrip_blocks=True)
    ssh_key_path = Path.home() / '.ssh' / 'bd2c_tp2.pub'
    ssh_public_key = ssh_key_path.read_text().strip()

    for vm in inventory['vms']:
        profile_name = vm['profile']
        with open(PROFILES_DIR / f"{profile_name}.yaml", 'r') as f:
            profile = yaml.safe_load(f)
            
        vm_output_dir = OUTPUT_DIR / f"vm_{profile_name}"
        vm_output_dir.mkdir(parents=True, exist_ok=True)
        
        context = {**vm, **profile, 'ssh_public_key': ssh_public_key}
        
        # Génération user-data
        template_ud = env.get_template('user-data.j2')
        (vm_output_dir / 'user-data').write_text(template_ud.render(context))
        
        # Génération meta-data
        template_md = env.get_template('meta-data.j2')
        (vm_output_dir / 'meta-data').write_text(template_md.render(context))
        
        print(f"[OK] Fichiers générés pour {vm['name']} dans {vm_output_dir}")

if __name__ == "__main__":
    main()



