# NEO AI Voice Command - Quick Start Guide

## 🎤 Voice Commands Setup

NEO AI supports voice input for hands-free control. Here's how to get it working:

### Prerequisites
- 🎧 Microphone connected to your system
- 🌐 Internet connection (for Google Speech API)
- 🔊 Speakers/Headphones for output
- ✅ Ollama running in background

### Quick Start

#### Option 1: Clean Launcher (Recommended)
Suppresses audio system warnings:
```bash
bash ~/neo-ai/launch-neo-ai-clean.sh
```

#### Option 2: Standard Launcher
```bash
bash ~/neo-ai/launch-neo-ai.sh
```

#### Option 3: Daemon Mode
```bash
systemctl --user start neo-ai
# Then launch GUI
bash ~/neo-ai/launch-neo-ai.sh
```

### Using Voice Commands in NEO AI GUI

1. **Click "🎤 VOICE COMMAND"** button
2. **Wait for "LISTENING..." status** (red indicator)
3. **Speak clearly** into your microphone
4. **AI processes your voice** and responds

The voice indicator will show:
- 🎤 **READY** = Click to start listening
- 🔴 **LISTENING** = Recording your voice
- ⚙️ **PROCESSING** = Analyzing speech
- ✅ **Complete** = Ready for next command

### 🔧 Troubleshooting

#### Issue: "Listening timed out while waiting for phrase to start"
This means NEO AI can't hear your voice. Try:

1. **Check microphone is unmuted:**
   ```bash
   alsamixer
   ```
   Look for microphone levels, press M to unmute if muted

2. **Test microphone:**
   ```bash
   bash ~/neo-ai/audio-diagnostics.sh
   ```

3. **Ensure audio daemon is running:**
   ```bash
   pulseaudio --start
   ```

4. **Speak more loudly** and closer to microphone

#### Issue: "Could not understand audio"
- Background noise is too high
- Microphone quality is poor
- Internet connection issue (for Google API)

Try:
- Move away from noisy environments
- Speak clearly and slowly
- Check internet: `ping 8.8.8.8`

#### Issue: Microphone not detected
- Run diagnostics: `bash ~/neo-ai/audio-diagnostics.sh`
- Install audio drivers: `sudo apt install alsa-utils pulseaudio`
- Connect USB microphone if using one

### 📊 Understanding the Warnings

You may see these messages - **they are harmless:**
```
ALSA lib pcm_dsnoop.c:567:(snd_pcm_dsnoop_open) unable to open slave
ALSA lib pcm_dmix.c:1000:(snd_pcm_dmix_open) unable to open slave
Jack server is not running
HF_TOKEN not set
```

These are Linux audio system notices and don't prevent voice recognition from working.
Use **launch-neo-ai-clean.sh** to suppress them.

### 🎯 Voice Command Examples

```
"What is machine learning?"
"Write a Python function to sort an array"
"How do I install Python?"
"Explain quantum computing"
"Create a bash script to backup files"
```

### ⌨️ Alternative: Text Commands

If voice commands don't work, you can always use text input:
1. Type in the text field
2. Press **Enter** or click **SEND**
3. AI responds normally

### 🔗 Advanced: Connect Microphone

**USB Microphone:**
1. Plug in USB microphone
2. Run diagnostics: `audio-diagnostics.sh`
3. Check if detected in "Capture devices"
4. Restart NEO AI

**Network Microphone (Advanced):**
```bash
# Configure ALSA to use network microphone
# Edit: ~/.asoundrc
```

### 📱 Tips for Best Results

1. **Position microphone** 6-12 inches from mouth
2. **Avoid background noise** - close windows, silence notifications
3. **Speak clearly** - enunciate each word
4. **Use natural language** - talk like you're chatting
5. **Keep Ollama running** in background
6. **Check internet speed** - stable connection recommended

### 🔍 Detailed Diagnostics

For complete audio system analysis:
```bash
bash ~/neo-ai/audio-diagnostics.sh
```

This checks:
- ✅ ALSA audio library
- ✅ PulseAudio daemon
- ✅ Audio devices (speakers/mics)
- ✅ Microphone recording test
- ✅ Python audio libraries
- ✅ Internet connectivity

### 📚 More Information

- Voice Recognition: `Python speech_recognition library`
- Audio System: `ALSA (Advanced Linux Sound Architecture)`
- Speech API: `Google Cloud Speech-to-Text`
- Text-to-Speech: `Piper TTS (optional)`

### 💡 Quick Commands

```bash
# Start PulseAudio daemon
pulseaudio --start

# Test microphone
arecord -d 3 -f cd /tmp/test.wav && aplay /tmp/test.wav

# Check audio devices
aplay -l    # Playback devices
arecord -l  # Recording devices

# View Ollama models
curl http://localhost:11434/api/tags

# Check NEO AI daemon logs
journalctl --user -u neo-ai -f
```

---

**Version:** 2.0 NEO AI Edition  
**Last Updated:** May 7, 2026  
**Support:** Check README_NEO.md for detailed documentation
