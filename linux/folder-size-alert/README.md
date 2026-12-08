# Folder Size Alert

Warns you when a folder grows past a size limit or a disk gets too full, and shows you what to run to clean it.

It runs in the system tray. While everything is under its limit the icon stays in the hidden part of the tray
(behind the arrow). When something goes over, the icon shows itself with an alert symbol and you get a
notification, once per problem.

## Install

```bash
./install-folder-size-alert.sh              # install, or update to the files in this folder
./install-folder-size-alert.sh --uninstall  # remove (your settings are kept)
```

This copies the program and its icons to `~/.local/share/folder-size-alert/`, adds the command
`folder-size-alert` to `~/.local/bin`, adds "Folder Size Alert" to the app menu, and sets up a systemd user
service that runs it in the tray at every login. It starts right away. Missing packages (PyQt6, libnotify) are
installed with pacman.

## Using it

- **Open the window** by clicking the tray icon or the notification, from the app menu, or with
  `folder-size-alert`. Middle-click the tray icon to check right away.
- **Anything over its limit is shown in red**, with a clean command. Select the row, then **Copy command**, or
  **Run in terminal** to run it in Konsole (it asks first). **Open folder** shows it in the file manager.
- **Add folder… / Add disk… / Remove** change what's watched. Folders have a limit in GB; disks have a limit in
  percent full. Clean commands are editable.
- **Tray checks every … minutes** sets how often it checks (default 60).

Out of the box it watches the pacman cache (20 GB, cleaned with `sudo paccache -r`) and every mounted disk
(90% full). Changes are saved as you make them, to `~/.config/folder-size-alert.json`.

## Other commands

```bash
folder-size-alert check       # check once in the terminal, and notify if anything is over
folder-size-alert tray        # run in the tray (what the login service runs)
```

## Files

| File | What it is |
|---|---|
| `folder-size-alert.py` | The program: tray, window, checks, and its own `--install` / `--uninstall` for the login service. |
| `icons/` | Tray icons: `hdd-ok-*` when everything is fine, `hdd-alert-*` when something is over. White is for a dark panel, black for a light one; it picks from your color scheme. |
| `install-folder-size-alert.sh` | The installer. |

## Needs

KDE Plasma or another desktop with a StatusNotifier tray, PyQt6, `notify-send` (libnotify) and systemd.
Konsole for "Run in terminal", and `paccache` (pacman-contrib) for the pacman cache's default clean command.
