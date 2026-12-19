#!/bin/bash
# Copy downloaded mod archives to the Deck's inbox folder and unpack each into
# its own staging folder. It does NOT install into the game: mods differ, so look
# at the staging folder and copy what each mod's page says.
# Usage: scripts/push_to_deck.sh downloads/1571/*.zip
. "$(dirname "$0")/_env.sh"
[ $# -ge 1 ] || { echo "usage: $0 <file.zip> ..."; exit 1; }
ssh "$DECK_TARGET" "mkdir -p $DECK_INBOX/staging"
for f in "$@"; do
  b="$(basename "$f")"; n="${b%.*}"
  rsync -av --progress "$f" "$DECK_TARGET:$DECK_INBOX/" || scp "$f" "$DECK_TARGET:$DECK_INBOX/"
  case "$b" in
    *.zip) ssh "$DECK_TARGET" "mkdir -p '$DECK_INBOX/staging/$n' && unzip -oq '$DECK_INBOX/$b' -d '$DECK_INBOX/staging/$n' && find '$DECK_INBOX/staging/$n' -maxdepth 2 | head -30" ;;
    *) echo "Not a zip, left in $DECK_INBOX: $b" ;;
  esac
done
