#!/usr/bin/env bash

# Continue.dev + Ollama Quick Setup Verification
# Run this to confirm everything is ready

echo "╔════════════════════════════════════════════════════════════╗"
echo "║   Continue.dev + Local Ollama - Setup Verification         ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check Ollama
echo "1️⃣  Checking Ollama..."
if pgrep -x "ollama" > /dev/null; then
    echo "   ✅ Ollama is running"
else
    echo "   ⚠️  Ollama not running - start with: ollama serve"
fi

# Check models
echo ""
echo "2️⃣  Checking Ollama Models..."
MODEL_COUNT=$(ollama list 2>/dev/null | wc -l)
if [ $MODEL_COUNT -gt 1 ]; then
    echo "   ✅ Found $(($MODEL_COUNT - 1)) models"
    ollama list | head -3 | sed 's/^/      /'
else
    echo "   ⚠️  No models found"
fi

# Check Continue config
echo ""
echo "3️⃣  Checking Continue.dev Configuration..."
if [ -f ~/.continue/config.yaml ]; then
    echo "   ✅ Config file exists: ~/.continue/config.yaml"
    PROVIDERS=$(grep -c "ollama" ~/.continue/config.yaml)
    if [ $PROVIDERS -gt 0 ]; then
        echo "   ✅ Ollama provider configured ($PROVIDERS references)"
    fi
else
    echo "   ⚠️  Config file not found"
fi

# Check VS Code extension
echo ""
echo "4️⃣  Checking Continue.dev Extension..."
if command -v code &> /dev/null; then
    if code --list-extensions 2>/dev/null | grep -q "continue.continue"; then
        echo "   ✅ Continue.dev extension is installed"
    else
        echo "   ⚠️  Continue.dev not installed. Install from VS Code Extensions"
    fi
else
    echo "   ⚠️  VS Code not found in PATH"
fi

# Check API connectivity
echo ""
echo "5️⃣  Checking Ollama API..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "   ✅ Ollama API is accessible (http://localhost:11434)"
else
    echo "   ⚠️  Cannot reach Ollama API"
fi

# Summary
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    Setup Summary                           ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "📊 Status:"
echo "   • Ollama: $(pgrep -x 'ollama' > /dev/null && echo '✅ Running' || echo '❌ Not running')"
echo "   • Models: $(ollama list 2>/dev/null | wc -l) available"
echo "   • Continue Config: $([ -f ~/.continue/config.yaml ] && echo '✅ Set' || echo '❌ Missing')"
echo "   • API: $(curl -s http://localhost:11434/api/tags > /dev/null 2>&1 && echo '✅ Working' || echo '❌ Unreachable')"
echo ""
echo "🚀 Quick Start:"
echo "   1. Open VS Code: code ."
echo "   2. Press Ctrl+Shift+X and search 'continue'"
echo "   3. Click Install (if not already installed)"
echo "   4. Press Ctrl+L to open Continue chat"
echo "   5. Start coding - autocomplete will work!"
echo ""
echo "📚 Documentation:"
echo "   • User Guide: CONTINUE_DEV_GUIDE.md"
echo "   • Setup Details: CONTINUE_SETUP_COMPLETE.md"
echo "   • Startup Script: start-continue-dev.sh"
echo ""
echo "💡 Useful Commands:"
echo "   • /explain   - Explain code"
echo "   • /test      - Generate tests"
echo "   • /optimize  - Optimize code"
echo "   • /fix       - Find bugs"
echo "   • /document  - Add docs"
echo "   • /refactor  - Improve code"
echo ""
echo "✨ You're ready to go! Start coding with AI assistance."
echo ""
