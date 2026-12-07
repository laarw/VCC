#!/bin/bash
set -e

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGES_DIR="/var/lib/libvirt/images"
BASE_IMAGE="$IMAGES_DIR/base-cloud.qcow2"

if [ "$EUID" -ne 0 ]; then
  echo "Veuillez lancer avec sudo : sudo ./scripts/deploy.sh"
  exit 1
fi

echo "=== Déploiement KVM Automatisé ==="

deploy_vm() {
    VM_NAME=$1
    PROFILE=$2
    MEMORY=$3
    VCPUS=$4
    
    # --- AJOUT DE LA SÉCURITÉ ---
    if sudo virsh dominfo "$VM_NAME" >/dev/null 2>&1; then
        echo "--> La VM $VM_NAME existe déjà, on passe."
        return
    fi
    # ----------------------------

    VM_DIR="$BASE_DIR/output/vm_$PROFILE"
    ISO_PATH="$VM_DIR/seed-$VM_NAME.iso"
    
    echo "--> Préparation de $VM_NAME..."
    cd "$VM_DIR"
    genisoimage -output "seed-$VM_NAME.iso" -volid cidata -joliet -rock user-data meta-data
    sudo cp "seed-$VM_NAME.iso" "$IMAGES_DIR/"
    sudo cp "$BASE_IMAGE" "$IMAGES_DIR/$VM_NAME.qcow2"

    echo "--> Lancement de $VM_NAME..."
    sudo virt-install --connect qemu:///system \
      --name "$VM_NAME" --memory "$MEMORY" --vcpus "$VCPUS" \
      --disk path="$IMAGES_DIR/$VM_NAME.qcow2",format=qcow2,bus=virtio \
      --disk path="$IMAGES_DIR/seed-$VM_NAME.iso",device=cdrom \
      --network network=default,model=virtio \
      --import --os-variant ubuntu24.04 --graphics none --noautoconsole
}
# Lancer les déploiements
deploy_vm "bd2c-web" "web" 2048 2
deploy_vm "bd2c-db" "database" 3072 2
deploy_vm "bd2c-admin" "admin" 2048 2

echo "=== Déploiement terminé ==="
