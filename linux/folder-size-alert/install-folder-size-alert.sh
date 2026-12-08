#!/usr/bin/env bash
# install-folder-size-alert.sh — install Folder Size Alert for the current user
#
# Usage:
#   ./install-folder-size-alert.sh             install, or update to the files in this folder
#   ./install-folder-size-alert.sh --uninstall remove it (your settings file is kept)
#
# Installs:
#   ~/.local/share/folder-size-alert/                  the program and its tray icons
#   ~/.local/bin/folder-size-alert                     opens the window (or: folder-size-alert check)
#   ~/.config/systemd/user/folder-size-alert.service   runs it in the tray at every login, and starts it now
#   ~/.local/share/applications/folder-size-alert.desktop   app menu entry
# Settings: ~/.config/folder-size-alert.json (created on first run; kept on uninstall)

set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
DEST="$HOME/.local/share/folder-size-alert"
BIN="$HOME/.local/bin"

info() { echo "==> $*"; }
die()  { echo "error: $*" >&2; exit 1; }

if [[ "${1:-}" == "--uninstall" ]]; then
    if [[ -f "$DEST/folder-size-alert.py" ]]; then
        python3 "$DEST/folder-size-alert.py" --uninstall   # stops the service, removes it and the menu entry
    fi
    rm -f -- "$BIN/folder-size-alert"
    rm -rf -- "$DEST"
    info "Folder Size Alert removed. Settings kept in ~/.config/folder-size-alert.json"
    exit 0
fi

[[ $EUID -eq 0 ]] && die "run this as your normal user, not root"
[[ -f "$HERE/folder-size-alert.py" && -d "$HERE/icons" ]] || die "run this from the folder-size-alert folder (files missing in $HERE)"

# Dependencies
missing=()
python3 -c 'import PyQt6.QtWidgets, PyQt6.QtDBus' 2>/dev/null || missing+=(python-pyqt6)
command -v notify-send >/dev/null || missing+=(libnotify)
if (( ${#missing[@]} )); then
    if command -v pacman >/dev/null; then
        info "Installing needed packages: ${missing[*]}"
        sudo pacman -S --needed "${missing[@]}"
    else
        die "please install: ${missing[*]} (names are Arch's; e.g. python3-pyqt6 and libnotify-bin on Debian/Ubuntu)"
    fi
fi
command -v konsole >/dev/null || echo "note: Konsole isn't installed, so \"Run in terminal\" won't work; \"Copy command\" still does." >&2
command -v paccache >/dev/null || echo "note: paccache (package 'pacman-contrib') isn't installed; the pacman cache's clean command uses it." >&2
command -v systemctl >/dev/null || die "systemd is needed to run it at login"

# Program files
mkdir -p "$DEST/icons" "$BIN"
install -m 755 "$HERE/folder-size-alert.py" "$DEST/folder-size-alert.py"
install -m 644 "$HERE"/icons/*.svg "$DEST/icons/"
cat > "$BIN/folder-size-alert" <<EOF
#!/bin/sh
exec python3 "$DEST/folder-size-alert.py" "\$@"
EOF
chmod 755 "$BIN/folder-size-alert"

# Login service and menu entry (written by the program itself, pointing at the installed copy)
python3 "$DEST/folder-size-alert.py" --install

info "Installed Folder Size Alert; it's running in the tray (hidden while everything is under its limit)"
info "Open it from the app menu or the tray, or run: folder-size-alert"
case ":$PATH:" in *":$BIN:"*) ;; *) echo "note: $BIN is not in your PATH; the menu entry still works." >&2 ;; esac
