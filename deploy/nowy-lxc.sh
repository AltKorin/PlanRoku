#!/usr/bin/env bash
# Zakłada nowy LXC z Dockerem na podanym Proxmoksie i alias SSH na tym komputerze. Uruchamia człowiek: prosi o hasło do hypervisora.
# Użycie: deploy/nowy-lxc.sh <host-proxmox> [nazwa]
set -euo pipefail
PVE="${1:?Podaj host Proxmoksa z ~/.ssh/config}"; NAZWA="${2:-planroku}"
KLUCZ="$HOME/.ssh/id_ed25519_$NAZWA"
if grep -qE "^Host ${NAZWA}-prod\$" ~/.ssh/config; then echo "Alias ${NAZWA}-prod już istnieje, przerywam."; exit 1; fi
[ -f "$KLUCZ" ] || ssh-keygen -q -t ed25519 -f "$KLUCZ" -C "${NAZWA}-deploy" -N ""
WYNIK=$(ssh "$PVE" bash -s -- "$NAZWA" "$(printf %q "$(cat "$KLUCZ.pub")")" <<'ZDALNE'
{  # klamry: bash wczytuje całość przed startem, więc pct i apt nie zjedzą reszty skryptu z wejścia
set -euo pipefail
NAZWA="$1"; PUB="$2"
if pct list | awk '{print $NF}' | grep -qx "$NAZWA"; then echo "LXC $NAZWA już istnieje" >&2; exit 1; fi
pveam update >&2
TMPL=$(pveam available --section system | awk '/debian-13-standard_.*_amd64/ {print $2}' | sort -V | tail -1)
pveam list local | grep -q "$TMPL" || pveam download local "$TMPL" >&2
VMID=$(pvesh get /cluster/nextid)
pct create "$VMID" "local:vztmpl/$TMPL" --hostname "$NAZWA" --cores 2 --memory 2048 --swap 1024 --rootfs local-lvm:12 \
  --net0 name=eth0,bridge=vmbr0,ip=dhcp --unprivileged 1 --features nesting=1,keyctl=1 --onboot 1 --start 1 >&2
sleep 8
pct exec "$VMID" -- bash -s -- "$NAZWA" "$PUB" >&2 <<'WLXC'
{
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -q; apt-get install -yq ca-certificates curl openssh-server rsync cron
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc; chmod a+r /etc/apt/keyrings/docker.asc
printf 'Types: deb\nURIs: https://download.docker.com/linux/debian\nSuites: trixie\nComponents: stable\nArchitectures: amd64\nSigned-By: /etc/apt/keyrings/docker.asc\n' > /etc/apt/sources.list.d/docker.sources
apt-get update -q; apt-get install -yq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
timedatectl set-timezone Europe/Warsaw || ln -sf /usr/share/zoneinfo/Europe/Warsaw /etc/localtime
systemctl enable --now docker ssh cron
mkdir -p "/opt/$1"; mkdir -p -m 700 /root/.ssh; printf '%s\n' "$2" >> /root/.ssh/authorized_keys; chmod 600 /root/.ssh/authorized_keys
exit 0
}
WLXC
echo "VMID=$VMID"
echo "IP=$(pct exec "$VMID" -- hostname -I | awk '{print $1}')"
echo "MAC=$(pct config "$VMID" | grep -oE 'hwaddr=[^,]+' | cut -d= -f2)"
exit 0
}
ZDALNE
)
echo "$WYNIK"
IP=$(sed -n 's/^IP=//p' <<<"$WYNIK"); [ -n "$IP" ] || { echo "Nie odczytano adresu IP."; exit 1; }
printf '\nHost %s-prod\n  HostName %s\n  User root\n  IdentityFile %s\n  IdentitiesOnly yes\n' "$NAZWA" "$IP" "$KLUCZ" >> ~/.ssh/config
ssh -o StrictHostKeyChecking=accept-new "${NAZWA}-prod" 'hostname; docker info --format "Docker: {{.Driver}}"'
echo "Gotowe. Zarezerwuj ten adres IP dla podanego MAC na routerze."
