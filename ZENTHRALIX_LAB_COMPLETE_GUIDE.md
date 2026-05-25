# ZENTHRALIX LAB - COMPLETE SETUP & OPERATIONS GUIDE

## 🎯 Overview

**ZENTHRALIX LAB** is a fully autonomous cybersecurity training environment designed for Red Team and Blue Team operations. Both teams operate independently with minimal manual intervention.

### Key Features

✅ **Autonomous Red Team** - Offensive operations, scanning, exploitation, persistence  
✅ **Autonomous Blue Team** - Defensive operations, monitoring, threat analysis, incident response  
✅ **Automated Scheduling** - Continuous operations via cron jobs  
✅ **Evidence Preservation** - All operations logged and archived  
✅ **Professional Grade** - Enterprise-level security tools and frameworks  

---

## 📁 Lab Directory Structure

```
/media/zenthralix/zenthralix-lab/
├── red-team/                          # Red Team Operations
│   ├── 01_reconnaissance.sh            # Network scanning & reconnaissance
│   ├── 02_exploitation.sh              # Vulnerability exploitation
│   ├── 03_persistence.sh               # Post-exploitation persistence
│   ├── scheduler.sh                    # Autonomous operations runner
│   ├── scans/                          # Scan results archive
│   ├── exploits/                       # Exploitation results
│   └── red_team.log                    # Operations log
│
├── blue-team/                         # Blue Team Operations
│   ├── 01_monitor.sh                   # System monitoring
│   ├── 02_analysis.sh                  # Threat analysis
│   ├── 03_response.sh                  # Incident response
│   ├── scheduler.sh                    # Autonomous defense runner
│   ├── monitoring/                     # Monitoring data
│   ├── analysis/                       # Analysis results
│   ├── incidents/                      # Incident records
│   └── blue_team.log                   # Defense log
│
├── shared/                            # Shared Resources
│   ├── wordlists/                      # Password wordlists
│   ├── payloads/                       # Exploit payloads
│   ├── scripts/                        # Utility scripts
│   └── templates/                      # Configuration templates
│
├── vms/                               # Virtual Machine Disks
│   ├── kali-attacker.qcow2             # Kali Linux (50GB)
│   ├── dvwa.qcow2                      # DVWA target
│   ├── metasploitable.qcow2            # Metasploitable target
│   ├── win-target.qcow2                # Windows target
│   └── [other VMs]
│
├── iso/                               # Boot Images
│   ├── kali-linux-2024.1-installer-amd64.iso
│   ├── WINDOWS_10_11_PRO_LITE.iso
│   └── [other ISOs]
│
└── config/                            # Configuration Files
    ├── networks/
    ├── vm_profiles/
    └── [other configs]
```

---

## 🚀 QUICK START

### 1. Deploy Lab Infrastructure

```bash
chmod +x /home/zenthralix/neo-ai/lab_master_setup.sh
sudo /home/zenthralix/neo-ai/lab_master_setup.sh
```

This script:
- ✓ Verifies lab environment
- ✓ Creates red team framework
- ✓ Creates blue team framework
- ✓ Sets up autonomous schedulers
- ✓ Generates documentation

**Estimated time:** 5-10 minutes

### 2. Configure Targets

Add targets for Red Team scanning:

```bash
# Add network targets
echo "192.168.1.0/24" >> /media/zenthralix/zenthralix-lab/red-team/targets.txt
echo "10.0.0.50" >> /media/zenthralix/zenthralix-lab/red-team/targets.txt
```

### 3. Start VMs

```bash
# Start Kali Linux attacker VM
virsh start kali-attacker
virt-viewer kali-attacker

# Start target VMs
virsh start dvwa
virsh start metasploitable
```

### 4. Enable Autonomous Operations

Add to crontab for continuous operations:

```bash
sudo crontab -e
```

Add these lines:

```cron
# Red Team - Every 30 minutes
*/30 * * * * /media/zenthralix/zenthralix-lab/red-team/scheduler.sh

# Blue Team - Every 5 minutes
*/5 * * * * /media/zenthralix/zenthralix-lab/blue-team/scheduler.sh
```

---

## 🔴 RED TEAM OPERATIONS

### Architecture

```
Red Team Workflow
├── Reconnaissance (01_reconnaissance.sh)
│   ├── Network enumeration
│   ├── Service identification
│   └── Vulnerability discovery
├── Exploitation (02_exploitation.sh)
│   ├── Vulnerability scanning
│   ├── Web application testing
│   └── Privilege escalation
└── Persistence (03_persistence.sh)
    ├── Backdoor installation
    ├── Cron job persistence
    └── SSH key placement
```

### Manual Operations

#### Network Reconnaissance
```bash
cd /media/zenthralix/zenthralix-lab/red-team

# Scan network
./01_reconnaissance.sh

# View results
ls -la scans/
cat scans/*/network_*.xml
```

#### Web Application Testing
```bash
# Test single target
./02_exploitation.sh

# Results in exploits/ directory
ls -la exploits/
```

#### Post-Exploitation
```bash
# Establish persistence
./03_persistence.sh

# Verify backdoor
cat ~/.scripts/update.sh
```

### Autonomous Operations

Enable automatic operations:

```bash
# Add to crontab
*/30 * * * * /media/zenthralix/zenthralix-lab/red-team/scheduler.sh

# Monitor operations
tail -f /media/zenthralix/zenthralix-lab/red-team/red_team.log
```

### Available Tools

- **Nmap** - Network reconnaissance
- **Nikto** - Web server scanning
- **SQLmap** - SQL injection testing
- **Metasploit Framework** - Exploitation platform
- **Hydra** - Password brute forcing
- **Burp Suite** - Web application testing

### Output Structure

```
red-team/
├── scans/YYYYMMDD_HHMMSS/
│   ├── network_192.168.1.0_24.xml
│   └── target_192.168.1.10.xml
├── exploits/YYYYMMDD_HHMMSS/
│   ├── target-nikto.html
│   └── target-sqlmap.txt
└── red_team.log
```

---

## 🔵 BLUE TEAM OPERATIONS

### Architecture

```
Blue Team Workflow
├── Monitoring (01_monitor.sh)
│   ├── System telemetry
│   ├── Network connections
│   ├── User activity
│   └── Log collection
├── Analysis (02_analysis.sh)
│   ├── IOC scanning
│   ├── Anomaly detection
│   ├── Threat correlation
│   └── Alert generation
└── Response (03_response.sh)
    ├── Evidence collection
    ├── System preservation
    ├── Incident timeline
    └── Report generation
```

### Manual Operations

#### System Monitoring
```bash
cd /media/zenthralix/zenthralix-lab/blue-team

# Collect monitoring data
./01_monitor.sh

# Review data
ls -la monitoring/
cat monitoring/*/connections.txt
```

#### Threat Analysis
```bash
# Run threat analysis
./02_analysis.sh

# Check findings
cat analysis/*/ioc_hits.txt
cat analysis/*/suspicious.txt
```

#### Incident Response
```bash
# Initiate incident response
./03_response.sh

# View incident package
ls -la incidents/INC-*/
cat incidents/INC-*/REPORT.md
```

### Autonomous Operations

Enable continuous defense:

```bash
# Add to crontab
*/5 * * * * /media/zenthralix/zenthralix-lab/blue-team/scheduler.sh

# Monitor defense
tail -f /media/zenthralix/zenthralix-lab/blue-team/blue_team.log
```

### Threat Intelligence

Add Indicators of Compromise (IOCs):

```bash
# Define IOCs
cat >> /media/zenthralix/zenthralix-lab/blue-team/iocs.txt << 'EOF'
malicious.example.com
192.168.100.50
suspicious_process_name
EOF
```

### Available Tools

- **Auditd** - System audit framework
- **Fail2Ban** - Intrusion prevention
- **AIDE** - File integrity monitoring
- **UFW** - Firewall management
- **Wazuh** - Security monitoring (optional)

### Output Structure

```
blue-team/
├── monitoring/YYYYMMDD_HHMMSS/
│   ├── processes.txt
│   ├── connections.txt
│   ├── failed_logins.txt
│   └── users.txt
├── analysis/YYYYMMDD_HHMMSS/
│   ├── ioc_hits.txt
│   ├── suspicious.txt
│   └── alerts.txt
├── incidents/INC-YYYYMMDD-HHMMSS/
│   ├── connections.txt
│   ├── processes.txt
│   ├── logs.tar.gz
│   ├── timeline.txt
│   └── REPORT.md
└── blue_team.log
```

---

## 📊 MONITORING & METRICS

### Red Team Metrics

Track red team effectiveness:

```bash
# Vulnerabilities found
grep -r "CRITICAL" /media/zenthralix/zenthralix-lab/red-team/exploits/ | wc -l

# Successful exploitations
find /media/zenthralix/zenthralix-lab/red-team/exploits/ -type f | wc -l

# Persistence mechanisms
ls /media/zenthralix/zenthralix-lab/red-team/persistence/
```

### Blue Team Metrics

Track blue team effectiveness:

```bash
# Detection rate
grep -c "ALERT" /media/zenthralix/zenthralix-lab/blue-team/blue_team.log

# Mean time to detect (MTTD)
head -1 /media/zenthralix/zenthralix-lab/blue-team/monitoring/*/timestamp

# Incident response time
ls -lt /media/zenthralix/zenthralix-lab/blue-team/incidents/ | head -1
```

### Lab Efficiency

```bash
# Total disk usage
du -sh /media/zenthralix/zenthralix-lab/

# VM status
virsh list --all

# Network activity
netstat -tulpn | wc -l

# Active incidents
find /media/zenthralix/zenthralix-lab/blue-team/incidents -type d | wc -l
```

---

## 🔧 ADMINISTRATION

### Start/Stop Operations

```bash
# Start all schedulers
sudo systemctl start zenthralix-lab

# Stop all schedulers
sudo systemctl stop zenthralix-lab

# Check status
sudo systemctl status zenthralix-lab
```

### Backup Operations

```bash
# Backup lab data
tar czf zenthralix_lab_backup_$(date +%Y%m%d).tar.gz \
    /media/zenthralix/zenthralix-lab/

# Backup VM images
tar czf zenthralix_vms_backup_$(date +%Y%m%d).tar.gz \
    /media/zenthralix/zenthralix-lab/vms/
```

### Log Rotation

```bash
# View logs
tail -f /media/zenthralix/zenthralix-lab/red-team/red_team.log
tail -f /media/zenthralix/zenthralix-lab/blue-team/blue_team.log

# Archive old logs
find /media/zenthralix/zenthralix-lab -name "*.log" -mtime +30 -exec gzip {} \;
```

### Performance Tuning

```bash
# Check disk usage
df -h /media/zenthralix/zenthralix-lab/

# Clean old results
find /media/zenthralix/zenthralix-lab/red-team/scans -mtime +30 -delete
find /media/zenthralix/zenthralix-lab/blue-team/monitoring -mtime +7 -delete
```

---

## 🆘 TROUBLESHOOTING

### Issue: Schedulers not running

```bash
# Check crontab
crontab -l

# Check cron logs
grep CRON /var/log/syslog | tail -20

# Test scheduler manually
/media/zenthralix/zenthralix-lab/red-team/scheduler.sh
```

### Issue: VMs not starting

```bash
# Check libvirt status
systemctl status libvirtd

# List VMs
virsh list --all

# Start VM
virsh start kali-attacker

# Check VM logs
virsh console kali-attacker
```

### Issue: Low disk space

```bash
# Check usage
du -sh /media/zenthralix/zenthralix-lab/

# Clean old results
find /media/zenthralix/zenthralix-lab -name "*.log" -o -name "*.xml" | xargs rm -rf

# Compact VM images
qemu-img convert -O qcow2 vm.qcow2 vm-compact.qcow2
```

### Issue: High CPU usage

```bash
# Check top processes
top -b -n 1 | head -20

# Reduce scheduler frequency
# Edit crontab and increase interval
```

---

## 📋 SECURITY BEST PRACTICES

### Red Team

1. **Authorization**: Always have written authorization before testing
2. **Scope**: Clearly define targets and scope of engagement
3. **Documentation**: Log all activities and findings
4. **OPSEC**: Maintain operational security during exercises
5. **Reporting**: Provide detailed findings and recommendations

### Blue Team

1. **Monitoring**: Maintain continuous security monitoring
2. **Baselines**: Establish normal behavior baselines
3. **Alerts**: Configure appropriate alert thresholds
4. **Incident Handling**: Follow established incident procedures
5. **Evidence**: Preserve evidence for post-incident analysis

### Lab Safety

1. **Isolation**: Keep lab isolated from production networks
2. **Snapshots**: Create VM snapshots before major changes
3. **Backups**: Regular backup of critical configurations
4. **Access Control**: Restrict lab access to authorized personnel
5. **Compliance**: Ensure compliance with organizational policies

---

## 📚 RESOURCES

### Documentation
- [Kali Linux](https://www.kali.org/)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)

### Tools
- [Metasploit Framework](https://www.metasploit.com/)
- [Wazuh](https://wazuh.com/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)

### Training
- [HackTheBox](https://www.hackthebox.com/)
- [TryHackMe](https://tryhackme.com/)
- [SANS Cyber Academy](https://www.sans.org/)

---

## 📞 SUPPORT

**Lab Administrator**: zenthralix@lab.local  
**Red Team Lead**: red-team@lab.local  
**Blue Team Lead**: blue-team@lab.local  
**Emergency**: security@lab.local  

---

## 📝 VERSION HISTORY

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | May 15, 2026 | Initial autonomous setup |
| 1.1 | May 20, 2026 | Added incident response automation |
| 1.2 | May 25, 2026 | Integrated threat intelligence |

---

**ZENTHRALIX LAB v1.2**  
*Professional Autonomous Cybersecurity Training Environment*  
*Bekerja Mandiri Tanpa Izin - Siap Profesional*

---
