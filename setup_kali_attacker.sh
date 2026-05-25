#!/bin/bash

################################################################################
# Setup Kali Linux kali-attacker VM di zenthralix-lab
# VM sudah ada, tinggal start dan install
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
PRESEED_CFG="${ISO_PATH}/kali-kali-attacker-preseed.cfg"

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Setup Kali Linux ${GREEN}${VM_NAME}${BLUE}                        ║${NC}"
echo -e "${BLUE}║   Lab: ${GREEN}${LAB_PATH}${BLUE}                   ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo

# Check root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}[ERROR]${NC} Script harus dijalankan sebagai root"
   echo "Gunakan: sudo $0"
   exit 1
fi

echo -e "${YELLOW}[*]${NC} Verifying lab environment..."

# Check disk exists
if [ ! -f "$DISK_PATH" ]; then
    echo -e "${RED}[ERROR]${NC} Disk tidak ditemukan: $DISK_PATH"
    exit 1
fi
disk_size=$(du -h "$DISK_PATH" | cut -f1)
echo -e "${GREEN}[OK]${NC} Disk ada: ${disk_size}"

# Check VM registered
if ! virsh list --all | grep -q "$VM_NAME"; then
    echo -e "${RED}[ERROR]${NC} VM tidak terdaftar di libvirt"
    exit 1
fi
vm_state=$(virsh list --all | grep "$VM_NAME" | awk '{print $3}')
echo -e "${GREEN}[OK]${NC} VM terdaftar (Status: $vm_state)"

# Check ISO
kali_iso=$(ls -1 ${ISO_PATH}/kali-linux*.iso 2>/dev/null | head -1)
if [ -z "$kali_iso" ]; then
    echo -e "${YELLOW}[!]${NC} Kali ISO tidak ditemukan di ${ISO_PATH}"
    echo -e "${YELLOW}[*]${NC} Download Kali Linux ISO?"
    read -p "Download? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}[*]${NC} Downloading Kali Linux 2024.1..."
        wget -O "${ISO_PATH}/kali-linux-2024.1-installer-amd64.iso" \
            https://cdimage.kali.org/kali-2024.1/kali-linux-2024.1-installer-amd64.iso
        kali_iso="${ISO_PATH}/kali-linux-2024.1-installer-amd64.iso"
    else
        echo -e "${RED}[ERROR]${NC} ISO required untuk installation"
        exit 1
    fi
fi
echo -e "${GREEN}[OK]${NC} ISO: $(basename $kali_iso)"
echo

echo -e "${YELLOW}[*]${NC} Checking VM state..."
if virsh is-active "$VM_NAME" &>/dev/null; then
    echo -e "${YELLOW}[!]${NC} VM sudah running"
    echo -e "${YELLOW}[*]${NC} Shutdown VM untuk reconfiguration? (y/n)"
    read -p "Shutdown? " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        virsh destroy "$VM_NAME" 2>/dev/null || virsh shutdown "$VM_NAME"
        sleep 3
    fi
else
    echo -e "${GREEN}[OK]${NC} VM not running"
fi
echo

# Update VM boot order (CD first for installation)
echo -e "${YELLOW}[*]${NC} Configuring VM boot order (CD-ROM first)..."
virsh destroy "$VM_NAME" 2>/dev/null || true
sleep 1

# Attach ISO as CD-ROM
echo -e "${YELLOW}[*]${NC} Attaching Kali ISO to VM..."
virsh attach-disk "$VM_NAME" "$kali_iso" vdc --type cdrom --sourcetype file --mode readonly 2>/dev/null || true

echo
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║              STARTING KALI INSTALLATION                   ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo

# Start VM
echo -e "${GREEN}[*]${NC} Starting VM..."
virsh start "$VM_NAME"

sleep 3

# Show connection options
echo
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║              VM SIAP UNTUK INSTALLATION                    ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo
echo -e "${BLUE}UNTUK MENGAKSES VM, GUNAKAN SALAH SATU:${NC}"
echo
echo -e "  ${GREEN}virt-manager${NC}"
echo -e "    → Buka virt-manager GUI, pilih $VM_NAME"
echo -e "    → Klik tombol Play/Start"
echo
echo -e "  ${GREEN}virt-viewer $VM_NAME${NC}"
echo -e "    → Langsung buka jendela VM"
echo
echo -e "  ${GREEN}virsh console $VM_NAME${NC}"
echo -e "    → Terminal mode (text only)"
echo
echo -e "${BLUE}PROSES INSTALASI:${NC}"
echo -e "  1. VM akan boot dari ISO"
echo -e "  2. Pilih bahasa (English)"
echo -e "  3. Pilih default atau custom partitioning"
echo -e "  4. Set root password & user"
echo -e "  5. Tunggu instalasi selesai (~30-60 menit)"
echo -e "  6. VM akan reboot ke sistem yang terinstall"
echo
echo -e "${YELLOW}NOTES:${NC}"
echo -e "  - Disk: ${disk_size} (mungkin perlu expand untuk tools)"
echo -e "  - Memory: 3GB (adjustable di virt-manager)"
echo -e "  - vCPU: 2 (adjustable di virt-manager)"
echo -e "  - Lab path: ${LAB_PATH}"
echo
echo -e "${GREEN}Status VM:${NC}"
virsh list --all | grep "$VM_NAME"
echo
