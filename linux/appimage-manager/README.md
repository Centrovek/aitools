# AppImage Manager

Installs AppImages properly: under `/opt/<name>/`, with an app menu entry, an icon and a command. Updating is
just installing a newer download; the previous version is kept so you can roll back.

## Install

```bash
./install-appimage-manager.sh              # install, or update to the files in this folder
./install-appimage-manager.sh --uninstall  # remove (AppImages you installed stay)
```

This copies the program to `~/.local/share/appimage-manager/`, adds the commands `appimage-manager` (the window)
and `appimage-install` (command line) to `~/.local/bin`, and adds an "AppImage Manager" app menu entry, which also
appears in "Open with" for `.AppImage` files. Missing packages (PyQt6, a password prompt for sudo) are installed
with pacman.

## The window

Lists installed AppImages. Install one (or drag a file onto the window), update, roll back, remove, launch,
and edit its menu shortcut: name, description, categories, launch options, icon and desktop shortcut. Your
edits are kept when the AppImage is updated.

## Command line

```bash
appimage-install <file.AppImage> [--name NAME]   # install, or update if already installed
appimage-install --list
appimage-install --remove NAME
appimage-install --rollback NAME                 # back to the previous version
appimage-install --set-icon NAME IMAGE           # kept on update
appimage-install --set-desktop NAME FILE         # replace the menu shortcut (kept on update)
```

The name comes from the AppImage's own `.desktop` file, so a new download of the same program replaces the
existing install whatever its file name. Installs use sudo.

## Files

| File | What it is |
|---|---|
| `appimage-install.sh` | Does the work. |
| `appimage-manager.py` | The window (PyQt6); runs `appimage-install.sh` for every change. |
| `install-appimage-manager.sh` | The installer. |

Many AppImages also need `fuse2` to start.
