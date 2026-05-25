#!/bin/bash

################################################################################
# ZENTHRALIX LAB - QUICK DEPLOYMENT
# One-command setup for complete autonomous lab
################################################################################

set -e

LAB_PATH="/media/zenthralix/zenthralix-lab"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}"
cat << 'BANNER'
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║     ZENTHRALIX LAB - AUTONOMOUS DEPLOYMENT               ║
║     Red Team & Blue Team Professional Setup              ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
BANNER
echo -e "${NC}"

# Menu
echo ""
echo "Select deployment option:"
echo ""
echo "  1) View Complete Guide"
echo "  2) View Setup Scripts Available"
echo "  3) Quick Start Instructions"
echo "  4) Deploy Master Setup (requires sudo)"
echo "  5) Manual Component Setup"
echo ""

read -p "Choose (1-5): " choice

case $choice in
    1)
        # Show guide
        if [ -f "${SCRIPT_DIR}/ZENTHRALIX_LAB_COMPLETE_GUIDE.md" ]; then
            less "${SCRIPT_DIR}/ZENTHRALIX_LAB_COMPLETE_GUIDE.md"
        else
            echo "Guide not found: ${SCRIPT_DIR}/ZENTHRALIX_LAB_COMPLETE_GUIDE.md"
        fi
        ;;
    2)
        # List scripts
        echo ""
        echo -e "${GREEN}Available Setup Scripts:${NC}"
        echo ""
        echo "1. setup_red_team.sh - Red Team framework"
        echo "   Creates: reconnaissance, exploitation, persistence scripts"
        echo ""
        echo "2. setup_blue_team.sh - Blue Team framework"
        echo "   Creates: monitoring, analysis, incident response scripts"
        echo ""
        echo "3. lab_master_setup.sh - Complete deployment"
        echo "   Deploys both red and blue team, all schedulers"
        echo ""
        echo "4. lab_audit.sh - Complete lab audit"
        echo "   Generates comprehensive audit report"
        echo ""
        echo -e "${YELLOW}To run:${NC}"
        echo "  chmod +x script_name.sh"
        echo "  sudo ./script_name.sh"
        echo ""
        ;;
    3)
        # Quick start
        echo ""
        echo -e "${GREEN}QUICK START GUIDE${NC}"
        echo ""
        echo "Step 1: Make scripts executable"
        echo "  chmod +x ${SCRIPT_DIR}/*.sh"
        echo ""
        echo "Step 2: Deploy lab infrastructure"
        echo "  sudo ${SCRIPT_DIR}/lab_master_setup.sh"
        echo ""
        echo "Step 3: Configure targets"
        echo "  echo '192.168.1.0/24' >> ${LAB_PATH}/red-team/targets.txt"
        echo ""
        echo "Step 4: Start VMs"
        echo "  virsh start kali-attacker"
        echo "  virt-viewer kali-attacker"
        echo ""
        echo "Step 5: Enable autonomous operations"
        echo "  sudo crontab -e"
        echo "  Add: */30 * * * * ${LAB_PATH}/red-team/scheduler.sh"
        echo "  Add: */5 * * * * ${LAB_PATH}/blue-team/scheduler.sh"
        echo ""
        echo "Step 6: Monitor operations"
        echo "  tail -f ${LAB_PATH}/red-team/red_team.log"
        echo "  tail -f ${LAB_PATH}/blue-team/blue_team.log"
        echo ""
        ;;
    4)
        # Deploy master
        echo ""
        echo -e "${YELLOW}MASTER DEPLOYMENT${NC}"
        echo ""
        if [ -f "${SCRIPT_DIR}/lab_master_setup.sh" ]; then
            chmod +x "${SCRIPT_DIR}/lab_master_setup.sh"
            echo -e "${GREEN}Starting deployment...${NC}"
            echo ""
            sudo "${SCRIPT_DIR}/lab_master_setup.sh"
        else
            echo "lab_master_setup.sh not found!"
        fi
        ;;
    5)
        # Manual setup
        echo ""
        echo -e "${GREEN}MANUAL COMPONENT SETUP${NC}"
        echo ""
        echo "Choose component to setup:"
        echo "  1) Red Team"
        echo "  2) Blue Team"
        echo "  3) Lab Audit"
        echo ""
        read -p "Choose (1-3): " comp
        
        case $comp in
            1)
                if [ -f "${SCRIPT_DIR}/setup_red_team.sh" ]; then
                    chmod +x "${SCRIPT_DIR}/setup_red_team.sh"
                    echo "Setting up Red Team framework..."
                    "${SCRIPT_DIR}/setup_red_team.sh"
                fi
                ;;
            2)
                if [ -f "${SCRIPT_DIR}/setup_blue_team.sh" ]; then
                    chmod +x "${SCRIPT_DIR}/setup_blue_team.sh"
                    echo "Setting up Blue Team framework..."
                    "${SCRIPT_DIR}/setup_blue_team.sh"
                fi
                ;;
            3)
                if [ -f "${SCRIPT_DIR}/lab_audit.sh" ]; then
                    chmod +x "${SCRIPT_DIR}/lab_audit.sh"
                    echo "Running lab audit..."
                    sudo "${SCRIPT_DIR}/lab_audit.sh"
                fi
                ;;
            *)
                echo "Invalid choice"
                ;;
        esac
        ;;
    *)
        echo "Invalid choice"
        ;;
esac

echo ""
