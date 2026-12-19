# Sourced by the other shell scripts: loads ../.env without echoing values.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [ -f "$ROOT/.env" ]; then set -a; . "$ROOT/.env"; set +a; fi
DECK_HOST="${DECK_HOST:-steamdeck.local}"
DECK_USER="${DECK_USER:-deck}"
DECK_INBOX="${DECK_INBOX:-~/mods_inbox}"
DECK_TARGET="$DECK_USER@$DECK_HOST"
