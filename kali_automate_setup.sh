#!/bin/bash

################################################################################
# Automated Kali Linux Installation from ISO
# This script automates Kali Linux fresh installation
################################################################################

set -e

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
KALI_VERSION="${KALI_VERSION:-2024.1}"
ISO_URL="https://cdimage.kali.org/kali-${KALI_VERSION}/kali-linux-${KALI_VERSION}-installer-amd64.iso"
ISO_DIR="${ISO_DIR:-.}"
ISO_FILE="${ISO_DIR}/kali-linux-${KALI_VERSION}-installer-amd64.iso"
CHECKSUM_URL="https://cdimage.kali.org/kali-${KALI_VERSION}/SHA256SUMS"
TARGET_DEVICE="${TARGET_DEVICE:-}"
MOUNT_POINT="/tmp/kali_iso_mount"

################################################################################
# Utility Functions
################################################################################

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

check_root() {
    if [[ $EUID -ne 0 ]]; then
        log_error "This script must be run as root"
        exit 1
    fi
}

check_internet() {
    log_info "Checking internet connectivity..."
    if ping -c 1 8.8.8.8 &> /dev/null; then
        log_success "Internet connection available"
        return 0
    else
        log_error "No internet connection"
        return 1
    fi
}

check_dependencies() {
    log_info "Checking dependencies..."
    
    local deps=("wget" "sha256sum" "mkfs.vfat" "gdisk")
    local missing=()
    
    for dep in "${deps[@]}"; do
        if ! command -v "$dep" &> /dev/null; then
            missing+=("$dep")
        fi
    done
    
    if [ ${#missing[@]} -gt 0 ]; then
        log_warning "Missing dependencies: ${missing[@]}"
        log_info "Installing dependencies..."
        apt-get update
        apt-get install -y ${missing[@]}
    fi
    
    log_success "All dependencies available"
}

################################################################################
# ISO Download and Verification
################################################################################

download_kali_iso() {
    log_info "Downloading Kali Linux ISO (${KALI_VERSION})..."
    
    if [ -f "$ISO_FILE" ]; then
        log_warning "ISO file already exists: $ISO_FILE"
        read -p "Use existing ISO? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            return 0
        else
            rm -f "$ISO_FILE"
        fi
    fi
    
    mkdir -p "$ISO_DIR"
    
    if wget -O "$ISO_FILE" "$ISO_URL"; then
        log_success "ISO downloaded successfully"
        return 0
    else
        log_error "Failed to download ISO"
        return 1
    fi
}

verify_iso_checksum() {
    log_info "Verifying ISO checksum..."
    
    local temp_checksum=$(mktemp)
    
    if wget -O "$temp_checksum" "$CHECKSUM_URL"; then
        if grep "kali-linux-${KALI_VERSION}-installer-amd64.iso" "$temp_checksum" | \
           sha256sum -c - &>/dev/null; then
            log_success "ISO checksum verified"
            rm -f "$temp_checksum"
            return 0
        else
            log_error "ISO checksum verification failed"
            rm -f "$temp_checksum"
            return 1
        fi
    else
        log_error "Failed to download checksum file"
        rm -f "$temp_checksum"
        return 1
    fi
}

################################################################################
# USB/Device Operations
################################################################################

list_devices() {
    log_info "Available block devices:"
    lsblk -d -n -l -o NAME,SIZE,TYPE
}

create_bootable_usb() {
    local device="$1"
    
    if [ -z "$device" ]; then
        log_error "No device specified"
        return 1
    fi
    
    # Safety check
    if ! [[ "$device" =~ ^/dev/sd[a-z]$ ]] && ! [[ "$device" =~ ^/dev/nvme[0-9]n[0-9]$ ]]; then
        log_error "Invalid device: $device"
        return 1
    fi
    
    log_warning "This will erase all data on $device"
    read -p "Continue? (y/n) " -n 1 -r
    echo
    if ! [[ $REPLY =~ ^[Yy]$ ]]; then
        log_info "Operation cancelled"
        return 1
    fi
    
    # Unmount device if mounted
    log_info "Unmounting device..."
    umount "${device}"* 2>/dev/null || true
    
    log_info "Writing ISO to $device..."
    if dd if="$ISO_FILE" of="$device" bs=4M conv=fdatasync status=progress; then
        log_success "Bootable USB created successfully"
        sync
        return 0
    else
        log_error "Failed to write ISO to device"
        return 1
    fi
}

################################################################################
# Automated Installation (Preseed)
################################################################################

create_preseed_config() {
    local preseed_file="${ISO_DIR}/preseed.cfg"
    
    log_info "Creating preseed configuration..."
    
    cat > "$preseed_file" << 'EOF'
# Kali Linux Automated Installation Preseed

# Locale
d-i debian-installer/locale string en_US.UTF-8
d-i debian-installer/keymap select us

# Network configuration (DHCP)
d-i netcfg/choose_interface select auto
d-i netcfg/get_hostname string kali
d-i netcfg/get_domain string local
d-i netcfg/hostname string kali

# Clock and timezone
d-i clock-setup/utc boolean true
d-i time/zone string UTC

# Partitioning
d-i partman-auto/method string lvm
d-i partman-auto-lvm/guided_size string max
d-i partman-lvm/confirm boolean true
d-i partman-lvm/confirm_nooverwrite boolean true
d-i partman-auto/choose_recipe select atomic
d-i partman/confirm_write_new_label boolean true
d-i partman/confirm boolean true
d-i partman/confirm_nooverwrite boolean true

# User account
d-i passwd/root-login boolean true
d-i passwd/root-password password kali
d-i passwd/root-password-again password kali
d-i passwd/user-fullname string Kali User
d-i passwd/username string kali
d-i passwd/user-password password kali
d-i passwd/user-password-again password kali

# Package selection
tasksel tasksel/first multiselect standard, desktop, xfce-desktop
d-i pkgsel/include string openssh-server openssh-client curl wget git vim htop net-tools

# GRUB bootloader
d-i grub-installer/only_debian boolean true
d-i grub-installer/with_other_os boolean false
d-i grub-installer/bootdev string /dev/sda

# Finishing
d-i finish-install/reboot_in_background boolean true
d-i debian-installer/exit/poweroff boolean false
EOF
    
    log_success "Preseed configuration created: $preseed_file"
}

create_custom_iso_with_preseed() {
    log_info "Creating custom ISO with preseed configuration..."
    
    local work_dir="/tmp/kali_iso_build"
    local extract_dir="${work_dir}/extracted"
    
    mkdir -p "$work_dir" "$extract_dir"
    
    # Extract ISO
    log_info "Extracting ISO..."
    bsdtar -C "$extract_dir" -xf "$ISO_FILE"
    
    # Copy preseed
    cp "${ISO_DIR}/preseed.cfg" "$extract_dir/preseed.cfg"
    
    # Create new ISO
    log_info "Creating new ISO with preseed..."
    mkisofs -o "${ISO_FILE%.iso}-preseed.iso" \
        -b isolinux/isolinux.bin \
        -c isolinux/boot.cat \
        -no-emul-boot \
        -boot-load-size 4 \
        -boot-info-table \
        -R -J -v -cache-inodes \
        -T -input-charset iso8859-1 \
        "$extract_dir"
    
    log_success "Custom ISO created: ${ISO_FILE%.iso}-preseed.iso"
    
    # Cleanup
    rm -rf "$work_dir"
}

################################################################################
# VM Configuration
################################################################################

create_kvm_vm() {
    local vm_name="${1:-kali-vm}"
    local disk_size="${2:-50}"
    local memory="${3:-2048}"
    local vcpus="${4:-2}"
    
    log_info "Creating KVM virtual machine: $vm_name"
    
    local disk_path="/var/lib/libvirt/images/${vm_name}.qcow2"
    
    # Create disk
    log_info "Creating disk image (${disk_size}GB)..."
    qemu-img create -f qcow2 "$disk_path" "${disk_size}G"
    
    # Create VM
    log_info "Creating VM with virt-install..."
    virt-install \
        --name "$vm_name" \
        --memory "$memory" \
        --vcpus "$vcpus" \
        --disk path="$disk_path",format=qcow2 \
        --cdrom "$ISO_FILE" \
        --network bridge=br0 \
        --graphics vnc,listen=0.0.0.0 \
        --noautoconsole \
        --os-type linux \
        --os-variant debian11
    
    log_success "VM created successfully"
    log_info "Access VM using: virt-viewer $vm_name"
}

################################################################################
# Post-Installation Setup
################################################################################

setup_tools() {
    log_info "Setting up Kali tools and utilities..."
    
    apt-get update
    
    # Core tools
    local tools=(
        "metasploit-framework"
        "nmap"
        "burpsuite"
        "sqlmap"
        "aircrack-ng"
        "john"
        "hashcat"
        "wireshark"
        "nikto"
        "dirbuster"
        "python3-pip"
        "git"
    )
    
    for tool in "${tools[@]}"; do
        log_info "Installing $tool..."
        apt-get install -y "$tool" || log_warning "Failed to install $tool"
    done
    
    log_success "Tools installation complete"
}

setup_hardening() {
    log_info "Applying security hardening..."
    
    # Update system
    apt-get update
    apt-get upgrade -y
    
    # SSH hardening
    if [ -f /etc/ssh/sshd_config ]; then
        sed -i 's/#PermitRootLogin yes/PermitRootLogin no/' /etc/ssh/sshd_config
        sed -i 's/#PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config
        systemctl restart sshd
    fi
    
    # Firewall
    apt-get install -y ufw
    ufw enable
    ufw default deny incoming
    ufw default allow outgoing
    ufw allow 22/tcp
    
    log_success "Hardening complete"
}

################################################################################
# Main Menu
################################################################################

show_menu() {
    echo
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}  Kali Linux Automated Setup${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo "1. Download and verify ISO"
    echo "2. List available devices"
    echo "3. Create bootable USB"
    echo "4. Create KVM virtual machine"
    echo "5. Create preseed configuration"
    echo "6. Setup tools on installed system"
    echo "7. Apply security hardening"
    echo "8. Full automated setup (1+5+4)"
    echo "9. Exit"
    echo -e "${BLUE}========================================${NC}"
}

################################################################################
# Main Execution
################################################################################

main() {
    log_info "Starting Kali Linux Automated Setup"
    
    while true; do
        show_menu
        read -p "Select option: " choice
        
        case $choice in
            1)
                check_internet || exit 1
                check_dependencies
                download_kali_iso || exit 1
                verify_iso_checksum || exit 1
                ;;
            2)
                list_devices
                ;;
            3)
                check_root
                list_devices
                read -p "Enter device (e.g., /dev/sdb): " device
                create_bootable_usb "$device"
                ;;
            4)
                read -p "Enter VM name (default: kali-vm): " vm_name
                vm_name=${vm_name:-kali-vm}
                read -p "Enter disk size in GB (default: 50): " disk_size
                disk_size=${disk_size:-50}
                read -p "Enter memory in MB (default: 2048): " memory
                memory=${memory:-2048}
                read -p "Enter number of vCPUs (default: 2): " vcpus
                vcpus=${vcpus:-2}
                create_kvm_vm "$vm_name" "$disk_size" "$memory" "$vcpus"
                ;;
            5)
                create_preseed_config
                ;;
            6)
                check_root
                setup_tools
                ;;
            7)
                check_root
                setup_hardening
                ;;
            8)
                check_root
                check_internet || exit 1
                check_dependencies
                download_kali_iso || exit 1
                verify_iso_checksum || exit 1
                create_preseed_config
                read -p "Enter VM name (default: kali-vm): " vm_name
                vm_name=${vm_name:-kali-vm}
                create_kvm_vm "$vm_name" 50 2048 2
                log_success "Full setup complete!"
                ;;
            9)
                log_info "Exiting..."
                exit 0
                ;;
            *)
                log_error "Invalid option"
                ;;
        esac
    done
}

# Run main
main
