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

echo "Installing llm-gui ($MODE mode)..."

backup_if_regular() {
    local target="$1"
    if [[ -e "$target" && ! -L "$target" ]]; then
        mkdir -p "$BACKUP_DIR"
        mv "$target" "$BACKUP_DIR/"
        echo "  Backed up: $target -> $BACKUP_DIR/"
    fi
}

install_item() {
    local src="$1"
    local dst="$2"
    local exec_flag="${3:-0}"
    backup_if_regular "$dst"
    rm -f "$dst"
    if [[ "$MODE" == "symlink" ]]; then
        ln -s "$src" "$dst"
    else
        cp "$src" "$dst"
        [[ "$exec_flag" == "1" ]] && chmod +x "$dst"
    fi
}

install_item "$REPO_DIR/ui/llm-gui.ui" "$SHARE_DIR/llm-gui.ui" 0
install_item "$REPO_DIR/config/config.example.toml" "$SHARE_DIR/config.example.toml" 0
mkdir -p "$HOME/.local/share/applications"
install_item "$REPO_DIR/docs/logo.svg" "$SHARE_DIR/logo.svg" 0
mkdir -p "$HOME/.local/share/icons/hicolor/scalable/apps"
install_item "$REPO_DIR/docs/logo.svg" "$HOME/.local/share/icons/hicolor/scalable/apps/llm-gui.svg" 0
install_item "$REPO_DIR/share/llm-gui.desktop" "$HOME/.local/share/applications/llm-gui.desktop" 0

for script in "$REPO_DIR"/bin/*; do
    name="$(basename "$script")"
    install_item "$script" "$BIN_DIR/$name" 1
done

# Ensure user config exists (~/.config/llm-gui/config.toml)
"$BIN_DIR/llm-config"

echo "Done! Launch with: llm-gui"
