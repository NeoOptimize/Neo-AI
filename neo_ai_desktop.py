#!/usr/bin/env python3
"""
NEO AI - J.A.R.V.I.S HUD INTERFACE
A highly advanced, holographic heads-up display.
"""
import os
import sys
import threading
import time
import queue
import math
import requests
from datetime import datetime
import customtkinter as ctk
from PIL import Image, ImageDraw
import speech_recognition as sr
import warnings
import psutil

warnings.filterwarnings('ignore', category=DeprecationWarning)
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

import io
old_stderr = sys.stderr
sys.stderr = io.StringIO()
stderr_fd = 2
save_stderr = None
null_fd = None
try:
    null_fd = os.open(os.devnull, os.O_WRONLY)
    save_stderr = os.dup(stderr_fd)
    os.dup2(null_fd, stderr_fd)
except Exception:
    pass

try:
    import piper_tts
    HAS_PIPER = True
except:
    HAS_PIPER = False

sys.path.insert(0, os.path.expanduser("~/neo-ai"))
try:
    from memory import NEOMemory
    from brain_v2 import CGCAgent
except ImportError:
    class NEOMemory: 
        def store(self, exp): pass
        def query(self, q, n=5): return []
    class CGCAgent:
        def __init__(self, m): pass
        def chat(self, t): return f"[Simulated Response] {t}"
        def run(self, g, d): return f"Simulated execution..."

if save_stderr is not None and null_fd is not None:
    try:
        os.dup2(save_stderr, stderr_fd)
        os.close(null_fd)
        os.close(save_stderr)
    except Exception:
        pass
sys.stderr = old_stderr

# J.A.R.V.I.S HUD THEME
COLOR_BG = "#020304"           # Pitch black with slight blue tint
COLOR_HUD_PANEL = "#050A11"    # Deep space panel
COLOR_ACCENT = "#00F0FF"       # Holographic Cyan
COLOR_WARN = "#FF9900"         # Holographic Orange
COLOR_DANGER = "#FF0033"       # Laser Red
COLOR_TEXT_DIM = "#006C7A"     # Dim Cyan
FONT_TERMINAL = ("Courier", 12)
FONT_HEADER = ("Orbitron", 14, "bold") if "Orbitron" in ctk.CTkFont().cget("family") else ("Courier", 14, "bold")
FONT_TITLE = ("Orbitron", 22, "bold") if "Orbitron" in ctk.CTkFont().cget("family") else ("Courier", 22, "bold")

class HUDCore:
    """Generates the animated Arc Reactor / J.A.R.V.I.S Core"""
    def __init__(self, size=260):
        self.size = size
        self.counter = 0

    def get_frame(self, state="idle"):
        self.counter += 1
        img = Image.new("RGBA", (self.size, self.size), (2, 3, 4, 255))
        draw = ImageDraw.Draw(img)
        cx = self.size // 2
        cy = self.size // 2

        if state == "listening":
            spd, amp, c_color = 4.0, 15, COLOR_DANGER
        elif state == "processing":
            spd, amp, c_color = 6.0, 8, COLOR_WARN
        else:
            spd, amp, c_color = 1.0, 5, COLOR_ACCENT

        def hex_to_rgba(h, alpha):
            h = h.lstrip('#')
            return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (alpha,)

        color_bright = hex_to_rgba(c_color, 255)
        color_glow = hex_to_rgba(c_color, 60)
        color_grid = hex_to_rgba(COLOR_TEXT_DIM, 40)

        # Background Grid Rings
        for r in [50, 75, 100, 125]:
            draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=color_grid, width=1)
        
        # Crosshairs
        offset = 125
        draw.line([cx, cy-offset, cx, cy-40], fill=color_grid, width=1)
        draw.line([cx, cy+40, cx, cy+offset], fill=color_grid, width=1)
        draw.line([cx-offset, cy, cx-40, cy], fill=color_grid, width=1)
        draw.line([cx+40, cy, cx+offset, cy], fill=color_grid, width=1)

        pulse = math.sin(self.counter * 0.1 * spd) * amp + 35

        # Inner Glowing Core
        r_pulse = int(pulse)
        draw.ellipse([cx-r_pulse, cy-r_pulse, cx+r_pulse, cy+r_pulse], fill=color_glow, outline=color_bright, width=2)
        draw.ellipse([cx-8, cy-8, cx+8, cy+8], fill=color_bright)

        # Rotating Arc Segments
        arc_r = 65
        start_angle = (self.counter * 2 * spd) % 360
        draw.arc([cx-arc_r, cy-arc_r, cx+arc_r, cy+arc_r], start=start_angle, end=start_angle+90, fill=color_bright, width=4)
        draw.arc([cx-arc_r, cy-arc_r, cx+arc_r, cy+arc_r], start=start_angle+180, end=start_angle+270, fill=color_bright, width=4)

        # Outer Data Ring (Segmented dashes)
        ring_r = 110
        for i in range(0, 360, 12):
            if i % 24 == 0: continue
            angle = math.radians(i - self.counter * spd)
            x1 = cx + (ring_r-5) * math.cos(angle)
            y1 = cy + (ring_r-5) * math.sin(angle)
            x2 = cx + (ring_r+5) * math.cos(angle)
            y2 = cy + (ring_r+5) * math.sin(angle)
            draw.line([x1, y1, x2, y2], fill=color_bright, width=2)

        return ctk.CTkImage(img, size=(self.size, self.size))


class NeoNeoHUD(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("N.E.O // TACTICAL HUD")
        self.geometry("1280x800")
        self.configure(fg_color=COLOR_BG)
        ctk.set_appearance_mode("dark")
        
        try:
            self.attributes("-alpha", 0.92)
        except Exception:
            pass

        self.is_listening = False
        self.is_processing = False
        self.response_queue = queue.Queue()
        self.core_gen = HUDCore()
        
        self._init_backend()
        self._setup_layout()
        
        threading.Thread(target=self._response_handler, daemon=True).start()
        threading.Thread(target=self._animator, daemon=True).start()
        threading.Thread(target=self._monitor_sys, daemon=True).start()
        
    def _init_backend(self):
        try:
            resp = requests.get("http://localhost:11434/api/tags", timeout=2)
            self.ollama_ready = resp.status_code == 200
            self.ollama_models = [m['name'] for m in resp.json().get('models', [])]
        except:
            self.ollama_ready = False
            self.ollama_models = []
            
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 400
        self.audio_available = False
        try:
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            self.audio_available = True
        except Exception as e:
            self.microphone = None
            
        self.memory = NEOMemory()
        self.agent = CGCAgent(self.memory)

    def _setup_layout(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # ---- LEFT PANEL: SYSTEM TELEMETRY ----
        left_panel = ctk.CTkFrame(self, fg_color=COLOR_HUD_PANEL, border_width=1, border_color=COLOR_TEXT_DIM, corner_radius=0)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        ctk.CTkLabel(left_panel, text="SYS.TELEMETRY", font=FONT_HEADER, text_color=COLOR_ACCENT).pack(pady=15)
        
        # CPU
        ctk.CTkLabel(left_panel, text="[CPU LOAD]", font=FONT_TERMINAL, text_color=COLOR_TEXT_DIM).pack(anchor="w", padx=15, pady=(10, 0))
        self.lbl_cpu = ctk.CTkLabel(left_panel, text="00.0%", font=FONT_TERMINAL, text_color=COLOR_ACCENT)
        self.lbl_cpu.pack(anchor="w", padx=15)
        self.bar_cpu = ctk.CTkProgressBar(left_panel, progress_color=COLOR_ACCENT, fg_color=COLOR_BG, height=4)
        self.bar_cpu.pack(fill="x", padx=15, pady=5)
        self.bar_cpu.set(0)
        
        # RAM
        ctk.CTkLabel(left_panel, text="[MEM.ALLOC]", font=FONT_TERMINAL, text_color=COLOR_TEXT_DIM).pack(anchor="w", padx=15, pady=(20, 0))
        self.lbl_ram = ctk.CTkLabel(left_panel, text="00.0%", font=FONT_TERMINAL, text_color=COLOR_ACCENT)
        self.lbl_ram.pack(anchor="w", padx=15)
        self.bar_ram = ctk.CTkProgressBar(left_panel, progress_color=COLOR_ACCENT, fg_color=COLOR_BG, height=4)
        self.bar_ram.pack(fill="x", padx=15, pady=5)
        self.bar_ram.set(0)
        
        # Model Selection
        ctk.CTkLabel(left_panel, text="[NEURAL.NET]", font=FONT_TERMINAL, text_color=COLOR_TEXT_DIM).pack(anchor="w", padx=15, pady=(40, 0))
        self.model_var = ctk.StringVar(value=os.environ.get("NEO_MODEL_CODER", "qwen2.5-coder" if self.ollama_models else "None"))
        self.model_dropdown = ctk.CTkOptionMenu(
            left_panel, values=self.ollama_models if self.ollama_models else ["Offline"],
            variable=self.model_var, command=self._change_model,
            font=FONT_TERMINAL, fg_color=COLOR_BG, button_color=COLOR_TEXT_DIM, text_color=COLOR_ACCENT
        )
        self.model_dropdown.pack(fill="x", padx=15, pady=5)
        
        # Network Status Log
        self.net_log = ctk.CTkTextbox(left_panel, font=("Courier", 10), text_color=COLOR_TEXT_DIM, fg_color="transparent", border_width=0, height=200)
        self.net_log.pack(fill="both", expand=True, padx=5, pady=20)
        self.net_log.insert("end", "> UPLINK ESTABLISHED\n> FIREWALL: SECURE\n> KERNEL READY\n")
        self.net_log.configure(state="disabled")

        # ---- CENTER PANEL: THE CORE & TERMINAL ----
        center_panel = ctk.CTkFrame(self, fg_color="transparent")
        center_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        center_panel.grid_rowconfigure(1, weight=1)
        center_panel.grid_columnconfigure(0, weight=1)
        
        # Top Title
        title_frame = ctk.CTkFrame(center_panel, fg_color="transparent")
        title_frame.grid(row=0, column=0, pady=(0, 20))
        ctk.CTkLabel(title_frame, text="N . E . O", font=FONT_TITLE, text_color=COLOR_ACCENT).pack()
        self.lbl_status = ctk.CTkLabel(title_frame, text="[ A.I. CORE STANDBY ]", font=FONT_TERMINAL, text_color=COLOR_TEXT_DIM)
        self.lbl_status.pack()

        # The Core Animation
        self.core_label = ctk.CTkLabel(center_panel, text="", fg_color="transparent")
        self.core_label.grid(row=1, column=0)
        
        # Input & Control Deck
        deck_frame = ctk.CTkFrame(center_panel, fg_color=COLOR_HUD_PANEL, border_width=1, border_color=COLOR_TEXT_DIM, corner_radius=0, height=60)
        deck_frame.grid(row=2, column=0, sticky="ew", pady=(20, 0))
        deck_frame.pack_propagate(False)
        
        ctk.CTkLabel(deck_frame, text="CMD>", font=FONT_TERMINAL, text_color=COLOR_ACCENT).pack(side="left", padx=10)
        
        self.text_input = ctk.CTkEntry(
            deck_frame, placeholder_text="_", font=FONT_TERMINAL,
            fg_color="transparent", border_width=0, text_color=COLOR_ACCENT
        )
        self.text_input.pack(side="left", fill="both", expand=True, padx=5)
        self.text_input.bind("<Return>", lambda e: self._send_text())
        
        # Voice Button (Bracket styled)
        v_color = COLOR_ACCENT if self.audio_available else COLOR_TEXT_DIM
        self.voice_btn = ctk.CTkButton(
            deck_frame, text="[ VOX ]", width=60, height=30, corner_radius=0,
            font=FONT_HEADER, fg_color="transparent", border_color=v_color, border_width=1,
            text_color=v_color, hover_color=COLOR_TEXT_DIM,
            command=self._toggle_voice
        )
        self.voice_btn.pack(side="right", padx=10, pady=15)

        # ---- RIGHT PANEL: TACTICAL LOG ----
        right_panel = ctk.CTkFrame(self, fg_color=COLOR_HUD_PANEL, border_width=1, border_color=COLOR_TEXT_DIM, corner_radius=0)
        right_panel.grid(row=0, column=2, sticky="nsew", padx=10, pady=10)
        
        ctk.CTkLabel(right_panel, text="TAC.LOG", font=FONT_HEADER, text_color=COLOR_ACCENT).pack(pady=15)
        
        self.chat_log = ctk.CTkTextbox(
            right_panel, font=FONT_TERMINAL, text_color=COLOR_ACCENT,
            fg_color="transparent", border_width=0, wrap="word"
        )
        self.chat_log.pack(fill="both", expand=True, padx=10, pady=5)
        self._write_log("SYSTEM", "INITIALIZING NEO PROTOCOL...")
        self._write_log("NEO", "Ready. Awaiting directives, Operator.")

    def _animator(self):
        while True:
            try:
                state = "idle"
                if self.is_listening: state = "listening"
                elif self.is_processing: state = "processing"
                img = self.core_gen.get_frame(state=state)
                self.core_label.configure(image=img)
            except: pass
            time.sleep(0.04)

    def _monitor_sys(self):
        while True:
            try:
                c = psutil.cpu_percent(interval=1)
                m = psutil.virtual_memory().percent
                
                self.lbl_cpu.configure(text=f"{c:04.1f}%")
                self.bar_cpu.set(c / 100.0)
                
                self.lbl_ram.configure(text=f"{m:04.1f}%")
                self.bar_ram.set(m / 100.0)
                
                # Add random hex to net log
                import random
                if random.random() > 0.8:
                    hex_val = f"0x{random.randint(0, 0xFFFF):04X}"
                    self.net_log.configure(state="normal")
                    self.net_log.insert("end", f"> PKT RECV: {hex_val}\n")
                    self.net_log.see("end")
                    self.net_log.configure(state="disabled")
            except: pass
            time.sleep(1)

    def _change_model(self, choice):
        os.environ["NEO_MODEL_CODER"] = choice
        self._write_log("SYSTEM", f"NEURAL NET SWITCHED: {choice}")

    def _write_log(self, sender, text):
        self.chat_log.configure(state="normal")
        ts = datetime.now().strftime("%H:%M:%S")
        
        color = COLOR_ACCENT
        if sender == "SYSTEM": color = COLOR_WARN
        elif sender == "YOU": color = COLOR_TEXT_DIM
        
        header = f"\n[{ts}] {sender}:\n"
        self.chat_log.insert("end", header)
        
        # Simulate typing effect for the log
        self.chat_log.insert("end", f"{text}\n")
        self.chat_log.see("end")
        self.chat_log.configure(state="disabled")

    def _send_text(self):
        text = self.text_input.get().strip()
        if not text or self.is_processing: return
        self.text_input.delete(0, "end")
        self._write_log("YOU", text)
        self._process(text)
        
    def _toggle_voice(self):
        if not self.audio_available: return
        if self.is_listening:
            self.is_listening = False
            self.voice_btn.configure(text="[ VOX ]", text_color=COLOR_ACCENT, border_color=COLOR_ACCENT)
        else:
            self.is_listening = True
            self.voice_btn.configure(text="[ REC ]", text_color=COLOR_DANGER, border_color=COLOR_DANGER)
            threading.Thread(target=self._listen, daemon=True).start()
            
    def _listen(self):
        self.lbl_status.configure(text="[ RECORDING AUDIO FEED ]", text_color=COLOR_DANGER)
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            self.lbl_status.configure(text="[ TRANSLATING FEED ]", text_color=COLOR_WARN)
            text = self.recognizer.recognize_google(audio, language="en-US")
            self.response_queue.put(("voice", text))
        except:
            self.lbl_status.configure(text="[ A.I. CORE STANDBY ]", text_color=COLOR_TEXT_DIM)
        finally:
            self.is_listening = False
            self.voice_btn.configure(text="[ VOX ]", text_color=COLOR_ACCENT, border_color=COLOR_ACCENT)
            
    def _process(self, text):
        self.is_processing = True
        self.lbl_status.configure(text="[ PROCESSING DIRECTIVE ]", text_color=COLOR_WARN)
        
        def run():
            try:
                res = self.agent.chat(text)
                self.response_queue.put(("chat", res))
            except Exception as e:
                self.response_queue.put(("chat", f"ERR: {e}"))
            finally:
                self.is_processing = False
                self.lbl_status.configure(text="[ A.I. CORE STANDBY ]", text_color=COLOR_TEXT_DIM)
                
        threading.Thread(target=run, daemon=True).start()
        
    def _response_handler(self):
        while True:
            try:
                mtype, data = self.response_queue.get(timeout=0.1)
                if mtype == "chat":
                    self._write_log("NEO", data)
                elif mtype == "voice":
                    self._write_log("YOU", data)
                    self._process(data)
            except queue.Empty:
                pass

if __name__ == "__main__":
    app = NeoNeoHUD()
    app.mainloop()
