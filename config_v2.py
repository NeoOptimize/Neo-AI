#!/usr/bin/env python3
"""NEO v2.0 Config - Production Ready"""
from pathlib import Path
from typing import Dict, List

class CGCConfig:
    MODELS = {
        "coder":    "neo-light:latest",
        "planner":  "neo-latest",
        "security": "neo-light:latest",
    }
    API_URL = "http://localhost:11434/v1"
    API_KEY = "ollama"

    MEMORY_PATH = Path.home() / ".neo" / "memory_v2.db"
    CHROMA_PATH = Path.home() / ".neo" / "chroma_v2"
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"

    DOMAINS: Dict[str, str] = {
        "coding":   "coder",
        "security": "security",
        "devops":   "coder",
        "pentest":  "security",
        "general":  "coder",
    }

    DANGEROUS_SCANS = ["nmap", "nuclei", "gobuster"]
    MAX_STEPS       = 8
    MIN_CONFIDENCE  = 0.4

config = CGCConfig()
