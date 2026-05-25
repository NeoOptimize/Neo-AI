#!/bin/bash

################################################################################
# Kali Linux Quick Setup Script
# Simplified setup for common tasks
################################################################################

set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Quick command reference
show_quick_ref() {
    cat << 'EOF'
╔════════════════════════════════════════════════════════════════════════════╗
║                  KALI LINUX QUICK SETUP REFERENCE                          ║
╚════════════════════════════════════════════════════════════════════════════╝

📥 DOWNLOAD & SETUP
  sudo ./kali_automate_setup.sh              # Run main automation script
  sudo ./kali_quick_setup.sh --download      # Download ISO only
  sudo ./kali_quick_setup.sh --verify        # Verify ISO checksum

🔧 USB & INSTALLATION
  sudo ./kali_quick_setup.sh --list-devices  # List available devices
  sudo ./kali_quick_setup.sh --create-usb /dev/sdb  # Create bootable USB

🖥️  VIRTUAL MACHINE
  sudo ./kali_quick_setup.sh --create-vm kali-vm 50 2048 2
    Format: --create-vm <name> <disk-GB> <memory-MB> <vcpus>

🔐 SECURITY
  sudo ./kali_quick_setup.sh --harden        # Apply security hardening
  sudo passwd root                           # Change root password
  sudo passwd kali                           # Change user password

📦 TOOLS
  sudo ./kali_quick_setup.sh --install-tools    # Install penetration tools
  kali-linux-tools                           # List available tool packages
  sudo apt-get install kali-linux-full       # Install all tools

🖥️  VIRTUAL MACHINE MANAGEMENT
  virsh list --all                           # List all VMs
  virsh start kali-vm                        # Start VM
  virsh destroy kali-vm                      # Stop VM (force)
  virsh undefine kali-vm --remove-all-storage  # Delete VM
  virt-viewer kali-vm                        # Connect to VM GUI
  virsh console kali-vm                      # Connect to VM console

🌐 NETWORK
  ip addr                                    # Show IP addresses
  ip route                                   # Show routing table
  sudo ufw status                            # Show firewall status
  sudo ufw enable                            # Enable firewall
  sudo ufw default deny incoming             # Deny incoming by default

📊 SYSTEM INFO
  uname -a                                   # System information
  neofetch                                   # Fancy system info
  df -h                                      # Disk usage
  free -h                                    # Memory usage

🔄 UPDATES
  sudo apt-get update                        # Update package list
  sudo apt-get upgrade                       # Upgrade packages
  sudo apt-get dist-upgrade                  # Upgrade distribution
  sudo apt-get autoremove                    # Remove unused packages

🛠️  DEVELOPMENT
  git --version                              # Check Git
  python3 --version                          # Check Python3
  pip3 --version                             # Check pip3
  sudo pip3 install --upgrade pip            # Upgrade pip

════════════════════════════════════════════════════════════════════════════
COMMON SCENARIOS
════════════════════════════════════════════════════════════════════════════

1️⃣  FIRST TIME SETUP (Full Automated)
   ┌─────────────────────────────────────────┐
   │ sudo ./kali_automate_setup.sh           │
   │ # Select: 8 (Full automated setup)      │
   │ # Follow prompts                        │
   └─────────────────────────────────────────┘

2️⃣  CREATE BOOTABLE USB
   ┌─────────────────────────────────────────┐
   │ sudo ./kali_automate_setup.sh           │
   │ # Select: 1 (Download ISO)              │
   │ # Select: 2 (List devices)              │
   │ # Select: 3 (Create USB)                │
   └─────────────────────────────────────────┘

3️⃣  CREATE KALI VM
   ┌─────────────────────────────────────────┐
   │ sudo ./kali_automate_setup.sh           │
   │ # Select: 1 (Download ISO)              │
   │ # Select: 4 (Create VM)                 │
   │ # Enter VM details                      │
   └─────────────────────────────────────────┘

4️⃣  POST-INSTALLATION SETUP
   ┌─────────────────────────────────────────┐
   │ sudo ./kali_automate_setup.sh           │
   │ # Select: 6 (Setup tools)               │
   │ # Select: 7 (Apply hardening)           │
   │ # Change default passwords              │
   └─────────────────────────────────────────┘

════════════════════════════════════════════════════════════════════════════
DEFAULT CREDENTIALS (Change immediately!)
════════════════════════════════════════════════════════════════════════════
  Username: kali
  Password: kali
  Root:     kali

════════════════════════════════════════════════════════════════════════════
EOF
}

# Quick download
quick_download() {
    echo -e "${GREEN}[INFO]${NC} Starting ISO download..."
    KALI_VERSION="2024.1"
    ISO_URL="https://cdimage.kali.org/kali-${KALI_VERSION}/kali-linux-${KALI_VERSION}-installer-amd64.iso"
    ISO_FILE="kali-linux-${KALI_VERSION}-installer-amd64.iso"
    
    if [ -f "$ISO_FILE" ]; then
        echo -e "${YELLOW}[WARNING]${NC} ISO already exists"
        return 0
    fi
    
    wget -O "$ISO_FILE" "$ISO_URL"
    echo -e "${GREEN}[SUCCESS]${NC} Download complete"
}

# Quick verify
quick_verify() {
    echo -e "${GREEN}[INFO]${NC} Verifying ISO..."
    KALI_VERSION="2024.1"
    ISO_FILE="kali-linux-${KALI_VERSION}-installer-amd64.iso"
    CHECKSUM_URL="https://cdimage.kali.org/kali-${KALI_VERSION}/SHA256SUMS"
    
    if [ ! -f "$ISO_FILE" ]; then
        echo -e "${RED}[ERROR]${NC} ISO file not found"
        return 1
    fi
    
    wget -O SHA256SUMS "$CHECKSUM_URL"
    grep "$ISO_FILE" SHA256SUMS | sha256sum -c -
    echo -e "${GREEN}[SUCCESS]${NC} Verification complete"
}

# List devices
list_dev() {
    echo -e "${GREEN}[INFO]${NC} Available block devices:"
    lsblk -d -n -l -o NAME,SIZE,TYPE
}

# Quick USB creation
quick_usb() {
    if [ -z "$1" ]; then
        echo -e "${RED}[ERROR]${NC} Device required: $0 --create-usb /dev/sdX"
        return 1
    fi
    
    ISO_FILE="kali-linux-2024.1-installer-amd64.iso"
    DEVICE="$1"
    
    if [ ! -f "$ISO_FILE" ]; then
        echo -e "${RED}[ERROR]${NC} ISO file not found"
        return 1
    fi
    
    echo -e "${YELLOW}[WARNING]${NC} This will erase $DEVICE"
    read -p "Continue? (y/n) " -n 1 -r
    echo
    if ! [[ $REPLY =~ ^[Yy]$ ]]; then
        return 1
    fi
    
    umount "${DEVICE}"* 2>/dev/null || true
    dd if="$ISO_FILE" of="$DEVICE" bs=4M conv=fdatasync status=progress
    sync
    echo -e "${GREEN}[SUCCESS]${NC} Bootable USB created"
}

# Quick VM creation
quick_vm() {
    local vm_name="${1:-kali-vm}"
    local disk="${2:-50}"
    local mem="${3:-2048}"
    local cpu="${4:-2}"
    
    echo -e "${GREEN}[INFO]${NC} Creating VM: $vm_name"
    
    ISO_FILE="kali-linux-2024.1-installer-amd64.iso"
    
    if [ ! -f "$ISO_FILE" ]; then
        echo -e "${RED}[ERROR]${NC} ISO file not found"
        return 1
    fi
    
    disk_path="/var/lib/libvirt/images/${vm_name}.qcow2"
    qemu-img create -f qcow2 "$disk_path" "${disk}G"
    
    virt-install \
        --name "$vm_name" \
        --memory "$mem" \
        --vcpus "$cpu" \
        --disk path="$disk_path",format=qcow2 \
        --cdrom "$ISO_FILE" \
        --network bridge=br0 \
        --graphics vnc,listen=0.0.0.0 \
        --noautoconsole \
        --os-type linux \
        --os-variant debian11
    
    echo -e "${GREEN}[SUCCESS]${NC} VM created"
    echo "Access VM: virt-viewer $vm_name"
}

# Quick tools install
quick_tools() {
    echo -e "${GREEN}[INFO]${NC} Installing penetration tools..."
    
    sudo apt-get update
    
    tools=(
        "metasploit-framework"
        "nmap"
        "sqlmap"
        "aircrack-ng"
        "john"
        "hashcat"
        "wireshark"
        "nikto"
        "python3-pip"
        "git"
    )
    
    for tool in "${tools[@]}"; do
        echo -e "${GREEN}[INFO]${NC} Installing $tool..."
        sudo apt-get install -y "$tool" || echo -e "${YELLOW}[WARNING]${NC} Failed: $tool"
    done
    
    echo -e "${GREEN}[SUCCESS]${NC} Tools installation complete"
}

# Quick hardening
quick_harden() {
    echo -e "${GREEN}[INFO]${NC} Applying security hardening..."
    
    sudo apt-get update
    sudo apt-get upgrade -y
    
    # SSH hardening
    sudo sed -i 's/#PermitRootLogin yes/PermitRootLogin no/' /etc/ssh/sshd_config
    sudo sed -i 's/#PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config
    sudo systemctl restart sshd
    
    # Firewall
    sudo apt-get install -y ufw
    sudo ufw enable
    sudo ufw default deny incoming
    sudo ufw default allow outgoing
    sudo ufw allow 22/tcp
    
    echo -e "${GREEN}[SUCCESS]${NC} Hardening complete"
}

# Main
case "${1:-}" in
    --help|-h)
        show_quick_ref
        ;;
    --download)
        quick_download
        ;;
    --verify)
        quick_verify
        ;;
    --list-devices)
        list_dev
        ;;
    --create-usb)
        quick_usb "$2"
        ;;
    --create-vm)
        quick_vm "$2" "$3" "$4" "$5"
        ;;
    --install-tools)
        quick_tools
        ;;
    --harden)
        quick_harden
        ;;
    *)
        show_quick_ref
        ;;
esac
