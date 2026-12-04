#!/bin/bash

set -e

SETTINGS_DIRECTORY="$HOME/.StrikeChess"
INSTALLATION_DIRECTORY="$HOME/.local/share/StrikeChess"
DESKTOP_FILE="$HOME/.local/share/applications/StrikeChess.desktop"

rm -f "$DESKTOP_FILE"
rm -rf "$SETTINGS_DIRECTORY"
rm -rf "$INSTALLATION_DIRECTORY"

echo "StrikeChess uninstalled."
