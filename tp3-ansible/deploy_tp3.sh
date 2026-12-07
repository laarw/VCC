#!/bin/bash

PUB_KEY=$(cat /home/laaaj/.ssh/bd2c_tp2.pub)

for VM in "web01" "db01" "s301"; do
  NAME=$VM
  
  mkdir -p /tmp/$NAME
  
  # user-data
  cat > /tmp/$NAME/user-data <<EOF
#cloud-config
hostname: $NAME
manage_etc_hosts: true
users:
  - default
  - name: clouduser
    shell: /bin/bash
    groups: [sudo]
    sudo: "ALL=(ALL) NOPASSWD:ALL"
    lock_passwd: true
    ssh_authorized_keys:
      - $PUB_KEY
ssh_pwauth: false
package_update: true
packages:
  - python3
EOF

  # meta-data
  cat > /tmp/$NAME/meta-data <<EOF
instance-id: iid-$NAME
local-hostname: $NAME
EOF

  # network-config (LE CORRECTIF EST ICI)
  cat > /tmp/$NAME/network-config <<EOF
version: 2
ethernets:
  enp1s0:
    dhcp4: true
EOF
  
  # Créer l'ISO en incluant network-config
  genisoimage -output /tmp/$NAME/seed.iso -volid cidata -joliet -rock /tmp/$NAME/user-data /tmp/$NAME/meta-data /tmp/$NAME/network-config > /dev/null 2>&1
  
  sudo cp /tmp/$NAME/seed.iso /var/lib/libvirt/images/seed-$NAME.iso
  sudo cp /var/lib/libvirt/images/base-cloud.qcow2 /var/lib/libvirt/images/$NAME.qcow2
  
  sudo virt-install --connect qemu:///system \
    --name $NAME --memory 2048 --vcpus 2 \
    --disk path=/var/lib/libvirt/images/$NAME.qcow2,format=qcow2,bus=virtio \
    --disk path=/var/lib/libvirt/images/seed-$NAME.iso,device=cdrom \
    --network network=default,model=virtio \
    --import --os-variant ubuntu24.04 --graphics none --noautoconsole > /dev/null 2>&1
done

echo "Déploiement terminé !"
