#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="$HOME/.local/bin"
SHARE_DIR="$HOME/.local/share/llm-gui"
BACKUP_DIR="$HOME/.local/share/llm-gui-backup-$(date +%Y%m%d-%H%M%S)"

MODE="copy"
if [[ "${1:-}" == "--dev" ]]; then
    MODE="symlink"
fi

mkdir -p "$BIN_DIR" "$SHARE_DIR"

echo "Installiere llm-gui im Modus: $MODE"

backup_if_regular() {
    local target="$1"
    if [[ -e "$target" && ! -L "$target" ]]; then
        mkdir -p "$BACKUP_DIR"
        mv "$target" "$BACKUP_DIR/"
        echo "  Backup erstellt: $target -> $BACKUP_DIR/"
    fi
}

# UI-Datei installieren
backup_if_regular "$SHARE_DIR/llm-gui.ui"
rm -f "$SHARE_DIR/llm-gui.ui"
if [[ "$MODE" == "symlink" ]]; then
    ln -s "$REPO_DIR/ui/llm-gui.ui" "$SHARE_DIR/llm-gui.ui"
else
    cp "$REPO_DIR/ui/llm-gui.ui" "$SHARE_DIR/llm-gui.ui"
fi

# Skripte installieren
for script in "$REPO_DIR"/bin/*; do
    name="$(basename "$script")"
    target="$BIN_DIR/$name"
    backup_if_regular "$target"
    rm -f "$target"
    if [[ "$MODE" == "symlink" ]]; then
        ln -s "$script" "$target"
    else
        cp "$script" "$target"
        chmod +x "$target"
    fi
done

echo "Fertig! Starte die Oberfläche mit: llm-gui"
