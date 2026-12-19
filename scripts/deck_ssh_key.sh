#!/bin/bash
# Run on your computer: install your SSH key on the Deck so later scripts don't
# need a password. Asks for the Deck password once, interactively.
. "$(dirname "$0")/_env.sh"
[ -f "$HOME/.ssh/id_ed25519.pub" ] || ssh-keygen -t ed25519 -N "" -f "$HOME/.ssh/id_ed25519"
ssh-copy-id -i "$HOME/.ssh/id_ed25519.pub" "$DECK_TARGET"
ssh -o BatchMode=yes "$DECK_TARGET" 'echo key login works on $(hostname)'
