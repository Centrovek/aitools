# aitools — Random Scripts and Tools

A collection of helpful scripts and tools created with AI assistance.

## Layout

- Each script or tool goes in a **category folder** (for example `proxmox/`).
- A tool made of more than one file gets its own **named subfolder** inside its category (for example `proxmox/some-tool/`).
- Add new category folders as needed.

## Categories

### proxmox/
| Item | Description |
|------|-------------|
| `pve-maint.sh` | Puts a node into HA maintenance mode. Usage: `./pve-maint.sh [node] [enable\|disable]`. Defaults to this host and `enable`. Needs root, a cluster, and HA. |

## Notice

These scripts are AI-generated. Read each one before running it, especially on production systems.
