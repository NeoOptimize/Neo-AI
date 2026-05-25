#!/bin/bash

################################################################################
# Expand Kali-Attacker Disk dan Setup Installation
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

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Expand Disk ${GREEN}${VM_NAME}${BLUE} ke ${NEW_SIZE}                  ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo

# Check root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}[ERROR]${NC} Harus sudo"
   exit 1
fi

echo -e "${YELLOW}[*]${NC} Verifying VM state..."

# Check disk exists
if [ ! -f "$DISK_PATH" ]; then
    echo -e "${RED}[ERROR]${NC} Disk tidak ditemukan: $DISK_PATH"
    exit 1
fi

current_size=$(qemu-img info "$DISK_PATH" | grep "virtual size" | awk '{print $4, $5}')
echo -e "${GREEN}[OK]${NC} Current size: $current_size"

# Shutdown VM if running
echo -e "${YELLOW}[*]${NC} Checking VM state..."
if virsh is-active "$VM_NAME" &>/dev/null; then
    echo -e "${YELLOW}[!]${NC} VM running, shutting down..."
    virsh destroy "$VM_NAME" 2>/dev/null || virsh shutdown "$VM_NAME"
    sleep 5
fi

echo -e "${GREEN}[OK]${NC} VM shutdown"
echo

# Expand disk
echo -e "${YELLOW}[*]${NC} Expanding disk to ${NEW_SIZE}..."
echo -e "${YELLOW}   WARNING: Ini akan mengubah disk image!${NC}"
read -p "   Continue? (y/n) " -n 1 -r
echo
if ! [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${RED}[ABORT]${NC} Operasi dibatalkan"
    exit 1
fi

# Make backup
echo -e "${YELLOW}[*]${NC} Membuat backup disk..."
cp "$DISK_PATH" "${DISK_PATH}.backup-$(date +%Y%m%d-%H%M%S)"
echo -e "${GREEN}[OK]${NC} Backup dibuat"

# Expand
echo -e "${YELLOW}[*]${NC} Running qemu-img resize..."
qemu-img resize "$DISK_PATH" "$NEW_SIZE"
echo -e "${GREEN}[OK]${NC} Disk expanded"

echo
new_size=$(qemu-img info "$DISK_PATH" | grep "virtual size" | awk '{print $4, $5}')
echo -e "${GREEN}[OK]${NC} New size: $new_size"
echo

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║          READY FOR KALI INSTALLATION                      ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo

# Find ISO
kali_iso=$(ls -1 ${ISO_PATH}/kali-linux*.iso 2>/dev/null | head -1)
if [ -z "$kali_iso" ]; then
    echo -e "${RED}[!]${NC} Kali ISO tidak ditemukan"
    echo -e "${YELLOW}[*]${NC} Download sekarang? (y/n)"
    read -p "  " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cd "$ISO_PATH"
        echo -e "${YELLOW}[*]${NC} Downloading Kali 2024.1 (~2.5GB, estimasi 10-20 menit)..."
        wget -O "kali-linux-2024.1-installer-amd64.iso" \
            https://cdimage.kali.org/kali-2024.1/kali-linux-2024.1-installer-amd64.iso
        kali_iso="${ISO_PATH}/kali-linux-2024.1-installer-amd64.iso"
    else
        echo -e "${YELLOW}[!]${NC} ISO diperlukan untuk instalasi"
        exit 1
    fi
fi

iso_size=$(ls -lh "$kali_iso" | awk '{print $5}')
echo -e "${GREEN}[OK]${NC} ISO: $(basename $kali_iso) (${iso_size})"
echo

echo -e "${BLUE}Untuk mulai instalasi, jalankan:${NC}"
echo
echo -e "  ${GREEN}virt-manager${NC}"
echo -e "  atau"
echo -e "  ${GREEN}virt-viewer ${VM_NAME}${NC}"
echo
echo -e "${BLUE}VM Configuration:${NC}"
virsh dumpxml "$VM_NAME" | grep -E "name>|memory|vcpu|disk|source" | head -10
echo
echo -e "${GREEN}[SUCCESS]${NC} Disk siap. VM ready untuk installation!"
echo
