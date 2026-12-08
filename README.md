# aitools — Random Scripts and Tools

A collection of helpful scripts and tools created with AI assistance.

## Layout

- Each script or tool goes in a **category folder** (for example `proxmox/`).
- A tool made of more than one file gets its own **named subfolder** inside its category (for example `proxmox/some-tool/`).
- Add new category folders as needed.

## Categories

### AI_benchmarking/
Tests for local Ollama models used as Claude Code helpers. See [`AI_benchmarking/README.md`](AI_benchmarking/README.md) for the method, goals and results.

| Item | Description |
|------|-------------|
| `gpu_fit/gpu_fit.py` | Finds the largest context a model can use while staying fully on the GPU. |
| `context_test/` | Checks recall of codes hidden at the start, middle and end of a long prompt. Also records speed and GPU share. |
| `langtest/` | Language test: writes code and runs it against hidden tests, and predicts program output, in 13 languages. |
| `modelfiles/` | Modelfiles for model copies with a built-in context size. |

### linux/
| Item | Description |
|------|-------------|
| `appimage-install.sh` | Installs an AppImage to `/opt/<name>/` and adds a menu shortcut and a command in `/usr/local/bin`. Run it again with a newer download to update; the old version is kept. Also has `--list`, `--rollback NAME`, `--remove NAME`, `--set-icon` and `--set-desktop`. Uses sudo. |
| `appimage-manager.py` | Window for the script above (PyQt6). Lists installed AppImages; install (or drag a file onto the window), update, roll back, remove, launch, and edit the menu shortcut (name, description, categories, launch options, icon, desktop shortcut). Edits survive updates. Run: `python3 appimage-manager.py`. Needs `appimage-install.sh` in the same folder. |
| `install-appimage-manager.sh` | Installs the two tools above for your user: app menu entry ("Open with" for `.AppImage` files too), and the commands `appimage-manager` and `appimage-install`. Installs missing packages with pacman. Run again to update; `--uninstall` removes it. |
| `folder-size-alert.py` | Warns when a watched folder is over a size limit (GB) or a disk is over a percentage full. Starts out watching the pacman cache (20 GB) and every mounted disk (90%). Runs in the system tray: the icon stays in the hidden part of the tray while everything is fine, and shows itself with a warning icon when something goes over. It checks at login and then every hour (adjustable). Clicking the tray icon or the notification opens a window showing what's over the limit, with a clean command for each one that you can copy or run in a terminal; middle-click checks now. The same window adds or removes folders and disks and changes limits and commands. `--install` runs it at every login (a systemd user service) and adds "Folder Size Alert" to the app menu; `--uninstall` removes both. Needs PyQt6. |

### proxmox/
| Item | Description |
|------|-------------|
| `pve-maint.sh` | Puts a node into HA maintenance mode. Usage: `./pve-maint.sh [node] [enable\|disable]`. Defaults to this host and `enable`. Needs root, a cluster, and HA. |

## Notice

These scripts are AI-generated. Read each one before running it, especially on production systems.
