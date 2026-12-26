#!/usr/bin/env bash
# Usage : ./create-container.sh NOM [IMAGE]
set -euo pipefail
NAME="${1:?Usage: $0 NOM [IMAGE]}"
IMAGE="${2:-ubuntu:24.04}"

if ! lxc info "$NAME" >/dev/null 2>&1; then
    lxc launch "$IMAGE" "$NAME"
elif [ "$(lxc list "^${NAME}$" -c s --format csv)" != "RUNNING" ]; then
    lxc start "$NAME"
else
    echo "$NAME existe déjà et tourne."
fi
lxc list "^${NAME}$"
