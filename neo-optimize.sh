#!/bin/bash
# NEO AI Optimization & Health Monitoring Script
# Starts all Neo AI services with optimizations and monitoring
# Usage: ./neo-optimize.sh

set -e

NEO_HOME="/home/zenthralix/neo-ai"
NEO_CORE="$NEO_HOME/neo-core"
NEO_VENV="$NEO_HOME/venv"

echo "╔════════════════════════════════════════════════════════════╗"
echo "║       NEO AI v3.0 — Optimization & Health Monitor          ║"
echo "║         Zenthralix Cybersecurity Lab Environment           ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Function to check service
check_service() {
    local port=$1
    local name=$2
    if netstat -tulpn 2>/dev/null | grep -q ":$port" || ss -tulpn 2>/dev/null | grep -q ":$port"; then
        echo "✓ $name listening on port $port"
        return 0
    else
        echo "✗ $name NOT listening on port $port"
        return 1
    fi
}

# Function to check system health
check_health() {
    local cpu=$(curl -s http://localhost:8765/health 2>/dev/null | grep -o '"cpu_percent":[0-9.]*' | cut -d: -f2)
    local mem=$(curl -s http://localhost:8765/health 2>/dev/null | grep -o '"memory_percent":[0-9.]*' | cut -d: -f2)
    
    if [ -z "$cpu" ] || [ -z "$mem" ]; then
        echo "✗ Health check failed"
        return 1
    fi
    
    echo "✓ System Health: CPU=${cpu}%, Memory=${mem}%"
    
    # Warn if resources are high
    if (( $(echo "$cpu > 90" | bc -l) )); then
        echo "  ⚠ WARNING: High CPU usage (${cpu}%)"
    fi
    if (( $(echo "$mem > 85" | bc -l) )); then
        echo "  ⚠ WARNING: High memory usage (${mem}%)"
    fi
}

# Kill existing processes
echo "🔄 Stopping existing services..."
pkill -f "neo_server.py" 2>/dev/null || true
pkill -f "neo_api.py" 2>/dev/null || true
pkill -f "neo_ai_daemon.py" 2>/dev/null || true
sleep 2

# Start Neo Core Server (FastAPI + WebSocket + Dashboard)
echo ""
echo "📡 Starting NEO Core Server (port 8765)..."
cd "$NEO_CORE"
$NEO_VENV/bin/python3 neo_server.py > /tmp/neo_server.log 2>&1 &
NEO_PID=$!
sleep 2

# Start Neo API Server (port 7070)
echo "📡 Starting NEO API Server (port 7070)..."
cd "$NEO_HOME"
$NEO_VENV/bin/python3 neo_api.py > /tmp/neo_api.log 2>&1 &
NEO_API_PID=$!
sleep 2

# Start Neo AI Daemon (socket service)
echo "📡 Starting NEO AI Daemon (socket service)..."
$NEO_VENV/bin/python3 neo_ai_daemon.py > /tmp/neo_daemon.log 2>&1 &
NEO_DAEMON_PID=$!
sleep 2

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "Service Check:"
echo "═══════════════════════════════════════════════════════════════"

check_service 8765 "NEO Core (FastAPI)" || true
check_service 7070 "NEO API (REST)" || true

echo ""
echo "Health Check:"
check_health || true

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "📊 Service PIDs:"
echo "  • NEO Core Server: $NEO_PID"
echo "  • NEO API Server: $NEO_API_PID"
echo "  • NEO AI Daemon: $NEO_DAEMON_PID"
echo ""
echo "🌐 Access Points:"
echo "  • Dashboard: http://localhost:8765"
echo "  • API Docs: http://localhost:8765/docs"
echo "  • REST API: http://localhost:7070"
echo "  • WebSocket Chat: ws://localhost:8765/ws/chat"
echo "  • WebSocket Monitor: ws://localhost:8765/ws/monitor"
echo ""
echo "📝 Logs:"
echo "  • Core Server: tail -f /tmp/neo_server.log"
echo "  • REST API: tail -f /tmp/neo_api.log"
echo "  • Daemon: tail -f /tmp/neo_daemon.log"
echo ""
echo "✅ NEO AI v3.0 is ONLINE and READY"
echo "═══════════════════════════════════════════════════════════════"

# Monitor loop
echo ""
echo "🔄 Health Monitor (Ctrl+C to stop):"
echo ""

counter=0
while true; do
    counter=$((counter + 1))
    
    # Every 30 seconds, show stats
    if [ $((counter % 6)) -eq 0 ]; then
        clear
        echo "NEO AI Health Monitor — $(date '+%Y-%m-%d %H:%M:%S')"
        echo "═════════════════════════════════════════════════════"
        check_health
        echo ""
        check_service 8765 "NEO Core" || true
        check_service 7070 "NEO API" || true
        echo ""
    fi
    
    sleep 5
done
