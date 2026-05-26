#!/usr/bin/env python3
"""NEO Configuration"""

import os
from pathlib import Path

class Config:
    # Ollama / LLM
    OLLAMA_URL        = "http://localhost:11434/v1"
    LLM_MODEL         = os.getenv("NEO_MODEL", "neo-light:latest")
    LLM_TEMPERATURE   = 0.1
    LLM_CTX_WINDOW    = 10  # keep last N messages

    # Whisper.cpp
    WHISPER_PATH  = os.getenv("WHISPER_PATH",  "/tmp/whisper.cpp/main")
    WHISPER_MODEL = os.getenv("WHISPER_MODEL", "/tmp/whisper.cpp/models/ggml-tiny.en.bin")

    # Piper TTS voices
    PIPER_VOICE_EN = Path(os.getenv(
        "PIPER_VOICE_EN",
        "~/.local/share/piper-voices/en_US-lessac-medium.onnx"
    )).expanduser()
    PIPER_VOICE_ID = Path(os.getenv(
        "PIPER_VOICE_ID",
        "~/.local/share/piper-voices/id_ID-henry-medium.onnx"
    )).expanduser()

    # Audio
    SAMPLE_RATE        = 16000
    LISTEN_SECONDS     = 5
    LISTEN_KEYWORDS    = ["neo", "hey neo", "neo ai"]

    # Safety
    DANGEROUS_PATTERNS = [
        "rm -rf /", "rm -rf /*", "format", "dd if=",
        "mkfs", "shred", "> /dev/sda",
        "shutdown -h now", "reboot", "poweroff",
        "passwd", "userdel", "chroot",
    ]
    CONFIRM_PATTERNS   = ["sudo ", "apt ", "dpkg ", "systemctl "]

    # Paths
    NEO_HOME   = Path("~/.neo").expanduser()
    LOG_DIR    = NEO_HOME / "logs"
    ENV_FILE   = NEO_HOME / ".env"
