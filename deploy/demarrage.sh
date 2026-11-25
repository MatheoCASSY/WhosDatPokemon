#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
VENV="${VENV:-/opt/whosdatpokemon/venv}"
BRANCHE="${BRANCHE:-main}"

cd "$APP_DIR"

if git fetch --quiet origin "$BRANCHE"; then
    git reset --hard --quiet "origin/$BRANCHE"
    echo "Code à jour : $(git log -1 --format='%h %s')"
else
    echo "Récupération impossible, démarrage avec la version locale."
fi

"$VENV/bin/pip" install --quiet --upgrade pip
"$VENV/bin/pip" install --quiet -r requirements.txt
"$VENV/bin/python" manage.py migrate --noinput
"$VENV/bin/python" manage.py seed
"$VENV/bin/python" manage.py collectstatic --noinput --verbosity 0
