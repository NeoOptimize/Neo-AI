#!/usr/bin/env python3
"""Lightweight import/compile smoke test for Neo AI."""

import py_compile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

for rel_path in (
    "config.py",
    "config_v2.py",
    "neo-core/neo_context.py",
    "neo-core/neo_server.py",
):
    py_compile.compile(str(ROOT / rel_path), doraise=True)

print("Success")
