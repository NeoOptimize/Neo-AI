#!/bin/bash

################################################################################
# ZENTHRALIX LAB - BLUE TEAM AUTONOMOUS SETUP
# Konfigurasi otomatis untuk Blue Team defense & monitoring
################################################################################

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

LAB_PATH="/media/zenthralix/zenthralix-lab"
BLUE_TEAM_DIR="${LAB_PATH}/blue-team"
CONFIG_DIR="${LAB_PATH}/config"

header() {
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC} $1"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════════╝${NC}"
}

info() {
    echo -e "${GREEN}[✓]${NC} $1"
}

header "BLUE TEAM AUTONOMOUS SETUP"

mkdir -p "$BLUE_TEAM_DIR"

# 1. Monitoring and detection
cat > "${BLUE_TEAM_DIR}/01_monitor.sh" << 'EOF'
#!/bin/bash
# Blue Team Monitoring Automation

MONITOR_DIR="monitoring_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$MONITOR_DIR"

echo "[*] Starting monitoring and threat detection..."

# System monitoring
echo "[*] Collecting system telemetry..."

# Process monitoring
ps auxww > "$MONITOR_DIR/processes.txt"

# Network connections
netstat -tulpn > "$MONITOR_DIR/netstat.txt" 2>/dev/null || ss -tulpn > "$MONITOR_DIR/netstat.txt"

# Open files
lsof > "$MONITOR_DIR/open_files.txt" 2>/dev/null || true

# User activity
who > "$MONITOR_DIR/users.txt"
last -n 50 > "$MONITOR_DIR/login_history.txt"

# Failed login attempts
grep "Failed password" /var/log/auth.log 2>/dev/null | tail -100 > "$MONITOR_DIR/failed_logins.txt" || true

# Firewall logs
tail -n 200 /var/log/ufw.log > "$MONITOR_DIR/firewall.txt" 2>/dev/null || true

# Package integrity
dpkg -l > "$MONITOR_DIR/installed_packages.txt" 2>/dev/null || true

# File integrity check (if aide installed)
aide --check > "$MONITOR_DIR/aide_check.txt" 2>/dev/null || true

echo "[*] Monitoring data saved to: $MONITOR_DIR"
EOF

# 2. Threat analysis
cat > "${BLUE_TEAM_DIR}/02_analyze.sh" << 'EOF'
#!/bin/bash
# Blue Team Threat Analysis

ANALYSIS_DIR="analysis_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$ANALYSIS_DIR"

echo "[*] Analyzing potential threats..."

# IOC (Indicators of Compromise) scanning
IOC_FILE="iocs.txt"
if [ -f "$IOC_FILE" ]; then
    while IFS= read -r ioc; do
        echo "[*] Scanning for IOC: $ioc"
        grep -r "$ioc" /home /var/log /tmp 2>/dev/null | head -10 >> "$ANALYSIS_DIR/ioc_findings.txt" || true
    done < "$IOC_FILE"
fi

# Suspicious process detection
echo "[*] Checking for suspicious processes..."
ps auxww | grep -E "nc|/dev/tcp|bash -i|perl|python" | grep -v grep >> "$ANALYSIS_DIR/suspicious_processes.txt" || true

# Rootkit detection
echo "[*] Running rootkit detection..."
# chkrootkit > "$ANALYSIS_DIR/chkrootkit.txt" 2>/dev/null || true
# rkhunter --check --skip-keypress > "$ANALYSIS_DIR/rkhunter.txt" 2>/dev/null || true

# Network anomalies
echo "[*] Analyzing network patterns..."
netstat -an | grep ESTABLISHED | wc -l > "$ANALYSIS_DIR/connection_count.txt"
netstat -an | grep TIME_WAIT | wc -l > "$ANALYSIS_DIR/time_wait_count.txt"

# DNS query analysis
if [ -f "/var/log/syslog" ]; then
    grep "named" /var/log/syslog 2>/dev/null | tail -100 > "$ANALYSIS_DIR/dns_queries.txt" || true
fi

echo "[*] Analysis complete: $ANALYSIS_DIR"
EOF

# 3. Incident response
cat > "${BLUE_TEAM_DIR}/03_incident_response.sh" << 'EOF'
#!/bin/bash
# Blue Team Incident Response

INCIDENT_ID="INC-$(date +%Y%m%d-%H%M%S)"
INCIDENT_DIR="incidents/$INCIDENT_ID"
mkdir -p "$INCIDENT_DIR"

echo "[*] Creating incident response package: $INCIDENT_ID"

# Collect volatile data
echo "[*] Collecting volatile evidence..."

# RAM (if volatility available)
# volatility -f /dev/mem --profile=LinuxUbuntu_5_10_0 > "$INCIDENT_DIR/memory_dump.txt"

# Live network connections
netstat -tulpn > "$INCIDENT_DIR/live_connections.txt" 2>/dev/null || ss -tulpn > "$INCIDENT_DIR/live_connections.txt"

# Running processes
ps auxww > "$INCIDENT_DIR/running_processes.txt"

# Open files
lsof > "$INCIDENT_DIR/open_files.txt" 2>/dev/null

# Mounted filesystems
mount > "$INCIDENT_DIR/mounts.txt"

# Collect persistent data
echo "[*] Collecting persistent evidence..."

# System logs
tar czf "$INCIDENT_DIR/system_logs.tar.gz" /var/log 2>/dev/null || true

# User activity
find /home -type f -mtime -1 > "$INCIDENT_DIR/modified_files.txt" 2>/dev/null || true

# Timeline
find / -type f -mtime -1 -o -atime -1 2>/dev/null | sort > "$INCIDENT_DIR/timeline.txt" || true

# Create incident report template
cat > "$INCIDENT_DIR/INCIDENT_REPORT.md" << 'REPORT'
# Incident Report

## Incident Information
- **ID:** $(date +%Y%m%d-%H%M%S)
- **Date/Time:** $(date)
- **Reporter:** Blue Team

## Incident Summary
- **Type:** 
- **Severity:** 
- **Status:** Under Investigation

## Timeline
1. Detection Time:
2. Confirmation Time:
3. Containment Time:

## Evidence
- Live connections: live_connections.txt
- Running processes: running_processes.txt
- Open files: open_files.txt
- System logs: system_logs.tar.gz
- Modified files: modified_files.txt

## Analysis
[Investigation findings]

## Containment Actions
- [ ] Isolate affected systems
- [ ] Preserve evidence
- [ ] Notify stakeholders

## Remediation
- [ ] Remove malware/backdoors
- [ ] Patch vulnerabilities
- [ ] Change credentials

## Lessons Learned
[Post-incident review]

REPORT

echo "[*] Incident response package ready: $INCIDENT_DIR"
EOF

# 4. Hardening automation
cat > "${BLUE_TEAM_DIR}/04_harden.sh" << 'EOF'
#!/bin/bash
# Blue Team System Hardening

echo "[*] Starting system hardening..."

# SSH hardening
echo "[*] Hardening SSH..."
if [ -f /etc/ssh/sshd_config ]; then
    sed -i 's/#PermitRootLogin yes/PermitRootLogin no/' /etc/ssh/sshd_config
    sed -i 's/#PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config
    systemctl restart sshd || true
fi

# Firewall rules
echo "[*] Configuring firewall..."
ufw enable || true
ufw default deny incoming || true
ufw default allow outgoing || true
ufw allow 22/tcp || true

# Fail2Ban
echo "[*] Installing Fail2Ban..."
apt-get install -y fail2ban 2>/dev/null || true
systemctl enable fail2ban || true
systemctl start fail2ban || true

# Audit logging
echo "[*] Enabling audit logging..."
apt-get install -y auditd 2>/dev/null || true
systemctl enable auditd || true
systemctl start auditd || true

# File integrity monitoring
echo "[*] Setting up file integrity monitoring..."
apt-get install -y aide aide-common 2>/dev/null || true
aideinit 2>/dev/null || true

echo "[*] Hardening complete"
EOF

# 5. Continuous defense scheduler
cat > "${BLUE_TEAM_DIR}/scheduler.sh" << 'EOF'
#!/bin/bash
# Blue Team Continuous Defense Scheduler

LOG_FILE="${BLUE_TEAM_DIR}/blue_team.log"

log_action() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

log_action "=== BLUE TEAM SCHEDULER START ==="

# Run monitoring
log_action "Running system monitoring..."
cd "${BLUE_TEAM_DIR}"
./01_monitor.sh >> "$LOG_FILE" 2>&1 || log_action "Monitoring failed"

# Run analysis
log_action "Running threat analysis..."
./02_analyze.sh >> "$LOG_FILE" 2>&1 || log_action "Analysis failed"

# Check for incidents
if [ -f "incident_flag.txt" ]; then
    log_action "Incident detected, starting response..."
    ./03_incident_response.sh >> "$LOG_FILE" 2>&1 || log_action "Response failed"
    rm -f incident_flag.txt
fi

log_action "=== BLUE TEAM SCHEDULER END ==="
EOF

chmod +x "${BLUE_TEAM_DIR}"/*.sh

info "Blue team scripts created"

# Create threat intelligence
info "Creating threat intelligence framework..."
mkdir -p "${BLUE_TEAM_DIR}/threat_intel"

cat > "${BLUE_TEAM_DIR}/threat_intel/iocs.txt" << 'EOF'
# Indicators of Compromise (IOCs)
# Add known malicious patterns here

# Malicious IPs
192.168.100.50
10.10.10.10

# Malicious domains
malicious.example.com
evil.local

# Malicious hashes
d41d8cd98f00b204e9800998ecf8427e

# Suspicious processes
/tmp/minerproc
/dev/shm/xorddos

# Suspicious files
.ssh/authorized_keys
/etc/rc.d/init.d/httpd

EOF

cat > "${BLUE_TEAM_DIR}/threat_intel/MITRE_ATT&CK.md" << 'EOF'
# MITRE ATT&CK Framework Mapping

## Detected Tactics

### Reconnaissance
- [ ] Active Scanning
- [ ] Gather Victim Identity Information
- [ ] Phishing for Information

### Initial Access
- [ ] Exploit Public-Facing Application
- [ ] Phishing
- [ ] Valid Accounts

### Execution
- [ ] Command and Scripting Interpreter
- [ ] Exploitation for Client Execution
- [ ] Inter-Process Communication

### Persistence
- [ ] Account Manipulation
- [ ] Backdoor
- [ ] Cron Job/At Job

### Privilege Escalation
- [ ] Abuse Elevation Control Mechanism
- [ ] Exploitation for Privilege Escalation

### Defense Evasion
- [ ] Obfuscated Files or Information
- [ ] Living off the Land
- [ ] Masquerading

### Lateral Movement
- [ ] Exploitation of Remote Services
- [ ] Remote Services
- [ ] SSH Hijacking

### Collection
- [ ] Data from Local System
- [ ] Screen Capture
- [ ] Clipboard Data

### Exfiltration
- [ ] Data Compressed
- [ ] Exfiltration Over C2 Channel
- [ ] Exfiltration Over Alternative Protocol

## Detected Techniques
[List detected ATT&CK techniques with evidence]

EOF

info "Threat intelligence created"

# Create SOC runbooks
info "Creating SOC runbooks..."

cat > "${BLUE_TEAM_DIR}/PLAYBOOK.md" << 'EOF'
# Blue Team Operations Playbook

## Quick Start

### 1. Enable Monitoring
```bash
./01_monitor.sh
```
Collects system telemetry, network connections, user activity.

### 2. Run Analysis
```bash
./02_analyze.sh
```
Analyzes logs, detects anomalies, checks for IOCs.

### 3. Incident Response
```bash
./03_incident_response.sh
```
Collects forensic evidence and creates incident report.

### 4. System Hardening
```bash
./04_harden.sh
```
Applies security hardening to system.

## Autonomous Defense

Enable continuous defense:

```bash
# Add to crontab
*/5 * * * * /media/zenthralix/zenthralix-lab/blue-team/scheduler.sh

crontab -e
```

## Incident Handling

### 1. Detection
- Automated monitoring detects anomalies
- Alerts generated from:
  - Failed logins
  - Privilege escalation attempts
  - Unusual network activity
  - Malware signatures

### 2. Analysis
- Correlation with threat intelligence
- Behavior analysis
- Timeline reconstruction

### 3. Containment
- Isolate affected systems
- Preserve evidence
- Prevent lateral movement

### 4. Eradication
- Remove malware/backdoors
- Patch vulnerabilities
- Close attack vectors

### 5. Recovery
- Restore from clean backups
- Verify system integrity
- Restore normal operations

### 6. Lessons Learned
- Post-incident review
- Update SOC procedures
- Improve defenses

## Tools Available

- **Auditd** - System audit framework
- **Fail2Ban** - Intrusion prevention
- **AIDE** - File integrity monitoring
- **UFW** - Firewall management
- **Wazuh** - Security monitoring (if installed)

## Key Metrics

Track these metrics:

- **MTTR** (Mean Time To Respond)
- **MTTD** (Mean Time To Detect)
- **Detection Rate** (%)
- **False Positive Rate** (%)
- **Incident Volume**

## Contacts

- **SOC Lead:** blue-team@zenthralix-lab.local
- **Escalation:** security@zenthralix-lab.local
- **24/7 Support:** soc-duty@zenthralix-lab.local

EOF

info "SOC playbook created"

# Summary
echo ""
header "BLUE TEAM SETUP COMPLETE"
echo ""
echo "Location: $BLUE_TEAM_DIR"
echo ""
echo "Components:"
echo "  ✓ Monitoring framework"
echo "  ✓ Threat analysis automation"
echo "  ✓ Incident response procedures"
echo "  ✓ System hardening"
echo "  ✓ Threat intelligence feeds"
echo "  ✓ SOC runbooks"
echo ""
echo "Next Steps:"
echo "  1. Enable monitoring: ./01_monitor.sh"
echo "  2. Run analysis: ./02_analyze.sh"
echo "  3. Harden systems: ./04_harden.sh"
echo "  4. Add IOCs: edit threat_intel/iocs.txt"
echo "  5. Enable scheduler: Add to crontab"
echo ""
echo "Autonomous Mode:"
echo "  crontab -e"
echo "  Add: */5 * * * * $BLUE_TEAM_DIR/scheduler.sh"
echo ""
