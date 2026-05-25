#!/bin/bash
# ══════════════════════════════════════════════════
# NEO v2 Upgrade Script
# Run from inside neo-ai/ directory
# ══════════════════════════════════════════════════
set -euo pipefail

VENV="${HOME}/neo-ai/venv"
NEO_DIR="${HOME}/neo-ai"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🚀 NEO v2 UPGRADE"

# ── Copy files ────────────────────────────────────
echo "📁 Copying files to ${NEO_DIR}..."
mkdir -p "${NEO_DIR}"
for f in config_v2.py memory.py planner.py tools_v2.py brain_v2.py neo_v2.py requirements_v2.txt; do
    cp "${SCRIPT_DIR}/${f}" "${NEO_DIR}/${f}"
    echo "   ✅ ${f}"
done
chmod +x "${NEO_DIR}/neo_v2.py"

# ── Install Python deps ───────────────────────────
echo "📦 Installing Python dependencies..."
source "${VENV}/bin/activate"
pip install -q -r "${NEO_DIR}/requirements_v2.txt"

# ── Launcher ──────────────────────────────────────
mkdir -p "${HOME}/.local/bin"
cat > "${HOME}/.local/bin/neo2" <<EOF
#!/bin/bash
source "${VENV}/bin/activate"
cd "${NEO_DIR}"
exec python3 neo_v2.py "\$@"
EOF
chmod +x "${HOME}/.local/bin/neo2"

# Ensure ~/.local/bin is in PATH
if ! grep -q 'local/bin' "${HOME}/.bashrc" 2>/dev/null; then
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> "${HOME}/.bashrc"
fi

# ── Optional: Ollama planner model ───────────────
if command -v ollama &>/dev/null; then
    read -rp "Pull mistral-nemo:12b planner model (~7GB)? [y/N]: " yn
    if [[ "${yn,,}" == "y" ]]; then
        ollama pull mistral-nemo:12b-instruct-q4_K_M
    fi
fi

echo ""
echo "✅ DONE! Reload shell then run:"
echo "   neo2                           # interactive REPL"
echo "   neo2 --domain coding           # coding domain"
echo "   neo2 --domain security         # security domain"
echo "   neo2 'build FastAPI CRUD API'  # one-shot mode"
echo "   neo2 --quick 'explain async'   # skip CGC planner"
