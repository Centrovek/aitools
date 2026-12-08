# aitools — Random Scripts and Tools

A collection of helpful scripts and tools created with AI assistance.

## Layout

- Everything goes in a **category folder** (for example `linux/`, `proxmox/`). Add new categories as needed.
- Inside a category, **anything with a GUI gets its own folder**, named after the tool, holding all its files
  (for example `linux/folder-size-alert/`).
- **Simple scripts** are grouped into folders by what they're for (for example `proxmox/maintenance/`).
- Every folder has a `README.md` saying what it does and how to use it. Tools that need setting up have an
  `install-*.sh` (run it again to update, `--uninstall` to remove).

## Categories

### AI_benchmarking/
Tests for local Ollama models used as Claude Code helpers. See [`AI_benchmarking/README.md`](AI_benchmarking/README.md) for the method, goals and results.

| Folder | Description |
|------|-------------|
| [`gpu_fit/`](AI_benchmarking/gpu_fit/) | Finds the largest context a model can use while staying fully on the GPU. |
| [`context_test/`](AI_benchmarking/context_test/) | Checks recall of codes hidden at the start, middle and end of a long prompt. Also records speed and GPU share. |
| [`langtest/`](AI_benchmarking/langtest/) | Language test: writes code and runs it against hidden tests, and predicts program output, in 13 languages. |
| [`models/`](AI_benchmarking/models/) | `setup_models.sh` downloads the tested models and recreates the copies with a larger context built in. |
| [`usage/`](AI_benchmarking/usage/) | Logs Claude Code's calls to local models and compares them with cloud usage. Install: `install-usage-hook.sh`. |

### linux/
| Folder | Description |
|------|-------------|
| [`appimage-manager/`](linux/appimage-manager/) | **AppImage Manager** (GUI): installs AppImages under `/opt` with a menu entry, icon and command; update, roll back, remove, and edit menu shortcuts, from a window or the command line. Install: `install-appimage-manager.sh`. |
| [`folder-size-alert/`](linux/folder-size-alert/) | **Folder Size Alert** (GUI): a tray icon that warns when a folder is over a size limit or a disk is too full, and shows the command to clean it. Hidden in the tray while everything is fine. Install: `install-folder-size-alert.sh`. |

### proxmox/
| Folder | Description |
|------|-------------|
| [`maintenance/`](proxmox/maintenance/) | `pve-maint.sh` puts a node into (or out of) HA maintenance mode, so HA guests migrate off before a reboot. |

## Notice

These scripts are AI-generated. Read each one before running it, especially on production systems.
