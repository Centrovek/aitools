#!/bin/bash
# Put a Proxmox node into HA maintenance mode (HA guests migrate off).
# Usage: pve-maint.sh [node] [enable|disable]   (defaults: this host, enable)
NODE="${1:-$(hostname)}"
ACTION="${2:-enable}"
ha-manager crm-command node-maintenance "$ACTION" "$NODE"
