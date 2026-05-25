#!/bin/bash
# Quick expand disk script
sudo virsh destroy kali-attacker 2>/dev/null || true
sleep 1
sudo qemu-img resize /media/zenthralix/zenthralix-lab/vms/kali-attacker.qcow2 50G
echo "Disk expanded to 50GB"
echo "Run: virt-manager   atau   virt-viewer kali-attacker"
