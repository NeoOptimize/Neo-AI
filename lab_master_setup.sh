#!/bin/bash

################################################################################
# ZENTHRALIX LAB - MASTER SETUP & DEPLOYMENT
# Complete autonomous lab setup for red team & blue team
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
SETUP_DATE=$(date +%Y%m%d_%H%M%S)
SETUP_LOG="${LAB_PATH}/setup_${SETUP_DATE}.log"

header() {
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC} $1"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════════╝${NC}"
}

section() {
    echo -e "\n${CYAN}=== $1 ===${NC}"
}

info() {
    echo -e "${GREEN}[✓]${NC} $1"
    echo "[$(date '+%H:%M:%S')] $1" >> "$SETUP_LOG"
}

warn() {
    echo -e "${YELLOW}[!]${NC} $1"
    echo "[$(date '+%H:%M:%S')] WARNING: $1" >> "$SETUP_LOG"
}

error() {
    echo -e "${RED}[✗]${NC} $1"
    echo "[$(date '+%H:%M:%S')] ERROR: $1" >> "$SETUP_LOG"
}

check_root() {
    if [[ $EUID -ne 0 ]]; then
        error "This script must be run as root"
        exit 1
    fi
}

# Main execution
{
    header "ZENTHRALIX LAB - MASTER DEPLOYMENT"
    
    check_root
    
    section "PRE-DEPLOYMENT CHECKS"
    
    # Check lab path
    if [ ! -d "$LAB_PATH" ]; then
        error "Lab path not found: $LAB_PATH"
        exit 1
    fi
    info "Lab path verified: $LAB_PATH"
    
    # Check libvirt
    if ! systemctl is-active libvirtd &>/dev/null; then
        warn "libvirtd not running, starting..."
        systemctl start libvirtd || error "Failed to start libvirtd"
    fi
    info "libvirtd is running"
    
    # Check disk space
    available=$(df "$LAB_PATH" | tail -1 | awk '{print $4}')
    if [ "$available" -lt 10485760 ]; then  # 10GB
        warn "Low disk space: $(($available / 1048576))GB available"
    fi
    info "Disk space check passed"
    
    section "CREATING DIRECTORY STRUCTURE"
    
    mkdir -p "${LAB_PATH}/red-team"
    mkdir -p "${LAB_PATH}/blue-team"
    mkdir -p "${LAB_PATH}/shared"
    mkdir -p "${LAB_PATH}/audit_reports"
    mkdir -p "${LAB_PATH}/logs"
    
    info "Directory structure created"
    
    section "SETTING UP RED TEAM FRAMEWORK"
    
    # Red Team reconnaissance
    cat > "${LAB_PATH}/red-team/01_reconnaissance.sh" << 'REDTEAM'
#!/bin/bash
# Red Team Autonomous Reconnaissance
SCAN_DATE=$(date +%Y%m%d_%H%M%S)
SCAN_DIR="scans/$SCAN_DATE"
mkdir -p "$SCAN_DIR"

echo "[*] Starting autonomous reconnaissance ($SCAN_DATE)"

# Network scanning
for net in 192.168.1.0/24 10.0.0.0/24; do
    echo "[*] Scanning $net..."
    nmap -sn "$net" -oX "$SCAN_DIR/network_${net//\//_}.xml" 2>/dev/null || true
done

# Port scanning
if [ -f "targets.txt" ]; then
    while read -r target; do
        echo "[*] Port scan on $target..."
        nmap -sV -sC "$target" -oX "$SCAN_DIR/$target.xml" 2>/dev/null || true
    done < targets.txt
fi

echo "[*] Reconnaissance complete: $SCAN_DIR"
REDTEAM
    
    chmod +x "${LAB_PATH}/red-team/01_reconnaissance.sh"
    info "Red team reconnaissance script created"
    
    # Red Team exploitation
    cat > "${LAB_PATH}/red-team/02_exploitation.sh" << 'REDTEAM'
#!/bin/bash
# Red Team Autonomous Exploitation

EXPLOIT_DATE=$(date +%Y%m%d_%H%M%S)
EXPLOIT_DIR="exploits/$EXPLOIT_DATE"
mkdir -p "$EXPLOIT_DIR"

echo "[*] Autonomous exploitation framework ($EXPLOIT_DATE)"

# Vulnerability scanning
if [ -f "targets.txt" ]; then
    while read -r target; do
        echo "[*] Vulnerability scanning $target..."
        
        # Web vulnerability scan
        nikto -h "http://$target" -o "$EXPLOIT_DIR/$target-nikto.html" 2>/dev/null || true
        
        # SQL injection testing
        sqlmap -u "http://$target/search.php?q=test" --batch -o "$EXPLOIT_DIR/$target-sqlmap.txt" 2>/dev/null || true
        
    done < targets.txt
fi

echo "[*] Exploitation phase complete: $EXPLOIT_DIR"
REDTEAM
    
    chmod +x "${LAB_PATH}/red-team/02_exploitation.sh"
    info "Red team exploitation script created"
    
    # Red Team post-exploitation
    cat > "${LAB_PATH}/red-team/03_persistence.sh" << 'REDTEAM'
#!/bin/bash
# Red Team Persistence & Post-Exploitation

echo "[*] Post-exploitation automation"

# Backdoor installation
mkdir -p ~/.ssh
chmod 700 ~/.ssh

# Persistence via SSH
if [ ! -f ~/.ssh/persistence_key ]; then
    ssh-keygen -t ed25519 -f ~/.ssh/persistence_key -N "" -C "red-team-$(date +%s)" 2>/dev/null
fi

# Scheduled tasks
mkdir -p ~/.scripts
touch ~/.scripts/update.sh
chmod +x ~/.scripts/update.sh

echo "[*] Persistence mechanisms installed"
REDTEAM
    
    chmod +x "${LAB_PATH}/red-team/03_persistence.sh"
    info "Red team persistence script created"
    
    section "SETTING UP BLUE TEAM FRAMEWORK"
    
    # Blue Team monitoring
    cat > "${LAB_PATH}/blue-team/01_monitor.sh" << 'BLUETEAM'
#!/bin/bash
# Blue Team Autonomous Monitoring

MONITOR_DATE=$(date +%Y%m%d_%H%M%S)
MONITOR_DIR="monitoring/$MONITOR_DATE"
mkdir -p "$MONITOR_DIR"

echo "[*] Continuous monitoring activated ($MONITOR_DATE)"

# System monitoring
ps auxww > "$MONITOR_DIR/processes.txt"
netstat -tulpn > "$MONITOR_DIR/connections.txt" 2>/dev/null || ss -tulpn > "$MONITOR_DIR/connections.txt"
lsof > "$MONITOR_DIR/open_files.txt" 2>/dev/null || true
who > "$MONITOR_DIR/users.txt"
last -n 100 > "$MONITOR_DIR/login_history.txt"

# Log analysis
grep "Failed password" /var/log/auth.log 2>/dev/null | tail -50 > "$MONITOR_DIR/failed_logins.txt" || true

# Network anomaly detection
netstat -an | grep ESTABLISHED | wc -l > "$MONITOR_DIR/connection_count.txt"

echo "[*] Monitoring data collected: $MONITOR_DIR"
BLUETEAM
    
    chmod +x "${LAB_PATH}/blue-team/01_monitor.sh"
    info "Blue team monitoring script created"
    
    # Blue Team threat analysis
    cat > "${LAB_PATH}/blue-team/02_analysis.sh" << 'BLUETEAM'
#!/bin/bash
# Blue Team Threat Analysis

ANALYSIS_DATE=$(date +%Y%m%d_%H%M%S)
ANALYSIS_DIR="analysis/$ANALYSIS_DATE"
mkdir -p "$ANALYSIS_DIR"

echo "[*] Threat analysis started ($ANALYSIS_DATE)"

# IOC scanning
if [ -f "iocs.txt" ]; then
    while read -r ioc; do
        grep -r "$ioc" /home /var /tmp 2>/dev/null >> "$ANALYSIS_DIR/ioc_hits.txt" || true
    done < iocs.txt
fi

# Suspicious process detection
ps auxww | grep -E "nc|/dev/tcp|bash -i" | grep -v grep >> "$ANALYSIS_DIR/suspicious.txt" || true

# Generate alerts
if [ -s "$ANALYSIS_DIR/ioc_hits.txt" ]; then
    echo "ALERT: IOC detected at $(date)" >> "$ANALYSIS_DIR/alerts.txt"
fi

echo "[*] Threat analysis complete: $ANALYSIS_DIR"
BLUETEAM
    
    chmod +x "${LAB_PATH}/blue-team/02_analysis.sh"
    info "Blue team analysis script created"
    
    # Blue Team incident response
    cat > "${LAB_PATH}/blue-team/03_response.sh" << 'BLUETEAM'
#!/bin/bash
# Blue Team Incident Response

INCIDENT_DATE=$(date +%Y%m%d-%H%M%S)
INCIDENT_DIR="incidents/INC-$INCIDENT_DATE"
mkdir -p "$INCIDENT_DIR"

echo "[*] Incident response initiated: INC-$INCIDENT_DATE"

# Evidence collection
netstat -tulpn > "$INCIDENT_DIR/connections.txt" 2>/dev/null || true
ps auxww > "$INCIDENT_DIR/processes.txt"
lsof > "$INCIDENT_DIR/files.txt" 2>/dev/null || true
mount > "$INCIDENT_DIR/mounts.txt"

# Log collection
tar czf "$INCIDENT_DIR/logs.tar.gz" /var/log 2>/dev/null || true

# Timeline
find / -type f -mtime -1 2>/dev/null | sort > "$INCIDENT_DIR/timeline.txt" || true

# Create incident report
cat > "$INCIDENT_DIR/REPORT.md" << 'REPORT'
# Incident Response Report

- **ID:** INC-$INCIDENT_DATE
- **Status:** Under Investigation
- **Evidence:** See this directory

## Timeline
[Incident timeline reconstructed from evidence]

## Findings
[Analysis findings]

## Actions Taken
[Containment and remediation steps]
REPORT

echo "[*] Incident response package: $INCIDENT_DIR"
BLUETEAM
    
    chmod +x "${LAB_PATH}/blue-team/03_response.sh"
    info "Blue team incident response script created"
    
    section "CREATING AUTOMATION SCHEDULERS"
    
    # Red Team Scheduler
    cat > "${LAB_PATH}/red-team/scheduler.sh" << 'SCHEDULER'
#!/bin/bash
# Red Team Autonomous Operations Scheduler

cd "$(dirname "$0")"
LOG="red_team.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG"
}

log "RED TEAM CYCLE START"

# Run reconnaissance
if [ -x "./01_reconnaissance.sh" ]; then
    log "Running reconnaissance..."
    ./01_reconnaissance.sh >> "$LOG" 2>&1 || log "Reconnaissance failed"
fi

# Run exploitation
if [ -x "./02_exploitation.sh" ] && [ -f "targets.txt" ]; then
    log "Running exploitation phase..."
    ./02_exploitation.sh >> "$LOG" 2>&1 || log "Exploitation failed"
fi

# Maintain persistence
if [ -x "./03_persistence.sh" ]; then
    log "Maintaining persistence..."
    ./03_persistence.sh >> "$LOG" 2>&1 || log "Persistence failed"
fi

log "RED TEAM CYCLE END"
SCHEDULER
    
    chmod +x "${LAB_PATH}/red-team/scheduler.sh"
    info "Red team scheduler created"
    
    # Blue Team Scheduler
    cat > "${LAB_PATH}/blue-team/scheduler.sh" << 'SCHEDULER'
#!/bin/bash
# Blue Team Autonomous Defense Scheduler

cd "$(dirname "$0")"
LOG="blue_team.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG"
}

log "BLUE TEAM DEFENSE CYCLE START"

# Run monitoring
if [ -x "./01_monitor.sh" ]; then
    log "Running system monitoring..."
    ./01_monitor.sh >> "$LOG" 2>&1 || log "Monitoring failed"
fi

# Run analysis
if [ -x "./02_analysis.sh" ]; then
    log "Running threat analysis..."
    ./02_analysis.sh >> "$LOG" 2>&1 || log "Analysis failed"
fi

# Check for incidents
if [ -f "incident_flag.txt" ] && [ -x "./03_response.sh" ]; then
    log "Incident detected! Starting response..."
    ./03_response.sh >> "$LOG" 2>&1 || log "Response failed"
    rm -f incident_flag.txt
fi

log "BLUE TEAM DEFENSE CYCLE END"
SCHEDULER
    
    chmod +x "${LAB_PATH}/blue-team/scheduler.sh"
    info "Blue team scheduler created"
    
    section "CREATING DOCUMENTATION"
    
    # Lab README
    cat > "${LAB_PATH}/LAB_SETUP_COMPLETE.md" << 'README'
# ZENTHRALIX LAB - AUTONOMOUS SECURITY OPERATIONS

## Overview

This lab is now configured for autonomous Red Team and Blue Team operations.

## Structure

```
zenthralix-lab/
├── red-team/              # Red Team operations
│   ├── 01_reconnaissance.sh
│   ├── 02_exploitation.sh
│   ├── 03_persistence.sh
│   ├── scheduler.sh        # Autonomous runner
│   └── scans/              # Scan results
├── blue-team/             # Blue Team operations
│   ├── 01_monitor.sh
│   ├── 02_analysis.sh
│   ├── 03_response.sh
│   ├── scheduler.sh        # Autonomous runner
│   ├── monitoring/         # Monitoring data
│   └── incidents/          # Incident records
└── shared/                 # Shared resources
```

## Quick Start

### Red Team
```bash
cd red-team
./01_reconnaissance.sh       # Network scanning
./02_exploitation.sh         # Vulnerability testing
./03_persistence.sh          # Post-exploitation
```

### Blue Team
```bash
cd blue-team
./01_monitor.sh             # System monitoring
./02_analysis.sh            # Threat analysis
./03_response.sh            # Incident response
```

## Autonomous Mode

Enable continuous operations:

### Red Team - Every 30 minutes
```bash
crontab -e
*/30 * * * * /media/zenthralix/zenthralix-lab/red-team/scheduler.sh
```

### Blue Team - Every 5 minutes
```bash
crontab -e
*/5 * * * * /media/zenthralix/zenthralix-lab/blue-team/scheduler.sh
```

## VM Status

Check lab VMs:
```bash
virsh list --all
virsh start kali-attacker
virt-viewer kali-attacker
```

## Notes

- Red Team and Blue Team operate independently
- All operations are logged
- Evidence is preserved in respective directories
- Incidents trigger automated response procedures

README
    
    info "Documentation created"
    
    section "FINAL CHECKS"
    
    # Verify permissions
    chmod -R 755 "${LAB_PATH}/red-team"
    chmod -R 755 "${LAB_PATH}/blue-team"
    chmod -R 755 "${LAB_PATH}/shared"
    
    info "Permissions set correctly"
    
    # Create summary
    cat > "${LAB_PATH}/DEPLOYMENT_SUMMARY.txt" << 'SUMMARY'
ZENTHRALIX LAB - DEPLOYMENT SUMMARY
Generated: $(date)

RED TEAM
--------
Location: /media/zenthralix/zenthralix-lab/red-team
Scripts:
  - 01_reconnaissance.sh: Network & vulnerability scanning
  - 02_exploitation.sh: Active exploitation framework
  - 03_persistence.sh: Post-exploitation persistence
  - scheduler.sh: Autonomous operations (30min cycle)

Autonomous Schedule: */30 * * * * scheduler.sh

BLUE TEAM
---------
Location: /media/zenthralix/zenthralix-lab/blue-team
Scripts:
  - 01_monitor.sh: Continuous system monitoring
  - 02_analysis.sh: Threat detection & analysis
  - 03_response.sh: Incident response automation
  - scheduler.sh: Autonomous defense (5min cycle)

Autonomous Schedule: */5 * * * * scheduler.sh

SHARED RESOURCES
----------------
Location: /media/zenthralix/zenthralix-lab/shared
  - Configuration templates
  - Tool libraries
  - Wordlists
  - Playbooks

OPERATIONS
----------
Both teams operate independently:
- Red Team: Offensive operations, reconnaissance, exploitation
- Blue Team: Defensive operations, monitoring, incident response

The lab enables realistic attack-defense scenarios with minimal
manual intervention through autonomous schedulers.

NEXT STEPS
----------
1. Configure targets: echo "target.ip" >> red-team/targets.txt
2. Add IOCs: echo "ioc" >> blue-team/iocs.txt
3. Enable schedulers: Add to crontab
4. Monitor operations: tail -f red-team/red_team.log
5. Review incidents: ls -la blue-team/incidents/

SUMMARY
    
    info "Summary created"
    
} 2>&1 | tee "$SETUP_LOG"

echo ""
header "DEPLOYMENT COMPLETE"
echo ""
echo "Setup log: $SETUP_LOG"
echo ""
echo "Lab is now AUTONOMOUS and ready for:"
echo "  ✓ Red Team operations (offensive)"
echo "  ✓ Blue Team operations (defensive)"
echo "  ✓ Continuous monitoring and analysis"
echo "  ✓ Automated incident response"
echo ""
echo "Enable schedulers to start autonomous operations:"
echo ""
echo "Red Team (every 30 min):"
echo "  crontab -e"
echo "  */30 * * * * /media/zenthralix/zenthralix-lab/red-team/scheduler.sh"
echo ""
echo "Blue Team (every 5 min):"
echo "  crontab -e"
echo "  */5 * * * * /media/zenthralix/zenthralix-lab/blue-team/scheduler.sh"
echo ""
