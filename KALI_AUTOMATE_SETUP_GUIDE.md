# Automated Kali Linux Installation Guide

## Overview

This guide provides step-by-step instructions for using the automated Kali Linux installation script (`kali_automate_setup.sh`). The script automates the entire process from ISO download to post-installation setup.

## Features

✅ **ISO Download & Verification** - Automated Kali Linux ISO download with SHA256 checksum verification
✅ **Bootable USB Creation** - Create bootable USB media for physical installations
✅ **Preseed Configuration** - Unattended installation configuration
✅ **KVM Virtual Machine** - Create and configure Kali VMs with virt-install
✅ **Post-Installation Setup** - Automatic tool installation and configuration
✅ **Security Hardening** - SSH hardening, firewall setup, and system updates
✅ **Interactive Menu** - User-friendly menu-driven interface

## Prerequisites

### System Requirements
- Root/sudo access
- Linux system (Ubuntu/Debian-based)
- Minimum 50GB free disk space (for VM or USB)
- 4GB+ RAM recommended
- Internet connection

### Required Packages

```bash
# Install dependencies
sudo apt-get update
sudo apt-get install -y wget bsdtar mkisofs qemu-kvm libvirt-daemon-system
```

For USB creation only:
```bash
sudo apt-get install -y util-linux gdisk
```

## Installation & Setup

### 1. Make Script Executable

```bash
chmod +x kali_automate_setup.sh
```

### 2. Run the Script

```bash
sudo ./kali_automate_setup.sh
```

The script will display an interactive menu with 9 options.

## Menu Options

### Option 1: Download and Verify ISO

Downloads the latest Kali Linux installer ISO and verifies its SHA256 checksum.

```
Kali Linux Automated Setup
========================================
1. Download and verify ISO
```

**What it does:**
- Checks internet connectivity
- Verifies all dependencies
- Downloads the ISO file
- Verifies SHA256 checksum against official sources

**Time required:** 15-30 minutes (depending on internet speed)

---

### Option 2: List Available Devices

Shows all block devices connected to your system.

```
Kali Linux Automated Setup
========================================
2. List available devices
```

**Output example:**
```
NAME         SIZE TYPE
sda        465.8G disk
sdb         14.9G disk
nvme0n1    476.9G disk
```

Use this to identify the USB drive or target device.

---

### Option 3: Create Bootable USB

Creates a bootable USB drive for Kali Linux installation.

**⚠️ WARNING:** This will erase all data on the selected device!

**Steps:**
1. Select "Option 2" to list available devices
2. Identify your USB drive (usually `/dev/sdb` or `/dev/sdc`)
3. Select "Option 3"
4. Enter the device path (e.g., `/dev/sdb`)
5. Confirm the destructive operation

**Example:**
```bash
# Select Option 3
Enter device (e.g., /dev/sdb): /dev/sdb
[WARNING] This will erase all data on /dev/sdb
Continue? (y/n) y

# Device is unmounted and ISO written
[SUCCESS] Bootable USB created successfully
```

**Time required:** 5-10 minutes

---

### Option 4: Create KVM Virtual Machine

Creates a new virtual machine using KVM/QEMU.

**Prerequisites:**
- KVM virtualization enabled in BIOS
- libvirt daemon running

**Steps:**
1. Select "Option 4"
2. Enter VM name (default: `kali-vm`)
3. Enter disk size in GB (default: 50)
4. Enter memory in MB (default: 2048)
5. Enter number of vCPUs (default: 2)

**Example:**
```bash
# Select Option 4
Enter VM name (default: kali-vm): kali-penetration
Enter disk size in GB (default: 50): 60
Enter memory in MB (default: 2048): 4096
Enter number of vCPUs (default: 2): 4

[SUCCESS] VM created successfully
Access VM using: virt-viewer kali-penetration
```

**Connect to VM:**
```bash
virt-viewer kali-penetration
# Or via VNC
vncviewer localhost:5900
```

---

### Option 5: Create Preseed Configuration

Creates an unattended installation configuration file.

**What it includes:**
- Locale and keyboard settings (US English)
- DHCP network configuration
- Clock and timezone (UTC)
- LVM partitioning
- Root and user accounts (password: `kali`)
- Standard packages and SSH

**Output file:** `preseed.cfg`

---

### Option 6: Setup Tools on Installed System

Installs penetration testing tools on an existing Kali installation.

**Tools installed:**
- metasploit-framework
- nmap
- burpsuite
- sqlmap
- aircrack-ng
- john
- hashcat
- wireshark
- nikto
- dirbuster
- python3-pip
- git

**Requirements:**
- Must run on installed Kali Linux system
- Requires root/sudo access
- Internet connection needed

---

### Option 7: Apply Security Hardening

Applies security hardening measures to the system.

**Actions performed:**
- System update and upgrade
- SSH hardening (disable password auth, root login)
- UFW firewall configuration
- Default deny incoming policy
- Allow SSH (port 22)

**Configuration applied:**
```bash
- PermitRootLogin no
- PasswordAuthentication no
- UFW enabled with restrictive defaults
```

---

### Option 8: Full Automated Setup (1+5+4)

Complete automated workflow:
1. Download and verify ISO
2. Create preseed configuration
3. Create KVM virtual machine

**Perfect for:** First-time setup with complete automation

---

### Option 9: Exit

Exits the script.

---

## Usage Scenarios

### Scenario 1: Create Bootable USB for Physical Installation

```bash
sudo ./kali_automate_setup.sh
# Select: 1 (download ISO)
# Select: 2 (list devices - identify USB drive)
# Select: 3 (create bootable USB)
```

### Scenario 2: Setup KVM Virtual Machine

```bash
sudo ./kali_automate_setup.sh
# Select: 8 (full automated setup)
# Or:
# Select: 1 (download ISO)
# Select: 5 (create preseed)
# Select: 4 (create KVM VM)
```

### Scenario 3: Post-Installation Configuration

```bash
# On installed Kali system
sudo ./kali_automate_setup.sh
# Select: 6 (setup tools)
# Select: 7 (apply hardening)
```

---

## Configuration Variables

You can customize behavior by setting environment variables:

```bash
# Change Kali version
export KALI_VERSION="2024.2"

# Specify ISO directory
export ISO_DIR="/opt/kali_iso"

# Specify target device
export TARGET_DEVICE="/dev/sdb"

# Run script
sudo ./kali_automate_setup.sh
```

---

## Troubleshooting

### Issue: "Internet connection not available"

**Solution:**
```bash
# Check connectivity
ping 8.8.8.8

# If behind proxy, configure wget
wget --help | grep -i proxy
```

### Issue: "This script must be run as root"

**Solution:**
```bash
sudo ./kali_automate_setup.sh
```

### Issue: "Missing dependencies"

**Solution:**
```bash
sudo apt-get update
sudo apt-get install -y wget bsdtar mkisofs qemu-kvm libvirt-daemon-system
```

### Issue: "KVM not available"

**Solution:**
```bash
# Check if KVM is enabled
kvm-ok

# If not, enable in BIOS and verify
grep -E 'vmx|svm' /proc/cpuinfo
```

### Issue: USB creation fails

**Solution:**
```bash
# Verify device
lsblk -d -n -l

# Manually unmount
sudo umount /dev/sdX*

# Try again
```

---

## Default Credentials

After installation (if using preseed):

- **Root password:** `kali`
- **User:** `kali`
- **User password:** `kali`

⚠️ **IMPORTANT:** Change these credentials immediately after first login!

```bash
# Change root password
sudo passwd root

# Change user password
passwd
```

---

## Useful Commands

### Virtual Machine Management

```bash
# List all VMs
virsh list --all

# Start VM
virsh start kali-vm

# Stop VM
virsh destroy kali-vm

# Delete VM
virsh undefine kali-vm

# Connect to VM console
virsh console kali-vm

# Connect to VM with virt-viewer
virt-viewer kali-vm
```

### Network Configuration

```bash
# View network interfaces
ip addr

# Configure static IP
# Edit: /etc/network/interfaces
# Or use: sudo ip addr add 192.168.1.100/24 dev eth0
```

### Disk Management

```bash
# View installed tools
kali-linux-tools

# Update tool list
sudo apt-get update

# Reinstall all tools
sudo apt-get install -y kali-linux-full
```

---

## Advanced Configuration

### Customize Preseed

Edit the preseed configuration before creating ISO:

```bash
# Edit preseed.cfg (created after Option 5)
nano preseed.cfg

# Key options to customize:
# d-i passwd/root-password password YOUR_PASSWORD
# d-i passwd/user-password password YOUR_PASSWORD
# d-i netcfg/get_hostname string YOUR_HOSTNAME
# tasksel tasksel/first multiselect YOUR_SELECTION
```

### Custom VM Parameters

Modify VM creation parameters in `create_kvm_vm()` function:

```bash
# Change boot device
--boot hd,cdrom

# Add network device
--network bridge=br0,model=virtio

# Add USB passthrough
--hostdev 001.002
```

---

## Security Considerations

1. **Change default passwords immediately**
2. **Keep system updated:** `sudo apt-get update && sudo apt-get upgrade`
3. **Use strong SSH keys:** `ssh-keygen -t ed25519`
4. **Enable firewall:** `sudo ufw enable`
5. **Isolate from production networks**
6. **Use snapshots before major changes**
7. **Regular backups:** `sudo virsh snapshot-create-as kali-vm snapshot-name`

---

## References

- [Kali Linux Official](https://www.kali.org/)
- [Kali Linux Documentation](https://docs.kali.org/)
- [KVM Documentation](https://www.linux-kvm.org/)
- [libvirt Documentation](https://libvirt.org/)

---

## Support

For issues or questions:

1. Check the Troubleshooting section
2. Review Kali Linux documentation
3. Check script logs for error messages
4. Verify all prerequisites are met

---

**Last Updated:** May 2026
**Version:** 1.0
