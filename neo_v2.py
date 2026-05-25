#!/usr/bin/env python3
"""NEO v2 CLI Entry Point"""
import argparse
import sys
from pathlib import Path

# Load .env
try:
    from dotenv import load_dotenv
    load_dotenv(Path("~/.neo/.env").expanduser())
except ImportError:
    pass

from config_v2 import config
from brain_v2 import CGCAgent
from memory import NEOMemory

BANNER = """
╔═══════════════════════════════════════════════╗
║  NEO v2.0 — AI Engineer & Cyber Security     ║
║  CGC Architecture  |  Self-Learning           ║
╚═══════════════════════════════════════════════╝"""

DOMAINS = list(config.DOMAINS.keys())


def main():
    parser = argparse.ArgumentParser(description="NEO v2.0 AI Agent")
    parser.add_argument("--domain", choices=DOMAINS, default="coding",
                        help=f"Agent domain: {', '.join(DOMAINS)}")
    parser.add_argument("--quick", action="store_true",
                        help="Single-turn chat (skip CGC planner)")
    parser.add_argument("goal", nargs="?", help="One-shot goal (non-interactive)")
    args = parser.parse_args()

    print(BANNER)
    print(f"  Domain : {args.domain.upper()}")
    print(f"  Model  : {config.MODELS.get(config.DOMAINS.get(args.domain,'coder'), config.MODELS['coder'])}")

    mem   = NEOMemory()
    agent = CGCAgent(mem)

    # One-shot mode (from CLI args)
    if args.goal:
        print(f"\n📊 Memory: {mem.stats()}")
        if args.quick:
            print(agent.chat(args.goal))
        else:
            print(agent.run(args.goal, args.domain))
        return

    # Interactive REPL
    print("\n  Commands: exit | memory | domain <name> | quick <msg>")
    print(f"  Start: just type your goal.\n")

    domain = args.domain
    while True:
        try:
            raw = input(f"[{domain}] 🎯 ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Bye!")
            sys.exit(0)

        if not raw:
            continue

        lower = raw.lower()

        if lower in {"exit", "quit", "q"}:
            print("👋 Bye!")
            sys.exit(0)

        if lower == "memory":
            print(f"📊 {mem.stats()}")
            continue

        if lower.startswith("domain "):
            nd = lower.split(None, 1)[1].strip()
            if nd in DOMAINS:
                domain = nd
                print(f"🔀 Domain → {domain}")
            else:
                print(f"Unknown domain. Options: {', '.join(DOMAINS)}")
            continue

        if lower.startswith("quick "):
            print(agent.chat(raw[6:].strip()))
            continue

        # CGC execution
        try:
            result = agent.run(raw, domain)
        except KeyboardInterrupt:
            print("\n⏩ Interrupted.")
            continue
        except Exception as e:
            print(f"❌ Error: {e}")
            continue

        print(result)


if __name__ == "__main__":
    main()
