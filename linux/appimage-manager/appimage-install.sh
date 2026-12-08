#!/usr/bin/env bash
# appimage-install.sh — install or update an AppImage under /opt/<name>/
#
# Usage:
#   appimage-install.sh <file.AppImage> [--name NAME]   install, or update if already installed
#   appimage-install.sh --list                           list installed AppImages
#   appimage-install.sh --remove NAME                    uninstall
#   appimage-install.sh --rollback NAME                  restore the previous version
#   appimage-install.sh --set-desktop NAME FILE          replace the menu shortcut (kept on update)
#   appimage-install.sh --set-icon NAME IMAGE            use a custom icon (kept on update)
#   add --yes to skip questions. GUI: appimage-manager.py
#
# What an install creates:
#   /opt/<name>/<name>.AppImage             the program (previous version kept as .AppImage.old)
#   /opt/<name>/icon.<ext>                  icon taken from the AppImage
#   /usr/share/applications/appimage-<name>.desktop   menu shortcut
#   /usr/local/bin/<name>                   command-line launcher (symlink)
#
# The name comes from the AppImage's own .desktop file, so a new download of the same
# program (whatever its file name or version) finds and replaces the existing install.

set -euo pipefail

OPT=${AI_OPT:-/opt}
APPS=${AI_APPS:-/usr/share/applications}
BIN=${AI_BIN:-/usr/local/bin}
MARK=".appimage-install"   # marker file: only dirs with this are ours

die()  { echo "error: $*" >&2; exit 1; }
info() { echo "==> $*"; }

SUDO=""
if [[ $EUID -ne 0 ]] && ! { [[ -w $OPT && -w $APPS && -w $BIN ]]; }; then
    SUDO="sudo"
    # No terminal (run from the GUI): ask for the password with a graphical prompt
    [[ ! -t 0 && -n "${SUDO_ASKPASS:-}" ]] && SUDO="sudo -A"
fi
YES=0   # --yes: don't ask questions

slug() {  # "Amethyst Mod Manager" -> amethyst-mod-manager
    echo "$1" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+|-+$//g'
}

name_from_filename() {  # NexusMods.App.x86_64.AppImage -> nexusmods-app
    local b; b=$(basename "$1")
    b=${b%.[Aa]pp[Ii]mage}
    b=$(echo "$b" | sed -E 's/[-_.]?(x86[-_]64|amd64|aarch64|arm64|i[3-6]86|linux)//Ig; s/[-_.]?v?[0-9]+(\.[0-9]+)+.*$//')
    slug "$b"
}

list() {
    local found=0
    for d in "$OPT"/*/; do
        [[ -f "$d$MARK" ]] || continue
        found=1
        local n; n=$(basename "$d")
        printf '%-28s installed %s%s\n' "$n" "$(date -r "$d$n.AppImage" '+%F %R')" \
            "$([[ -f "$d$n.AppImage.old" ]] && echo '  (previous version kept)')"
    done
    [[ $found == 1 ]] || echo "No AppImages installed by this tool."
}

remove() {
    local n=$1 d="$OPT/$1"
    [[ -f "$d/$MARK" ]] || die "'$n' is not installed by this tool ($d/$MARK missing)"
    if (( ! YES )); then
        read -rp "Remove $d, its menu entry and $BIN/$n? [y/N] " a
        [[ $a == [yY]* ]] || exit 0
    fi
    $SUDO rm -rf -- "$d"
    $SUDO rm -f -- "$APPS/appimage-$n.desktop"
    [[ -L "$BIN/$n" ]] && $SUDO rm -f -- "$BIN/$n"
    refresh_menu
    info "Removed $n"
}

rollback() {
    local n=$1 d="$OPT/$1"
    [[ -f "$d/$MARK" ]] || die "'$n' is not installed by this tool"
    [[ -f "$d/$n.AppImage.old" ]] || die "no previous version kept for '$n'"
    $SUDO mv -f -- "$d/$n.AppImage" "$d/$n.AppImage.rolledback"
    $SUDO mv -f -- "$d/$n.AppImage.old" "$d/$n.AppImage"
    $SUDO mv -f -- "$d/$n.AppImage.rolledback" "$d/$n.AppImage.old"
    info "Rolled back $n (the version you replaced is now $n.AppImage.old)"
}

set_desktop() {  # replace the menu shortcut with an edited one; updates will keep it
    local n=$1 f=$2 d="$OPT/$1"
    [[ -f "$d/$MARK" ]] || die "'$n' is not installed by this tool"
    [[ -f "$f" ]] && grep -q '^\[Desktop Entry\]' "$f" || die "not a .desktop file: $f"
    $SUDO install -m 644 -- "$f" "$APPS/appimage-$n.desktop"
    grep -q '^X-AppImage-Edited=true' "$APPS/appimage-$n.desktop" || \
        echo "X-AppImage-Edited=true" | $SUDO tee -a "$APPS/appimage-$n.desktop" >/dev/null
    refresh_menu
    info "Saved shortcut for $n"
}

set_icon() {  # use a custom icon; updates will keep it
    local n=$1 img=$2 d="$OPT/$1"
    [[ -f "$d/$MARK" ]] || die "'$n' is not installed by this tool"
    [[ -f "$img" ]] || die "file not found: $img"
    local ext=${img##*.}; ext=${ext,,}
    [[ $ext =~ ^(png|svg|xpm|jpg|jpeg|ico)$ ]] || die "icon must be png, svg, xpm, jpg or ico"
    $SUDO rm -f -- "$d"/icon.*
    $SUDO install -m 644 -- "$img" "$d/icon.$ext"
    $SUDO touch "$d/.custom-icon"
    local df="$APPS/appimage-$n.desktop"
    [[ -f "$df" ]] && $SUDO sed -i "s|^Icon=.*|Icon=$d/icon.$ext|" "$df"
    refresh_menu
    info "Set icon for $n"
}

refresh_menu() {
    command -v update-desktop-database >/dev/null && $SUDO update-desktop-database -q "$APPS" 2>/dev/null || true
}

install_app() {
    local src=$1 name=${2:-}
    [[ -f "$src" ]] || die "file not found: $src"
    src=$(readlink -f "$src")

    # Extract into a temp dir (as the normal user) to read the .desktop file and icon.
    local tmp; tmp=$(mktemp -d)
    trap "rm -rf '$tmp'" EXIT
    cp -- "$src" "$tmp/app.AppImage"
    chmod +x "$tmp/app.AppImage"
    info "Reading AppImage metadata..."
    if ! (cd "$tmp" && ./app.AppImage --appimage-extract >/dev/null 2>&1); then
        echo "warning: could not extract the AppImage; no icon, and the name comes from the file name" >&2
    fi
    local root="$tmp/squashfs-root"

    local desk=""
    [[ -d "$root" ]] && desk=$(find "$root" -maxdepth 1 -name '*.desktop' | head -n1)
    local appname="" comment="" categories="" iconkey="" mimetypes="" wmclass=""
    if [[ -n "$desk" ]]; then
        get() { grep -m1 -E "^$1=" "$desk" | cut -d= -f2- || true; }
        appname=$(get Name); comment=$(get Comment); categories=$(get Categories)
        iconkey=$(get Icon); mimetypes=$(get MimeType); wmclass=$(get StartupWMClass)
    fi

    [[ -z "$name" && -n "$appname" ]] && name=$(slug "$appname")
    [[ -z "$name" ]] && name=$(name_from_filename "$src")
    [[ -n "$name" ]] || die "could not work out a name; pass --name NAME"
    [[ -n "$appname" ]] || appname=$name

    local d="$OPT/$name"
    if [[ -e "$d" && ! -f "$d/$MARK" ]]; then
        die "$d exists but was not created by this tool; pass --name to pick another name"
    fi

    local updating=0
    [[ -f "$d/$name.AppImage" ]] && updating=1
    if (( updating )); then
        if cmp -s "$src" "$d/$name.AppImage"; then
            info "$name is already this exact version. Nothing to do."; exit 0
        fi
        info "Updating $name (old version kept as $name.AppImage.old)"
    else
        info "Installing $appname as '$name'"
    fi

    $SUDO mkdir -p "$d"
    $SUDO touch "$d/$MARK"
    (( updating )) && $SUDO mv -f -- "$d/$name.AppImage" "$d/$name.AppImage.old"
    $SUDO install -m 755 -- "$src" "$d/$name.AppImage"

    # Icon: the named icon from the .desktop file, else .DirIcon
    local icon=""
    if [[ -d "$root" && ! -f "$d/.custom-icon" ]]; then
        local cand=""
        if [[ -n "$iconkey" ]]; then
            cand=$(find -L "$root" -maxdepth 1 -type f \( -name "$iconkey.png" -o -name "$iconkey.svg" -o -name "$iconkey.xpm" \) 2>/dev/null | head -n1)
            [[ -z "$cand" ]] && cand=$(find -L "$root/usr/share/icons" -type f \( -name "$iconkey.png" -o -name "$iconkey.svg" \) 2>/dev/null | sort -V | tail -n1)
        fi
        [[ -z "$cand" && -e "$root/.DirIcon" ]] && cand=$(readlink -f "$root/.DirIcon")
        if [[ -n "$cand" && -f "$cand" ]]; then
            local ext=${cand##*.}
            [[ $ext == "$cand" || ${#ext} -gt 4 || $ext == DirIcon ]] && ext=png
            $SUDO rm -f -- "$d"/icon.*
            icon="$d/icon.$ext"
            $SUDO install -m 644 -- "$cand" "$icon"
        fi
    fi
    [[ -z "$icon" ]] && icon=$(ls "$d"/icon.* 2>/dev/null | head -n1 || true)

    # Menu shortcut (kept as-is if it was edited, e.g. in the GUI)
    if grep -qs '^X-AppImage-Edited=true' "$APPS/appimage-$name.desktop"; then
        info "Keeping your edited menu shortcut"
    else
    {
        echo "[Desktop Entry]"
        echo "Type=Application"
        echo "Name=$appname"
        [[ -n "$comment" ]] && echo "Comment=$comment"
        echo "Exec=\"$d/$name.AppImage\" %U"
        echo "TryExec=$d/$name.AppImage"
        [[ -n "$icon" ]] && echo "Icon=$icon"
        echo "Categories=${categories:-Utility;}"
        [[ -n "$mimetypes" ]] && echo "MimeType=$mimetypes"
        [[ -n "$wmclass" ]] && echo "StartupWMClass=$wmclass"
        echo "Terminal=false"
        echo "X-AppImage-Install=true"
    } | $SUDO tee "$APPS/appimage-$name.desktop" >/dev/null
    $SUDO chmod 644 "$APPS/appimage-$name.desktop"
    fi

    # Command-line launcher, unless something else already owns that name
    if [[ ! -e "$BIN/$name" || -L "$BIN/$name" ]]; then
        $SUDO ln -sfn "$d/$name.AppImage" "$BIN/$name"
    else
        echo "warning: $BIN/$name exists and is not ours; skipped the command-line link" >&2
    fi

    refresh_menu
    command -v ldconfig >/dev/null && [[ $(ldconfig -p 2>/dev/null) != *libfuse.so.2* ]] && \
        echo "note: libfuse2 not found; AppImages may need it (or run with --appimage-extract-and-run)" >&2

    info "Done: $d/$name.AppImage"
    info "Menu: $appname    Command: $name"
    if [[ $src == "$HOME/Downloads/"* && -t 0 && $YES == 0 ]]; then
        read -rp "Delete the downloaded file $src? [y/N] " a
        [[ $a == [yY]* ]] && rm -f -- "$src" && info "Deleted $src"
    fi
}

args=()
for a in "$@"; do [[ $a == --yes || $a == -y ]] && YES=1 || args+=("$a"); done
set -- "${args[@]+"${args[@]}"}"

case "${1:-}" in
    ""|-h|--help) sed -n '2,/^$/p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    --list)     list ;;
    --remove)   [[ -n "${2:-}" ]] || die "usage: --remove NAME"; remove "$2" ;;
    --rollback) [[ -n "${2:-}" ]] || die "usage: --rollback NAME"; rollback "$2" ;;
    --set-desktop) [[ -n "${3:-}" ]] || die "usage: --set-desktop NAME FILE"; set_desktop "$2" "$3" ;;
    --set-icon) [[ -n "${3:-}" ]] || die "usage: --set-icon NAME IMAGE"; set_icon "$2" "$3" ;;
    *)
        file=$1; shift; nm=""
        if [[ "${1:-}" == "--name" ]]; then nm=$(slug "${2:-}"); [[ -n "$nm" ]] || die "--name needs a value"; fi
        install_app "$file" "$nm" ;;
esac
