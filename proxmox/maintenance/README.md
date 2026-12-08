# maintenance

Scripts for maintaining Proxmox VE nodes.

## pve-maint.sh

Puts a node into HA maintenance mode, so HA-managed guests migrate to other nodes before you reboot or update
it. Turn it off again afterwards to let them come back.

```bash
./pve-maint.sh [node] [enable|disable]   # defaults: this host, enable
./pve-maint.sh                           # this node into maintenance
./pve-maint.sh pve2 disable              # take pve2 out of maintenance
```

It runs `ha-manager crm-command node-maintenance`. Run it as root on any node in the cluster. It needs a
Proxmox VE cluster with HA set up; guests that aren't HA-managed aren't moved.

No installer: copy it to the node (for example to `/usr/local/sbin/`) and run it there.
