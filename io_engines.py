#!/usr/bin/env python3
"""NEO STT & TTS engines."""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import numpy as np
import sounddevice as sd
import soundfile as sf

from config import Config

config = Config()


# ─────────────────────────────────────────────────────────────
# STT — Whisper.cpp
# ─────────────────────────────────────────────────────────────
class STT:
    """Speech-to-Text via whisper.cpp subprocess."""

    @staticmethod
    def listen(seconds: int = None) -> Optional[str]:
        secs = seconds or config.LISTEN_SECONDS
        print(f"🎤 Mendengarkan selama {secs}s... (Ctrl+C untuk skip)")
        try:
            audio = sd.rec(
                int(config.SAMPLE_RATE * secs),
                samplerate=config.SAMPLE_RATE,
                channels=1,
                dtype=np.float32,
            )
            sd.wait()

            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                sf.write(tmp.name, audio, config.SAMPLE_RATE)
                wav_path = tmp.name

            result = subprocess.run(
                [
                    config.WHISPER_PATH,
                    "-m", config.WHISPER_MODEL,
                    "-f", wav_path,
                    "--no-timestamps",
                    "-l", "auto",
                ],
                capture_output=True,
                text=True,
            )
            os.unlink(wav_path)

            text = result.stdout.strip()
            if text:
                print(f"🗣️  Didengar: {text}")
                return text.lower()
        except KeyboardInterrupt:
            print("\n⏩ Skip STT.")
        except FileNotFoundError:
            print("⚠️  whisper.cpp tidak ditemukan — gunakan mode teks.")
        except Exception as e:
            print(f"STT error: {e}")
        return None

    @staticmethod
    def text_input() -> str:
        try:
            return input("💬 > ").strip()
        except (KeyboardInterrupt, EOFError):
            return "exit"


# ─────────────────────────────────────────────────────────────
# TTS — Piper
# ─────────────────────────────────────────────────────────────
class TTS:
    """Text-to-Speech via Piper (offline neural TTS)."""

    def __init__(self):
        self._voice_id = None
        self._voice_en = None
        self._load_voices()

    def _load_voices(self):
        try:
            from piper import PiperVoice
            if config.PIPER_VOICE_ID.exists():
                self._voice_id = PiperVoice.load(config.PIPER_VOICE_ID)
            if config.PIPER_VOICE_EN.exists():
                self._voice_en = PiperVoice.load(config.PIPER_VOICE_EN)
        except ImportError:
            print("⚠️  piper-tts tidak terpasang — TTS dinonaktifkan.")
        except Exception as e:
            print(f"TTS load error: {e}")

    def speak(self, text: str, lang: str = "id"):
        voice = self._voice_id if lang == "id" else self._voice_en
        if voice is None:
            print(f"🔇 TTS ({lang}): {text}")
            return
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                wav_path = tmp.name
            audio = voice.synthesize(text)
            sf.write(wav_path, audio, voice.sample_rate)
            subprocess.run(["aplay", "-q", wav_path], check=True)
            os.unlink(wav_path)
        except Exception as e:
            print(f"TTS speak error: {e}")
