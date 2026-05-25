#!/bin/bash

################################################################################
# QUICK: Expand Kali-Attacker Disk ke 50GB (No Backup)
################################################################################

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

VM_NAME="kali-attacker"
LAB_PATH="/media/zenthralix/zenthralix-lab"
DISK_PATH="${LAB_PATH}/vms/${VM_NAME}.qcow2"
ISO_PATH="${LAB_PATH}/iso"
NEW_SIZE="50G"

# Root check
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}[ERROR]${NC} Harus sudo"
   exit 1
fi

echo -e "${BLUE}╔═══════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   EXPAND DISK: ${VM_NAME} → ${NEW_SIZE}                          ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════════╝${NC}"
echo

# Check disk
if [ ! -f "$DISK_PATH" ]; then
    echo -e "${RED}[ERROR]${NC} Disk tidak ditemukan: $DISK_PATH"
    exit 1
fi

# Shutdown VM
echo -e "${YELLOW}[*]${NC} Ensuring VM is shutdown..."
virsh destroy "$VM_NAME" 2>/dev/null || true
virsh shutdown "$VM_NAME" 2>/dev/null || true
sleep 2

# Show current size
current=$(qemu-img info "$DISK_PATH" | grep "virtual size" | awk '{print $4}')
echo -e "${GREEN}[OK]${NC} Current size: ${current}"
echo

# Expand
echo -e "${YELLOW}[*]${NC} Expanding disk to ${NEW_SIZE}..."
qemu-img resize "$DISK_PATH" "$NEW_SIZE"

# Verify
new=$(qemu-img info "$DISK_PATH" | grep "virtual size" | awk '{print $4}')
echo -e "${GREEN}[OK]${NC} New size: ${new}"
echo

# Find ISO
kali_iso=$(ls -1 ${ISO_PATH}/kali-linux*.iso 2>/dev/null | head -1)
if [ -z "$kali_iso" ]; then
    echo -e "${YELLOW}[!]${NC} WARNING: Kali ISO tidak ditemukan di ${ISO_PATH}"
    echo -e "${BLUE}Download dengan:${NC}"
    echo "  cd ${ISO_PATH}"
    echo "  wget https://cdimage.kali.org/kali-2024.1/kali-linux-2024.1-installer-amd64.iso"
else
    iso_size=$(ls -lh "$kali_iso" | awk '{print $5}')
    echo -e "${GREEN}[OK]${NC} ISO tersedia: $(basename $kali_iso) (${iso_size})"
fi

echo
echo -e "${BLUE}╔═══════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║          DISK BERHASIL DI-EXPAND!                        ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════════╝${NC}"
echo
echo -e "${YELLOW}NEXT STEP: Buka virt-manager atau jalankan:${NC}"
echo
echo -e "  ${GREEN}virt-manager${NC}              # GUI virt-manager"
echo -e "  ${GREEN}virt-viewer ${VM_NAME}${NC}   # Buka VM langsung"
echo
echo -e "${YELLOW}Di VM:${NC}"
echo -e "  1. Boot dari ISO (Kali installer)"
echo -e "  2. Ikuti wizard instalasi"
echo -e "  3. Selesai!"
echo
