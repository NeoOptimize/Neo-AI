#!/bin/bash

################################################################################
# ZENTHRALIX LAB - COMPREHENSIVE AUDIT SCRIPT
# Audit total environment untuk Red Team & Blue Team
################################################################################

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m'

LAB_PATH="/media/zenthralix/zenthralix-lab"
AUDIT_DIR="${LAB_PATH}/audit_reports"
AUDIT_DATE=$(date +%Y%m%d_%H%M%S)
AUDIT_FILE="${AUDIT_DIR}/LAB_AUDIT_${AUDIT_DATE}.md"
AUDIT_JSON="${AUDIT_DIR}/LAB_AUDIT_${AUDIT_DATE}.json"

# Colors for output
header() {
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC} $1"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════════╝${NC}"
}

section() {
    echo -e "\n${CYAN}## $1${NC}"
}

info() {
    echo -e "${GREEN}[✓]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[!]${NC} $1"
}

error() {
    echo -e "${RED}[✗]${NC} $1"
}

check_root() {
    if [[ $EUID -ne 0 ]]; then
        echo -e "${RED}Root required${NC}"
        exit 1
    fi
}

# Initialize
header "ZENTHRALIX LAB - COMPREHENSIVE AUDIT"

check_root

mkdir -p "$AUDIT_DIR"

# Start audit
{
echo "# ZENTHRALIX-LAB AUDIT REPORT"
echo "Generated: $(date)"
echo ""

# === SECTION 1: LAB DIRECTORY STRUCTURE ===
section "LAB DIRECTORY STRUCTURE"

echo "## Lab Path"
echo "- **Location:** $LAB_PATH"
echo "- **Status:** $([ -d "$LAB_PATH" ] && echo '✓ Exists' || echo '✗ Missing')"

du -sh "$LAB_PATH" 2>/dev/null | awk '{print "- **Total Size:** " $1}'

echo ""
echo "## Directory Breakdown"
echo '```'
du -sh "${LAB_PATH}"/* 2>/dev/null | sort -rh
echo '```'
echo ""

# === SECTION 2: VMs STATUS ===
section "VIRTUAL MACHINES STATUS"

echo "## Registered VMs in libvirt"
echo '```'
virsh list --all 2>/dev/null || echo "libvirt not available"
echo '```'
echo ""

echo "## VM Details"
virsh list --all --name 2>/dev/null | grep -v "^$" | while read vm; do
    if [ ! -z "$vm" ]; then
        state=$(virsh domstate "$vm" 2>/dev/null)
        memory=$(virsh dominfo "$vm" 2>/dev/null | grep Memory | awk '{print $3}')
        vcpu=$(virsh dominfo "$vm" 2>/dev/null | grep vCPU | awk '{print $3}')
        
        disk_file=$(virsh domblklist "$vm" 2>/dev/null | grep vda | awk '{print $2}' | head -1)
        if [ -f "$disk_file" ]; then
            disk_size=$(qemu-img info "$disk_file" 2>/dev/null | grep "virtual size" | awk '{print $4, $5}')
        else
            disk_size="N/A"
        fi
        
        echo "- **${vm}**"
        echo "  - State: ${state}"
        echo "  - Memory: ${memory} MB"
        echo "  - vCPU: ${vcpu}"
        echo "  - Disk: ${disk_size}"
    fi
done

echo ""

# === SECTION 3: ISO/MEDIA ===
section "ISO & BOOT MEDIA"

echo "## Available ISO Files"
if [ -d "${LAB_PATH}/iso" ]; then
    echo '```'
    ls -lh "${LAB_PATH}/iso"/*.iso 2>/dev/null | awk '{print $9, "(" $5 ")"}'
    echo '```'
else
    echo "- No ISO directory"
fi

echo ""

# === SECTION 4: DISK STORAGE ===
section "DISK STORAGE ANALYSIS"

echo "## Disk Allocation"
echo '```'
for vmfile in "${LAB_PATH}"/vms/*.qcow2; do
    if [ -f "$vmfile" ]; then
        size=$(ls -lh "$vmfile" | awk '{print $5}')
        vsize=$(qemu-img info "$vmfile" 2>/dev/null | grep "virtual size" | awk '{print $4, $5}')
        echo "$(basename $vmfile): Physical=${size}, Virtual=${vsize}"
    fi
done
echo '```'

echo "### Storage Used"
echo "- **Physical Used:** $(du -sh ${LAB_PATH}/vms 2>/dev/null | awk '{print $1}')"
echo "- **Filesystem Available:** $(df -h $LAB_PATH | tail -1 | awk '{print $4}')"

echo ""

# === SECTION 5: NETWORK CONFIGURATION ===
section "NETWORK CONFIGURATION"

echo "## VM Networks"
echo '```'
virsh net-list 2>/dev/null || echo "No networks defined"
echo '```'

echo ""
echo "## Bridge Interfaces"
echo '```'
ip link show | grep -E "^[0-9]+: (br|vnet)" | cut -d: -f2
echo '```'

echo ""

# === SECTION 6: TOOLS & SCRIPTS ===
section "LAB TOOLS & SCRIPTS"

echo "## Available Scripts"
echo '```'
find "${LAB_PATH}" -maxdepth 1 -type f -executable 2>/dev/null | xargs -I {} basename {}
echo '```'

echo ""
echo "## Python Tools"
if [ -f "${LAB_PATH}/lab_server.py" ]; then
    echo "- **lab_server.py** - Lab management server"
fi
if [ -f "${LAB_PATH}/lab_client.py" ]; then
    echo "- **lab_client.py** - Lab client CLI"
fi

echo ""

# === SECTION 7: DOCUMENTATION ===
section "DOCUMENTATION & GUIDES"

echo "## Available Docs"
find "${LAB_PATH}" -maxdepth 1 -type f -name "*.md" 2>/dev/null | while read doc; do
    echo "- $(basename $doc)"
done

echo ""

# === SECTION 8: CONFIGURATION ===
section "CONFIGURATION FILES"

echo "## Config Directory"
if [ -d "${LAB_PATH}/config" ]; then
    echo '```'
    ls -la "${LAB_PATH}/config"/ 2>/dev/null
    echo '```'
fi

echo ""

# === SECTION 9: SYSTEM STATUS ===
section "SYSTEM STATUS"

echo "## libvirt Status"
if systemctl is-active libvirtd &>/dev/null; then
    echo "- **libvirtd:** ✓ Running"
else
    echo "- **libvirtd:** ✗ Not running"
fi

echo ""
echo "## Disk Space"
echo '```'
df -h $LAB_PATH | tail -1
echo '```'

echo ""
echo "## Memory"
echo '```'
free -h | head -2
echo '```'

echo ""
echo "## System Uptime"
uptime

echo ""

# === SECTION 10: PERMISSIONS ===
section "PERMISSIONS & OWNERSHIP"

echo "## Lab Directory Permissions"
ls -ld "$LAB_PATH"
echo ""
echo "## VM Directory"
ls -ld "${LAB_PATH}/vms"
echo ""
echo "## Current User"
echo "- **User:** $(whoami)"
echo "- **UID:** $(id -u)"
echo "- **Groups:** $(groups)"

echo ""

# === SECTION 11: RECOMMENDATIONS ===
section "AUDIT RECOMMENDATIONS"

echo "## Issues Found"
issues=0

# Check storage
storage_pct=$(df "$LAB_PATH" | tail -1 | awk '{print $5}' | sed 's/%//')
if [ "$storage_pct" -gt 80 ]; then
    echo "- ⚠️ Storage > 80% used (${storage_pct}%)"
    ((issues++))
fi

# Check libvirt
if ! systemctl is-active libvirtd &>/dev/null; then
    echo "- ⚠️ libvirtd not running"
    ((issues++))
fi

# Check VMs
if [ "$(virsh list --all 2>/dev/null | wc -l)" -lt 3 ]; then
    echo "- ⚠️ Limited number of VMs configured"
    ((issues++))
fi

if [ $issues -eq 0 ]; then
    echo "- ✓ No critical issues found"
fi

echo ""
echo "## Recommendations for Red Team & Blue Team"
echo ""
echo "### Red Team Setup"
echo "- Kali Linux (kali-attacker) - 50GB disk, 4vCPU, 4GB RAM"
echo "- Metasploitable - Vulnerable target machine"
echo "- Custom attack tools repository"
echo "- Automation scripts for scanning, exploitation, post-exploitation"
echo ""
echo "### Blue Team Setup"
echo "- SIEM (Wazuh/TheHive) - Log aggregation and analysis"
echo "- IDS/IPS (Snort/Suricata) - Network monitoring"
echo "- Vulnerability scanner - Automated security checks"
echo "- Threat intelligence feeds"
echo "- Incident response playbooks"
echo ""
echo "### Lab Management"
echo "- Automated snapshot management"
echo "- Lab self-healing scripts"
echo "- Team access control"
echo "- Audit logging"
echo "- Metrics collection"

echo ""
echo "---"
echo "Audit completed: $(date)"

} | tee "$AUDIT_FILE"

echo ""
echo -e "${GREEN}[✓] Audit saved to: $AUDIT_FILE${NC}"

# Convert to JSON for programmatic access
python3 << 'PYEOF'
import json
import subprocess
from datetime import datetime

audit_data = {
    "timestamp": datetime.now().isoformat(),
    "lab_path": "/media/zenthralix/zenthralix-lab",
    "vms": [],
    "storage": {},
    "network": {},
    "recommendations": {
        "red_team": [
            "Kali Linux attacker VM (50GB, 4vCPU, 4GB RAM)",
            "Metasploitable targets",
            "Custom exploit frameworks",
            "Automation for reconnaissance and exploitation"
        ],
        "blue_team": [
            "SIEM (Wazuh/TheHive)",
            "IDS/IPS sensors",
            "Vulnerability scanners",
            "Threat intelligence integration"
        ]
    }
}

# Get VMs
try:
    result = subprocess.run(['virsh', 'list', '--all', '--name'], capture_output=True, text=True)
    vms = [v.strip() for v in result.stdout.split('\n') if v.strip()]
    for vm in vms:
        vm_info = {"name": vm}
        try:
            state_result = subprocess.run(['virsh', 'domstate', vm], capture_output=True, text=True)
            vm_info["state"] = state_result.stdout.strip()
        except:
            pass
        audit_data["vms"].append(vm_info)
except:
    pass

# Storage info
try:
    result = subprocess.run(['df', '-h', '/media/zenthralix/zenthralix-lab'], capture_output=True, text=True)
    lines = result.stdout.strip().split('\n')
    if len(lines) > 1:
        parts = lines[1].split()
        audit_data["storage"] = {
            "total": parts[1],
            "used": parts[2],
            "available": parts[3],
            "percent_used": parts[4]
        }
except:
    pass

with open("/media/zenthralix/zenthralix-lab/audit_reports/LAB_AUDIT_${AUDIT_DATE}.json", "w") as f:
    json.dump(audit_data, f, indent=2)

print("JSON audit also saved")

PYEOF

echo ""
header "AUDIT COMPLETE"
echo ""
echo "Next steps:"
echo "1. Review audit report"
echo "2. Run setup scripts for red/blue team"
echo "3. Deploy lab management services"
echo ""
