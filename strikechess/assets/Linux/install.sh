#!/bin/bash

set -e
cd "$(dirname "$0")"

DESKTOP_DIRECTORY="$HOME/.local/share/applications"
INSTALLATION_DIRECTORY="$HOME/.local/share/StrikeChess"

rm -rf "$INSTALLATION_DIRECTORY"

mkdir -p "$DESKTOP_DIRECTORY"
mkdir -p "$INSTALLATION_DIRECTORY"

cp -r _internal GPL-3.0.txt logo.svg NOTICE.txt StrikeChess "$INSTALLATION_DIRECTORY/"

cat > "$DESKTOP_DIRECTORY/StrikeChess.desktop" << EOF
[Desktop Entry]
Categories=BoardGame;Game;
Comment=Chess app with Stockfish 19
Exec=$INSTALLATION_DIRECTORY/StrikeChess
Icon=$INSTALLATION_DIRECTORY/logo.svg
Name=StrikeChess
Terminal=false
Type=Application
EOF

chmod +x "$INSTALLATION_DIRECTORY/StrikeChess"

echo "StrikeChess installed."
