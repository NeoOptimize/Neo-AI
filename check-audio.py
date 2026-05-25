#!/usr/bin/env python3
"""
NEO AI - Audio System Check
Quick Python script to verify audio setup without GUI
"""
import sys
import os
sys.path.insert(0, os.path.expanduser("~/neo-ai"))

print("\n" + "="*50)
print("NEO AI - Audio System Check")
print("="*50 + "\n")

# 1. Check speech_recognition library
print("1️⃣  Speech Recognition Library")
try:
    import speech_recognition as sr
    print("   ✅ speech_recognition loaded")
    
    # List microphones
    print("\n   📍 Available Microphones:")
    try:
        mics = sr.Microphone.list_microphone_indexes()
        for idx, mic in enumerate(mics):
            try:
                mic_obj = sr.Microphone(device_index=idx)
                print(f"      [{idx}] Available")
            except:
                print(f"      [{idx}] Not accessible")
    except:
        print("      Unable to detect microphones")
    
    # Test recognizer
    r = sr.Recognizer()
    print(f"\n   ⚙️  Recognizer Settings:")
    print(f"      Energy threshold: {r.energy_threshold}")
    print(f"      Dynamic energy: {r.dynamic_energy_threshold}")
    
except ImportError as e:
    print(f"   ❌ Error: {e}")
    print("   Install with: pip install SpeechRecognition")

# 2. Check Ollama
print("\n2️⃣  Ollama Integration")
try:
    import requests
    resp = requests.get("http://localhost:11434/api/tags", timeout=2)
    if resp.status_code == 200:
        data = resp.json()
        models = data.get('models', [])
        print(f"   ✅ Ollama is running ({len(models)} models)")
        if models:
            print("   📚 Available models:")
            for m in models[:3]:
                print(f"      - {m['name']}")
    else:
        print("   ❌ Ollama API error")
except Exception as e:
    print(f"   ⚠️  Ollama not running or not installed")
    print("   Start with: ollama serve &")

# 3. Check internet
print("\n3️⃣  Internet Connectivity")
try:
    import socket
    socket.create_connection(("8.8.8.8", 53), timeout=2)
    print("   ✅ Internet connection available")
except:
    print("   ❌ No internet connection")
    print("   Note: Voice recognition requires internet for Google API")

# 4. Check X11 display
print("\n4️⃣  Display Server")
if os.environ.get('DISPLAY'):
    print(f"   ✅ X11 Display: {os.environ.get('DISPLAY')}")
else:
    print("   ⚠️  No DISPLAY set - GUI will not work")

# 5. Memory and CPU
print("\n5️⃣  System Resources")
try:
    import psutil
    mem = psutil.virtual_memory()
    cpu = psutil.cpu_count()
    print(f"   RAM: {mem.available // (1024**2)} MB available")
    print(f"   CPU: {cpu} cores")
    if mem.available < 512 * 1024 * 1024:
        print("   ⚠️  Low memory (< 512 MB available)")
except:
    print("   Unable to check system resources")

print("\n" + "="*50)
print("✅ Diagnostics complete!")
print("\nNext steps:")
print("1. Run: bash ~/neo-ai/launch-neo-ai-clean.sh")
print("2. Click '🎤 VOICE COMMAND' in the GUI")
print("3. Speak clearly into your microphone")
print("\nIf voice doesn't work:")
print("  bash ~/neo-ai/audio-diagnostics.sh")
print("="*50 + "\n")
