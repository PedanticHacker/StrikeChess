#!/bin/bash

set -e

DESKTOP_FILE="$HOME/.local/share/applications/StrikeChess.desktop"
INSTALLATION_DIRECTORY="$HOME/.local/share/StrikeChess"
SETTINGS_DIRECTORY="$HOME/.StrikeChess"

rm -f "$DESKTOP_FILE"
rm -rf "$INSTALLATION_DIRECTORY"
rm -rf "$SETTINGS_DIRECTORY"

echo "StrikeChess uninstalled."
