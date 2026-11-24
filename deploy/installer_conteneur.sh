#!/usr/bin/env bash
set -euo pipefail

DEPOT="${DEPOT:-git@github.com:MatheoCASSY/WhosDatPokemon.git}"
UTILISATEUR=whosdatpokemon
RACINE=/opt/whosdatpokemon
CLE="$RACINE/.ssh/id_ed25519"

if [ "$(id -u)" -ne 0 ]; then
    echo "À lancer en root dans le conteneur." >&2
    exit 1
fi

apt-get update -qq
apt-get install -y -qq --no-install-recommends python3 python3-venv git openssh-client curl ca-certificates

if ! command -v cloudflared >/dev/null; then
    install -d -m 0755 /usr/share/keyrings
    curl -fsSL https://pkg.cloudflare.com/cloudflare-main.gpg -o /usr/share/keyrings/cloudflare-main.gpg
    echo "deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main" \
        > /etc/apt/sources.list.d/cloudflared.list
    apt-get update -qq
    apt-get install -y -qq cloudflared
fi

id "$UTILISATEUR" >/dev/null 2>&1 || useradd --system --home-dir "$RACINE" --shell /usr/sbin/nologin "$UTILISATEUR"
install -d -o "$UTILISATEUR" -g "$UTILISATEUR" "$RACINE" "$RACINE/.ssh"
install -d -m 0750 -o root -g "$UTILISATEUR" /etc/whosdatpokemon

if [ ! -f "$CLE" ]; then
    runuser -u "$UTILISATEUR" -- ssh-keygen -q -t ed25519 -N '' -C "deploy-whosdatpokemon" -f "$CLE"
    ssh-keyscan -q github.com | runuser -u "$UTILISATEUR" -- tee "$RACINE/.ssh/known_hosts" >/dev/null
fi

if [ ! -d "$RACINE/app/.git" ]; then
    if ! runuser -u "$UTILISATEUR" -- git clone --quiet "$DEPOT" "$RACINE/app"; then
        echo "Clone impossible. Ajoute cette clé dans GitHub > Settings > Deploy keys (lecture seule) puis relance :"
        cat "$CLE.pub"
        exit 2
    fi
fi

[ -d "$RACINE/venv" ] || runuser -u "$UTILISATEUR" -- python3 -m venv "$RACINE/venv"

if [ ! -f /etc/whosdatpokemon/env ]; then
    echo "Crée /etc/whosdatpokemon/env à partir de .env.example (MODE_DEV=false) puis relance." >&2
    exit 3
fi
chown root:"$UTILISATEUR" /etc/whosdatpokemon/env
chmod 0640 /etc/whosdatpokemon/env

install -m 0644 "$RACINE/app/deploy/whosdatpokemon.service" /etc/systemd/system/whosdatpokemon.service
systemctl daemon-reload
systemctl enable --now whosdatpokemon
systemctl --no-pager status whosdatpokemon | head -5
