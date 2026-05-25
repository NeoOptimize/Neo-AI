#!/bin/bash

# Start Ollama + VS Code with Continue.dev

echo "🚀 Starting Local Ollama AI Setup..."
echo ""

# Check if Ollama is running
if ! pgrep -x "ollama" > /dev/null; then
    echo "⏳ Starting Ollama..."
    ollama serve &
    OLLAMA_PID=$!
    sleep 3
    echo "✅ Ollama started (PID: $OLLAMA_PID)"
else
    echo "✅ Ollama already running"
fi

# Show available models
echo ""
echo "📊 Available Models:"
ollama list | head -6

# Check if Continue is installed
echo ""
echo "🔍 Checking Continue.dev Extension..."
if code --list-extensions | grep -q "continue.continue"; then
    echo "✅ Continue.dev is installed"
else
    echo "⚠️  Continue.dev not installed. Installing..."
    code --install-extension continue.continue
fi

# Start VS Code
echo ""
echo "🎨 Starting VS Code with Continue.dev..."
echo "   Press Ctrl+L to open Continue chat"
echo "   Type /explain, /test, /optimize, /fix, etc."
echo ""

code .

# Clean up
if [ ! -z "$OLLAMA_PID" ]; then
    wait $OLLAMA_PID 2>/dev/null
fi
