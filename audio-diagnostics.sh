#!/bin/bash
# NEO AI Audio Diagnostics
# Check microphone and audio system configuration

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  N.E.O AI - Audio Diagnostics         ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}\n"

# 1. Check ALSA
echo -e "${BLUE}[1] ALSA Audio Library${NC}"
if lsmod | grep -q snd_hda_intel; then
    echo -e "${GREEN}✅ Audio kernel module (snd_hda_intel) loaded${NC}"
else
    echo -e "${YELLOW}⚠️  Audio kernel module not loaded${NC}"
fi

if command -v aplay &> /dev/null; then
    echo -e "${GREEN}✅ aplay (ALSA player) installed${NC}"
else
    echo -e "${RED}❌ aplay not found. Install: sudo apt install alsa-utils${NC}"
fi

# 2. Check PulseAudio
echo -e "\n${BLUE}[2] PulseAudio Audio Server${NC}"
if command -v pulseaudio &> /dev/null; then
    echo -e "${GREEN}✅ PulseAudio installed${NC}"
    if pgrep -x pulseaudio > /dev/null; then
        echo -e "${GREEN}✅ PulseAudio daemon running${NC}"
    else
        echo -e "${YELLOW}⚠️  PulseAudio not running. Start: pulseaudio --start${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  PulseAudio not installed (optional)${NC}"
fi

# 3. List audio devices
echo -e "\n${BLUE}[3] Audio Devices${NC}"
echo "Playback devices:"
aplay -l 2>/dev/null | grep "card\|device" || echo "  (none found)"

echo -e "\nCapture devices (microphones):"
arecord -l 2>/dev/null | grep "card\|device" || echo "  (none found)"

# 4. Check microphone
echo -e "\n${BLUE}[4] Microphone Test${NC}"
echo -e "${YELLOW}Recording 3 seconds... speak into microphone${NC}"
if arecord -d 3 -f cd -t wav /tmp/test_mic.wav 2>/dev/null; then
    SIZE=$(stat -f%z /tmp/test_mic.wav 2>/dev/null || stat -c%s /tmp/test_mic.wav 2>/dev/null)
    if [ "$SIZE" -gt 100000 ]; then
        echo -e "${GREEN}✅ Microphone recording successful (${SIZE} bytes)${NC}"
        # Try to play it back
        if aplay /tmp/test_mic.wav 2>/dev/null; then
            echo -e "${GREEN}✅ Playback successful${NC}"
        else
            echo -e "${YELLOW}⚠️  Playback failed (speakers may not be working)${NC}"
        fi
    else
        echo -e "${RED}❌ Microphone recording too small (${SIZE} bytes) - mic may not be working${NC}"
    fi
    rm -f /tmp/test_mic.wav
else
    echo -e "${RED}❌ Microphone recording failed${NC}"
fi

# 5. Python audio libraries
echo -e "\n${BLUE}[5] Python Audio Libraries${NC}"
VENV_PATH="$HOME/neo-ai/venv"
if [ -d "$VENV_PATH" ]; then
    source "$VENV_PATH/bin/activate"
    
    python3 -c "import speech_recognition" 2>/dev/null && \
        echo -e "${GREEN}✅ speech_recognition library installed${NC}" || \
        echo -e "${RED}❌ speech_recognition not installed${NC}"
    
    python3 -c "import sounddevice" 2>/dev/null && \
        echo -e "${GREEN}✅ sounddevice library installed${NC}" || \
        echo -e "${YELLOW}⚠️  sounddevice not installed (optional)${NC}"
    
    # Test speech recognition
    echo -e "\n${YELLOW}Testing Google Speech Recognition API...${NC}"
    python3 << 'EOF'
import speech_recognition as sr
try:
    r = sr.Recognizer()
    print("✅ Speech Recognition library loaded")
except Exception as e:
    print(f"❌ Error: {e}")
EOF
    
    deactivate 2>/dev/null || true
else
    echo -e "${RED}❌ Virtual environment not found${NC}"
fi

# 6. Network connectivity (for speech API)
echo -e "\n${BLUE}[6] Network Connectivity${NC}"
if ping -c 1 8.8.8.8 &> /dev/null; then
    echo -e "${GREEN}✅ Internet connection available (for Google Speech API)${NC}"
else
    echo -e "${YELLOW}⚠️  No internet connection (Voice input won't work)${NC}"
fi

# 7. Recommendations
echo -e "\n${BLUE}[7] Recommendations${NC}"
echo -e "${YELLOW}If voice commands are not working:${NC}"
echo "1. Run: pulseaudio --start"
echo "2. Ensure microphone is unmuted: alsamixer"
echo "3. Test microphone: arecord -d 3 -f cd /tmp/test.wav && aplay /tmp/test.wav"
echo "4. Check internet connection for Google Speech API"
echo "5. Restart NEO AI application: bash ~/neo-ai/launch-neo-ai-clean.sh"
echo ""
echo -e "${GREEN}For more help, run NEO AI and use text input instead of voice${NC}"
