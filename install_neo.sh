#!/bin/bash
# ══════════════════════════════════════════════════════════════
# NEO AI Assistant — Auto Installer
# Ubuntu/Debian 22.04+ | Fedora 39+ | Arch Linux
# ══════════════════════════════════════════════════════════════
set -euo pipefail

NEO_DIR="$HOME/neo-ai"
VENV_DIR="$HOME/neo-ai/venv"
VOICES_DIR="$HOME/.local/share/piper-voices"
WHISPER_DIR="/opt/whisper.cpp"   # /opt to survive reboots

RED='\033[0;31m'; GRN='\033[0;32m'; YEL='\033[1;33m'; NC='\033[0m'
log()  { echo -e "${GRN}[NEO]${NC} $*"; }
warn() { echo -e "${YEL}[WARN]${NC} $*"; }
err()  { echo -e "${RED}[ERR]${NC} $*" >&2; }

# ── Detect distro ─────────────────────────────────────────────
if command -v apt &>/dev/null; then
    PKG_MANAGER="apt"
elif command -v dnf &>/dev/null; then
    PKG_MANAGER="dnf"
elif command -v pacman &>/dev/null; then
    PKG_MANAGER="pacman"
else
    err "Distro tidak didukung (perlu apt/dnf/pacman)"; exit 1
fi

log "Distro: $PKG_MANAGER terdeteksi"

# ── System packages ───────────────────────────────────────────
log "Menginstall dependensi sistem..."
case $PKG_MANAGER in
    apt)
        sudo apt-get update -qq
        sudo apt-get install -y \
            python3 python3-pip python3-venv \
            git curl wget build-essential cmake \
            portaudio19-dev libasound2-dev libsndfile1-dev \
            ffmpeg pulseaudio-utils
        ;;
    dnf)
        sudo dnf install -y \
            python3 python3-pip \
            git curl wget gcc g++ cmake make \
            portaudio-devel alsa-lib-devel libsndfile-devel \
            ffmpeg pulseaudio-utils
        ;;
    pacman)
        sudo pacman -Syu --noconfirm \
            python python-pip \
            git curl wget base-devel cmake \
            portaudio alsa-lib libsndfile \
            ffmpeg pulseaudio
        ;;
esac

# ── Ollama ────────────────────────────────────────────────────
log "Menginstall Ollama..."
if ! command -v ollama &>/dev/null; then
    curl -fsSL https://ollama.com/install.sh | sh
fi

systemctl --user enable --now ollama 2>/dev/null || true
sleep 3

log "Mengunduh model LLM (qwen2.5-coder 7B ~5GB)..."
ollama pull qwen2.5-coder:7b-instruct-q6_K

# ── Whisper.cpp ───────────────────────────────────────────────
log "Mengcompile whisper.cpp..."
if [ ! -f "$WHISPER_DIR/main" ]; then
    sudo mkdir -p "$WHISPER_DIR"
    sudo chown "$USER":"$USER" "$WHISPER_DIR"
    git clone --depth=1 https://github.com/ggerganov/whisper.cpp "$WHISPER_DIR"
fi

cd "$WHISPER_DIR"
make -j"$(nproc)"
bash models/download-ggml-model.sh tiny.en
cd -

# ── Python venv ───────────────────────────────────────────────
log "Membuat Python venv..."
python3 -m venv "$VENV_DIR"
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

pip install --upgrade pip -q
pip install -q \
    openai \
    requests \
    pyaudio \
    numpy \
    sounddevice \
    soundfile \
    psutil \
    python-dotenv \
    piper-tts

# ── Piper voices ──────────────────────────────────────────────
log "Mengunduh suara Piper TTS..."
mkdir -p "$VOICES_DIR"

EN_VOICE="$VOICES_DIR/en_US-lessac-medium.onnx"
ID_VOICE="$VOICES_DIR/id_ID-henry-medium.onnx"

[ -f "$EN_VOICE" ] || wget -q --show-progress \
    "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx" \
    -O "$EN_VOICE"

[ -f "$ID_VOICE" ] || wget -q --show-progress \
    "https://huggingface.co/rhasspy/piper-voices/resolve/main/id/id_ID/henry/medium/id_ID-henry-medium.onnx" \
    -O "$ID_VOICE"

# ── NEO config ────────────────────────────────────────────────
log "Menulis konfigurasi NEO..."
mkdir -p "$HOME/.neo/logs"
cat > "$HOME/.neo/.env" <<EOF
NEO_MODEL=qwen2.5-coder:7b-instruct-q6_K
WHISPER_PATH=$WHISPER_DIR/main
WHISPER_MODEL=$WHISPER_DIR/models/ggml-tiny.en.bin
PIPER_VOICE_EN=$EN_VOICE
PIPER_VOICE_ID=$ID_VOICE
EOF

# ── Copy NEO source ───────────────────────────────────────────
log "Menyalin file NEO..."
mkdir -p "$NEO_DIR"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp "$SCRIPT_DIR"/{neo.py,brain.py,tools.py,config.py,io_engines.py} "$NEO_DIR/"
chmod +x "$NEO_DIR/neo.py"

# ── Systemd user service ──────────────────────────────────────
log "Menginstall systemd service..."
mkdir -p "$HOME/.config/systemd/user"
cat > "$HOME/.config/systemd/user/neo.service" <<EOF
[Unit]
Description=NEO AI Assistant
After=graphical-session.target ollama.service
Wants=graphical-session.target

[Service]
Type=simple
Environment=PATH=$VENV_DIR/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=$VENV_DIR/bin/python $NEO_DIR/neo.py --text
WorkingDirectory=$NEO_DIR
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
# Don't auto-enable — user decides
log "Service terinstall. Untuk enable: systemctl --user enable --now neo"

# ── VS Code integration ───────────────────────────────────────
VSCODE_USER="$HOME/.config/Code/User"
mkdir -p "$VSCODE_USER"

# Keybinding
KB_FILE="$VSCODE_USER/keybindings.json"
if [ ! -f "$KB_FILE" ]; then
    cat > "$KB_FILE" <<'EOF'
[
    {
        "key": "ctrl+alt+n",
        "command": "workbench.action.terminal.sendSequence",
        "args": { "text": "source ~/neo-ai/venv/bin/activate && python3 ~/neo-ai/neo.py --text\n" }
    }
]
EOF
    log "VS Code keybinding ditambahkan (Ctrl+Alt+N = buka NEO)"
fi

# ── Launcher script ───────────────────────────────────────────
cat > "$HOME/.local/bin/neo" <<EOF
#!/bin/bash
source "$VENV_DIR/bin/activate"
cd "$NEO_DIR"
python3 neo.py "\$@"
EOF
chmod +x "$HOME/.local/bin/neo"

# ── Summary ───────────────────────────────────────────────────
echo ""
echo -e "${GRN}╔══════════════════════════════════════════╗${NC}"
echo -e "${GRN}║   ✅  NEO berhasil diinstall!            ║${NC}"
echo -e "${GRN}╚══════════════════════════════════════════╝${NC}"
echo ""
echo "Cara menjalankan:"
echo "  neo                  # auto (voice + text fallback)"
echo "  neo --text           # text only"
echo "  neo --voice          # voice only"
echo ""
echo "Atau dari VS Code: Ctrl+Alt+N"
echo ""
warn "Pastikan Ollama berjalan: systemctl --user start ollama"
