#!/bin/bash

################################################################################
# Install Kali Linux di Virt-Manager - LANGSUNG & CEPAT
################################################################################

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

VM_NAME="kali-attacker"
DISK_SIZE="60"
MEMORY="4096"
VCPUS="4"
ISO_FILE="kali-linux-2024.1-installer-amd64.iso"
ISO_URL="https://cdimage.kali.org/kali-2024.1/kali-linux-2024.1-installer-amd64.iso"
DISK_PATH="/var/lib/libvirt/images/${VM_NAME}.qcow2"

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Kali Linux Installer untuk Virt-Manager                  ║${NC}"
echo -e "${BLUE}║   VM Name: ${GREEN}${VM_NAME}${BLUE}                              ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo

# Check root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}[ERROR]${NC} Script ini harus dijalankan sebagai root"
   echo "Gunakan: sudo $0"
   exit 1
fi

# Check dependencies
echo -e "${YELLOW}[*]${NC} Checking dependencies..."
for cmd in qemu-img virt-install virsh; do
    if ! command -v "$cmd" &> /dev/null; then
        echo -e "${RED}[ERROR]${NC} $cmd tidak ditemukan"
        echo "Install: sudo apt-get install -y qemu-kvm libvirt-daemon-system"
        exit 1
    fi
done
echo -e "${GREEN}[OK]${NC} Semua dependencies tersedia"
echo

# Download ISO if not exists
if [ ! -f "$ISO_FILE" ]; then
    echo -e "${YELLOW}[*]${NC} Downloading Kali Linux ISO..."
    echo "    URL: $ISO_URL"
    wget -O "$ISO_FILE" "$ISO_URL"
    echo -e "${GREEN}[OK]${NC} ISO berhasil didownload"
else
    echo -e "${GREEN}[OK]${NC} ISO sudah ada: $ISO_FILE"
fi
echo

# Check if VM already exists
if virsh list --all | grep -q "$VM_NAME"; then
    echo -e "${YELLOW}[!]${NC} VM $VM_NAME sudah ada!"
    read -p "Hapus VM yang lama? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        virsh destroy "$VM_NAME" 2>/dev/null || true
        virsh undefine "$VM_NAME" --remove-all-storage || true
        echo -e "${GREEN}[OK]${NC} VM lama dihapus"
    else
        echo -e "${RED}[ABORT]${NC} Operasi dibatalkan"
        exit 1
    fi
fi
echo

# Create disk
echo -e "${YELLOW}[*]${NC} Creating disk image (${DISK_SIZE}GB)..."
qemu-img create -f qcow2 "$DISK_PATH" "${DISK_SIZE}G"
echo -e "${GREEN}[OK]${NC} Disk created: $DISK_PATH"
echo

# Create VM
echo -e "${YELLOW}[*]${NC} Creating KVM virtual machine..."
echo "    Name: $VM_NAME"
echo "    Memory: ${MEMORY}MB ($(($MEMORY/1024))GB)"
echo "    vCPUs: $VCPUS"
echo "    Disk: ${DISK_SIZE}GB"
echo

virt-install \
    --name "$VM_NAME" \
    --memory "$MEMORY" \
    --vcpus "$VCPUS" \
    --disk path="$DISK_PATH",format=qcow2 \
    --cdrom "$ISO_FILE" \
    --network bridge=br0,model=virtio \
    --graphics vnc,listen=0.0.0.0,port=-1 \
    --video qxl \
    --noautoconsole \
    --os-type linux \
    --os-variant debian11 \
    --accelerate \
    --virt-type kvm

echo
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║          VM BERHASIL DIBUAT!                              ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo
echo -e "${BLUE}Untuk membuka VM, gunakan salah satu:${NC}"
echo -e "  ${GREEN}virt-manager${NC}              # GUI - lebih mudah"
echo -e "  ${GREEN}virt-viewer $VM_NAME${NC}     # Langsung buka VM"
echo -e "  ${GREEN}virsh console $VM_NAME${NC}   # Terminal mode"
echo
echo -e "${BLUE}Management commands:${NC}"
echo -e "  ${GREEN}virsh start $VM_NAME${NC}     # Start VM"
echo -e "  ${GREEN}virsh stop $VM_NAME${NC}      # Stop VM (graceful)"
echo -e "  ${GREEN}virsh destroy $VM_NAME${NC}   # Stop VM (force)"
echo -e "  ${GREEN}virsh list --all${NC}         # List semua VM"
echo
echo -e "${YELLOW}NEXT STEPS:${NC}"
echo -e "  1. Buka virt-manager atau klik kanan VM di libvirt"
echo -e "  2. Tekan tombol Start/Play untuk boot dari ISO"
echo -e "  3. Follow Kali installation wizard"
echo -e "  4. Setelah selesai, VM siap digunakan"
echo
