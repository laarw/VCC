#!/usr/bin/env bash
set -euo pipefail
lxc launch ubuntu:24.04 ct-template
lxc exec ct-template -- cloud-init status --wait || true
lxc exec ct-template -- sh -c 'apt-get update && apt-get install -y python3 openssh-server curl git'
lxc exec ct-template -- sh -c '
  apt-get clean
  rm -f /etc/ssh/ssh_host_* /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys
  rm -f /root/.bash_history /home/*/.bash_history
  cloud-init clean --logs
  truncate -s 0 /etc/machine-id'
lxc stop ct-template
lxc publish ct-template --alias bd2c-ubuntu
