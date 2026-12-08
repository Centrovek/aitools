#!/usr/bin/env bash
# install-appimage-manager.sh — install AppImage Manager for the current user
#
# Usage:
#   ./install-appimage-manager.sh             install, or update to the files in this folder
#   ./install-appimage-manager.sh --uninstall remove it (AppImages you installed with it stay)
#
# Installs:
#   ~/.local/share/appimage-manager/            the two program files
#   ~/.local/bin/appimage-manager               opens the window
#   ~/.local/bin/appimage-install               the command-line tool
#   ~/.local/share/applications/appimage-manager.desktop   app menu entry, and
#                                               "Open with" for .AppImage files

set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
DEST="$HOME/.local/share/appimage-manager"
BIN="$HOME/.local/bin"
MENU="$HOME/.local/share/applications/appimage-manager.desktop"

info() { echo "==> $*"; }
die()  { echo "error: $*" >&2; exit 1; }

if [[ "${1:-}" == "--uninstall" ]]; then
    rm -f -- "$BIN/appimage-manager" "$BIN/appimage-install" "$MENU"
    rm -f -- "$DEST/appimage-manager.py" "$DEST/appimage-install.sh"
    rmdir -- "$DEST" 2>/dev/null || true
    command -v update-desktop-database >/dev/null && update-desktop-database -q "$(dirname "$MENU")" || true
    info "AppImage Manager removed. AppImages in /opt are untouched."
    exit 0
fi

[[ $EUID -eq 0 ]] && die "run this as your normal user, not root (it asks for sudo itself when needed)"
for f in appimage-manager.py appimage-install.sh; do
    [[ -f "$HERE/$f" ]] || die "missing $HERE/$f"
done

# Dependencies
missing=()
python3 -c 'import PyQt6.QtWidgets' 2>/dev/null || missing+=(python-pyqt6)
command -v ksshaskpass >/dev/null || [[ -x /usr/lib/ssh/ksshaskpass ]] || \
    command -v kdialog >/dev/null || command -v zenity >/dev/null || missing+=(ksshaskpass)
command -v sudo >/dev/null || missing+=(sudo)
if (( ${#missing[@]} )); then
    if command -v pacman >/dev/null; then
        info "Installing needed packages: ${missing[*]}"
        sudo pacman -S --needed "${missing[@]}"
    else
        die "please install: ${missing[*]} (names are Arch's; e.g. python3-pyqt6 on Debian/Ubuntu)"
    fi
fi
[[ $(ldconfig -p 2>/dev/null) == *libfuse.so.2* ]] || \
    echo "note: libfuse2 (package 'fuse2') isn't installed; many AppImages need it to start." >&2

# Program files
mkdir -p "$DEST" "$BIN" "$(dirname "$MENU")"
install -m 755 "$HERE/appimage-install.sh" "$DEST/appimage-install.sh"
install -m 755 "$HERE/appimage-manager.py" "$DEST/appimage-manager.py"
ln -sfn "$DEST/appimage-install.sh" "$BIN/appimage-install"
cat > "$BIN/appimage-manager" <<EOF
#!/bin/sh
exec python3 "$DEST/appimage-manager.py" "\$@"
EOF
chmod 755 "$BIN/appimage-manager"

# App menu entry
cat > "$MENU" <<EOF
[Desktop Entry]
Type=Application
Name=AppImage Manager
Comment=Install, update and manage AppImages in /opt
Exec=$BIN/appimage-manager %F
Icon=system-software-install
Categories=System;Utility;
MimeType=application/vnd.appimage;application/x-iso9660-appimage;
Terminal=false
EOF
command -v update-desktop-database >/dev/null && update-desktop-database -q "$(dirname "$MENU")" || true

info "Installed AppImage Manager"
info "Open it from the app menu, or run: appimage-manager"
info "Command line: appimage-install <file.AppImage>"
case ":$PATH:" in *":$BIN:"*) ;; *) echo "note: $BIN is not in your PATH; the menu entry still works." >&2 ;; esac
