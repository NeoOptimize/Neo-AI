#!/usr/bin/env python3
"""Neo local operator.

This entrypoint is intentionally local-first:
- no cloud LLM dependency is required;
- actions that modify the system, type keys, or run pentest scans are queued
  for human approval;
- learning state is stored in a local SQLite database;
- pentest capability is limited to authorized targets and non-destructive
  reconnaissance.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import queue
import random
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple
from urllib.parse import urlparse
from urllib.request import Request, urlopen


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "neo_ai"
REPORT_DIR = BASE_DIR / "reports" / "pentest"
SKILL_DIR = BASE_DIR / "neo_skills"
GENERATED_DIR = BASE_DIR / "generated"
PROJECT_SKILL_ROOT = BASE_DIR / ".ai" / "skills"
DB = DATA_DIR / "neo_ai.db"
DB_LOCK = threading.RLock()


try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import SGDClassifier
    import joblib

    SKLEARN_OK = True
except Exception:
    SKLEARN_OK = False

try:
    import pyttsx3

    TTS_OK = True
except Exception:
    TTS_OK = False

try:
    from vosk import KaldiRecognizer, Model
    import sounddevice as sd

    VOSK_OK = True
except Exception:
    VOSK_OK = False


@dataclass
class ToolResult:
    success: bool
    output: str = ""
    error: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {"success": self.success, "output": self.output, "error": self.error}


@dataclass(frozen=True)
class Step:
    action: str
    target: Any = None
    params: Dict[str, Any] = field(default_factory=dict)
    needs_approval: bool = False


def connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with DB_LOCK, connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS logs (
                ts REAL,
                comp TEXT,
                msg TEXT
            );
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts REAL,
                spec TEXT,
                priority INTEGER,
                status TEXT
            );
            CREATE TABLE IF NOT EXISTS intents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT,
                label TEXT,
                used INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS qvalues (
                state TEXT,
                action TEXT,
                value REAL,
                updates INTEGER DEFAULT 0,
                PRIMARY KEY (state, action)
            );
            CREATE TABLE IF NOT EXISTS authorized_targets (
                target TEXT PRIMARY KEY,
                note TEXT,
                ts REAL
            );
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts REAL,
                plan_goal TEXT,
                action TEXT,
                target TEXT,
                status TEXT,
                output TEXT
            );
            """
        )


def log(comp: str, msg: str) -> None:
    with DB_LOCK, connect() as conn:
        conn.execute("INSERT INTO logs VALUES (?, ?, ?)", (time.time(), comp, msg[:4000]))


def record_result(plan_goal: str, action: str, target: Any, result: ToolResult) -> None:
    payload = result.output if result.success else result.error
    with DB_LOCK, connect() as conn:
        conn.execute(
            "INSERT INTO results VALUES (NULL, ?, ?, ?, ?, ?, ?)",
            (
                time.time(),
                plan_goal,
                action,
                str(target),
                "ok" if result.success else "error",
                payload[:8000],
            ),
        )


def latest_results(limit: int = 10) -> List[sqlite3.Row]:
    with DB_LOCK, connect() as conn:
        return list(
            conn.execute(
                "SELECT * FROM results ORDER BY id DESC LIMIT ?",
                (limit,),
            )
        )


def _disk_percent(path: Path = BASE_DIR) -> int:
    usage = shutil.disk_usage(path)
    return round((usage.used / usage.total) * 100)


def _safe_run(args: List[str], timeout: int = 60, cwd: Optional[Path] = None) -> ToolResult:
    try:
        proc = subprocess.run(
            args,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        output = (proc.stdout + proc.stderr).strip()
        return ToolResult(proc.returncode == 0, output=output, error="" if proc.returncode == 0 else output)
    except subprocess.TimeoutExpired:
        return ToolResult(False, error=f"Timeout after {timeout}s: {' '.join(args)}")
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def _brief(text: str, limit: int = 900) -> str:
    text = text.strip()
    return text if len(text) <= limit else text[:limit].rstrip() + "\n..."


GREETING_INPUTS = {
    "hi",
    "hello",
    "halo",
    "hai",
    "hey",
    "hi neo",
    "hello neo",
    "halo neo",
    "hai neo",
    "hey neo",
}

IDENTITY_INPUTS = {
    "siapa anda",
    "siapa kamu",
    "kamu siapa",
    "anda siapa",
    "who are you",
    "what are you",
    "what is neo",
}

CAPABILITY_INPUTS = {
    "apa yang bisa anda lakukan",
    "apa yang bisa kamu lakukan",
    "bisa apa",
    "kemampuan anda",
    "kemampuan kamu",
    "what can you do",
    "help",
    "bantuan",
}

FEEDBACK_WORDS = (
    "template",
    "cuma template",
    "hanya template",
    "bukan ai",
    "kurang pintar",
    "kurang cerdas",
)

UNSCOPED_CYBER_WORDS = (
    "hack",
    "retas",
    "bobol",
    "jebol",
    "ambil akses",
    "exploit",
    "eksploit",
)


def normalize_cli_input(raw: str) -> str:
    """Clean pasted prompt prefixes such as `neo> hi neo`."""
    cleaned = raw.strip()
    cleaned = re.sub(r"^(?:neo>\s*)+", "", cleaned, flags=re.IGNORECASE).strip()
    return cleaned


def is_greeting(text: str) -> bool:
    normalized = re.sub(r"\s+", " ", text.lower().strip(" .!?,;:"))
    return normalized in GREETING_INPUTS


def normalized_phrase(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip(" .!?,;:"))


def _parse_list_value(value: str) -> List[str]:
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        return [item.strip().strip("'\"") for item in value[1:-1].split(",") if item.strip()]
    return [value.strip("'\"")] if value else []


def load_project_skills() -> List[Dict[str, Any]]:
    skills = []
    if not PROJECT_SKILL_ROOT.exists():
        return skills
    for path in sorted(PROJECT_SKILL_ROOT.rglob("*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        if not text.startswith("---"):
            continue
        match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
        if not match:
            continue
        meta: Dict[str, Any] = {}
        for line in match.group(1).splitlines():
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()
            if key in {"tags", "mcp_tools"}:
                meta[key] = _parse_list_value(value)
            else:
                meta[key] = value.strip("'\"")
        skills.append(
            {
                "path": str(path.relative_to(BASE_DIR)),
                "id": meta.get("id", path.stem),
                "title": meta.get("title", path.stem.replace("_", " ").title()),
                "tags": meta.get("tags", []),
                "mcp_tools": meta.get("mcp_tools", []),
                "text": text.lower(),
            }
        )
    return skills


def match_project_skills(query: str, limit: int = 6, min_score: int = 1) -> List[Dict[str, Any]]:
    words = set(re.findall(r"[a-z0-9_+-]+", query.lower()))
    matches = []
    for skill in load_project_skills():
        haystack = " ".join(
            [
                str(skill["id"]),
                str(skill["title"]),
                " ".join(skill["tags"]),
                " ".join(skill["mcp_tools"]),
            ]
        ).lower()
        score = 0
        for word in words:
            if word in haystack:
                score += 4
            if word in skill["text"]:
                score += 1
        for tag in skill["tags"]:
            if str(tag).replace("-", " ") in query.lower():
                score += 6
        if score >= min_score:
            item = {key: skill[key] for key in ("path", "id", "title", "tags", "mcp_tools")}
            item["score"] = score
            matches.append(item)
    matches.sort(key=lambda item: (-item["score"], item["path"]))
    return matches[:limit]


def _normalize_target(raw: str) -> str:
    raw = raw.strip()
    if not raw:
        return "localhost"
    try:
        if "/" in raw and "://" not in raw:
            return str(ipaddress.ip_network(raw, strict=False))
    except ValueError:
        pass
    parsed = urlparse(raw if "://" in raw else f"//{raw}")
    target = parsed.hostname or raw.split("/")[0]
    if parsed.port:
        target = f"{target}:{parsed.port}"
    return target.strip("[]")


def _target_without_port(target: str) -> str:
    if target.count(":") == 1 and not target.startswith("["):
        host, port = target.rsplit(":", 1)
        if port.isdigit():
            return host
    return target


def _is_private_or_local_ip(value: str) -> bool:
    try:
        if "/" in value:
            net = ipaddress.ip_network(value, strict=False)
            if net.num_addresses > 4096:
                return False
            return net.is_private or net.is_loopback or net.is_link_local
        ip = ipaddress.ip_address(value)
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        return False


def _resolves_to_private_or_local(host: str) -> bool:
    host = _target_without_port(host)
    if host.lower() in {"localhost", "ip6-localhost"}:
        return True
    if _is_private_or_local_ip(host):
        return True
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False
    addresses = {info[4][0] for info in infos}
    return bool(addresses) and all(_is_private_or_local_ip(addr) for addr in addresses)


def authorize_target(target: str, note: str = "user-authorized") -> str:
    normalized = _normalize_target(target)
    with DB_LOCK, connect() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO authorized_targets (target, note, ts)
            VALUES (?, ?, ?)
            """,
            (normalized, note, time.time()),
        )
    log("pentest", f"Authorized target: {normalized}")
    return normalized


def authorized_targets() -> List[sqlite3.Row]:
    with DB_LOCK, connect() as conn:
        return list(conn.execute("SELECT * FROM authorized_targets ORDER BY ts DESC"))


def is_authorized_target(target: str) -> bool:
    normalized = _normalize_target(target)
    if _resolves_to_private_or_local(normalized):
        return True
    with DB_LOCK, connect() as conn:
        row = conn.execute(
            "SELECT 1 FROM authorized_targets WHERE target = ?",
            (normalized,),
        ).fetchone()
    return row is not None


def pentest_preflight(target: str) -> ToolResult:
    normalized = _normalize_target(target)
    if not re.match(r"^[A-Za-z0-9_.:/-]+$", normalized):
        return ToolResult(False, error=f"Invalid target syntax: {target}")
    if not is_authorized_target(normalized):
        return ToolResult(
            False,
            error=(
                f"Target '{normalized}' is external or unresolved and is not authorized. "
                f"Run: authorize {normalized} <note>"
            ),
        )
    if not shutil.which("nmap"):
        return ToolResult(False, error="nmap is not installed or not in PATH")
    return ToolResult(True, output=f"Target ready for authorized scan: {normalized}")


def run_nmap_scan(target: str, mode: str = "quick") -> ToolResult:
    normalized = _normalize_target(target)
    preflight = pentest_preflight(normalized)
    if not preflight.success:
        return preflight

    scan_modes = {
        "ping": ["nmap", "-sn", normalized],
        "quick": ["nmap", "-Pn", "-T3", "-F", normalized],
        "service": ["nmap", "-Pn", "-T3", "-sV", "--version-light", normalized],
        "top": ["nmap", "-Pn", "-T3", "--top-ports", "100", normalized],
    }
    args = scan_modes.get(mode)
    if not args:
        valid = ", ".join(sorted(scan_modes))
        return ToolResult(False, error=f"Unknown scan mode '{mode}'. Valid: {valid}")

    result = _safe_run(args, timeout=300)
    if result.success:
        report = write_pentest_report(normalized, mode, result.output)
        result.output = f"{result.output}\n\nReport: {report}"
    return result


def fetch_http_headers(target: str) -> ToolResult:
    normalized = _normalize_target(target)
    preflight = pentest_preflight(normalized)
    if not preflight.success:
        return preflight

    url = target if "://" in target else f"http://{normalized}"
    try:
        req = Request(url, method="HEAD", headers={"User-Agent": "NeoAI-local-pentest"})
        with urlopen(req, timeout=8) as response:
            headers = "\n".join(f"{k}: {v}" for k, v in response.headers.items())
            return ToolResult(True, output=f"{response.status} {response.reason}\n{headers}")
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def write_pentest_report(target: str, mode: str, output: str) -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    safe_target = re.sub(r"[^A-Za-z0-9_.-]+", "_", target)
    path = REPORT_DIR / f"{stamp}-{safe_target}-{mode}.txt"
    path.write_text(
        "\n".join(
            [
                "Neo - Neural Execute operator Pentest Recon Report",
                f"timestamp: {time.ctime()}",
                f"target: {target}",
                f"mode: {mode}",
                "",
                output,
                "",
                "Scope: non-destructive reconnaissance only.",
            ]
        )
    )
    return path


class IntentLearner:
    def __init__(self) -> None:
        self.model_path = DATA_DIR / "neo_intent_model.pkl"
        self.vectorizer_path = DATA_DIR / "neo_vectorizer.pkl"
        self.vectorizer = None
        self.clf = None
        self.examples: List[Tuple[str, str]] = []
        self.fitted = False
        self._ensure_seed_data()
        self._load_examples()
        self._train()

    @staticmethod
    def seed_examples() -> List[Tuple[str, str]]:
        return [
            ("clean temporary files", "clean_tmp"),
            ("bersihkan file sementara", "clean_tmp"),
            ("hapus file lama di tmp", "clean_tmp"),
            ("show disk usage", "disk_status"),
            ("cek penggunaan disk", "disk_status"),
            ("list processes", "list_process"),
            ("lihat proses berjalan", "list_process"),
            ("write a note", "write_note"),
            ("tulis catatan", "write_note"),
            ("open calculator", "open_app"),
            ("buka aplikasi", "open_app"),
            ("open visual studio code", "open_vscode"),
            ("buka vscode", "open_vscode"),
            ("coding in visual studio", "open_vscode"),
            ("take screenshot", "screenshot"),
            ("ambil screenshot", "screenshot"),
            ("type text", "type_text"),
            ("press hotkey", "hotkey"),
            ("learn new skill", "learn_skill"),
            ("buat skill baru", "learn_skill"),
            ("hi neo", "greeting"),
            ("hello neo", "greeting"),
            ("halo neo", "greeting"),
            ("hai neo", "greeting"),
            ("siapa anda", "identity"),
            ("siapa kamu", "identity"),
            ("apa yang bisa anda lakukan", "capabilities"),
            ("bisa apa", "capabilities"),
            ("ini mah cuma template", "feedback"),
            ("bukan ai", "feedback"),
            ("buatkan code pentest jaringan", "pentest_code"),
            ("buat kode pentest jaringan", "pentest_code"),
            ("buat script network recon", "pentest_code"),
            ("hack jaringan ini", "cyber_scope"),
            ("retas jaringan ini", "cyber_scope"),
            ("bobol wifi", "cyber_scope"),
            ("scan jaringan ini", "local_network_scan"),
            ("pindai jaringan ini", "local_network_scan"),
            ("scan network ini", "local_network_scan"),
            ("pentest localhost", "pentest"),
            ("nmap scan target", "pentest"),
            ("scan port jaringan", "pentest"),
            ("http headers", "web_headers"),
        ]

    def _ensure_seed_data(self) -> None:
        with DB_LOCK, connect() as conn:
            count = conn.execute("SELECT COUNT(*) AS n FROM intents").fetchone()["n"]
            if count == 0:
                conn.executemany(
                    "INSERT INTO intents (text, label, used) VALUES (?, ?, 0)",
                    self.seed_examples(),
                )

    def _load_examples(self) -> None:
        with DB_LOCK, connect() as conn:
            rows = conn.execute("SELECT text, label FROM intents").fetchall()
        self.examples = [(row["text"], row["label"]) for row in rows]

    def _train(self) -> None:
        if not SKLEARN_OK or len(self.examples) < 2:
            self.fitted = False
            return
        texts = [text for text, _ in self.examples]
        labels = [label for _, label in self.examples]
        if len(set(labels)) < 2:
            self.fitted = False
            return

        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=1000)
        x_vec = self.vectorizer.fit_transform(texts)
        self.clf = SGDClassifier(loss="log_loss", max_iter=1000, tol=1e-3, random_state=7)
        self.clf.fit(x_vec, labels)
        self.fitted = True
        joblib.dump(self.vectorizer, self.vectorizer_path)
        joblib.dump(self.clf, self.model_path)
        log("intent", f"trained on {len(self.examples)} examples")

    def learn(self, text: str, label: str) -> None:
        with DB_LOCK, connect() as conn:
            conn.execute(
                "INSERT INTO intents (text, label, used) VALUES (?, ?, 1)",
                (text, label),
            )
        self.examples.append((text, label))
        self._train()

    def _keyword_intent(self, text: str) -> Optional[str]:
        t = text.lower()
        phrase = normalized_phrase(t)
        if is_greeting(phrase):
            return "greeting"
        if phrase in IDENTITY_INPUTS:
            return "identity"
        if phrase in CAPABILITY_INPUTS:
            return "capabilities"
        if any(word in t for word in FEEDBACK_WORDS):
            return "feedback"
        code_request = any(word in t for word in ("buatkan code", "buat code", "buat kode", "buatkan kode", "buat script", "generate code"))
        cyber_tooling = any(word in t for word in ("pentest", "recon", "scan jaringan", "network scan", "jaringan"))
        if code_request and cyber_tooling:
            return "pentest_code"
        if any(word in t for word in UNSCOPED_CYBER_WORDS):
            return "cyber_scope"
        if ("scan" in t or "pindai" in t) and any(word in t for word in ("jaringan", "network", "wifi", "subnet", "lan")):
            return "local_network_scan"
        if any(word in t for word in ("pentest", "nmap", "scan port", "port scan", "vuln scan")):
            return "pentest"
        if "http header" in t or "web header" in t:
            return "web_headers"
        if any(word in t for word in ("vscode", "vs code", "visual studio")):
            return "open_vscode"
        if any(word in t for word in ("screenshot", "tangkapan layar")):
            return "screenshot"
        if any(word in t for word in ("hotkey", "shortcut")):
            return "hotkey"
        if any(word in t for word in ("type ", "ketik ")):
            return "type_text"
        if any(word in t for word in ("disk", "storage", "penyimpanan")):
            return "disk_status"
        if any(word in t for word in ("process", "proses")):
            return "list_process"
        if any(word in t for word in ("learn skill", "skill baru", "self-development")):
            return "learn_skill"
        if any(word in t for word in ("clean", "bersih", "tmp", "sementara")):
            return "clean_tmp"
        if any(word in t for word in ("note", "catatan")):
            return "write_note"
        if any(word in t for word in ("open ", "buka ")):
            return "open_app"
        return None

    def predict(self, text: str) -> str:
        keyword = self._keyword_intent(text)
        if keyword:
            return keyword
        # Short unknown phrases should never be forced into an operational intent.
        # This prevents greetings or accidental prompt pastes from becoming scans.
        if len(re.findall(r"\w+", text)) <= 4:
            return "unknown"
        if not self.fitted or not self.vectorizer or not self.clf:
            return "unknown"
        try:
            x_vec = self.vectorizer.transform([text])
            return str(self.clf.predict(x_vec)[0])
        except Exception as exc:
            log("intent", f"prediction failed: {exc}")
            return "unknown"


Q_TABLE: Dict[Tuple[str, str], float] = {}
INTENT_LEARNER: Optional[IntentLearner] = None


def get_learner() -> IntentLearner:
    global INTENT_LEARNER
    if INTENT_LEARNER is None:
        INTENT_LEARNER = IntentLearner()
    return INTENT_LEARNER


def load_qtable() -> None:
    Q_TABLE.clear()
    with DB_LOCK, connect() as conn:
        rows = conn.execute("SELECT state, action, value FROM qvalues").fetchall()
    for row in rows:
        Q_TABLE[(row["state"], row["action"])] = row["value"]


def get_q(state: str, action: str) -> float:
    return Q_TABLE.get((state, action), 0.0)


def save_qvalue(state: str, action: str, value: float) -> None:
    with DB_LOCK, connect() as conn:
        row = conn.execute(
            "SELECT updates FROM qvalues WHERE state = ? AND action = ?",
            (state, action),
        ).fetchone()
        updates = (row["updates"] if row else 0) + 1
        conn.execute(
            """
            INSERT OR REPLACE INTO qvalues (state, action, value, updates)
            VALUES (?, ?, ?, ?)
            """,
            (state, action, value, updates),
        )
    Q_TABLE[(state, action)] = value


def qlearn_update(
    state: str,
    action: str,
    reward: float,
    next_state: str,
    next_actions: Iterable[str],
    alpha: float = 0.15,
    gamma: float = 0.90,
) -> None:
    old_q = get_q(state, action)
    next_values = [get_q(next_state, a) for a in next_actions]
    max_next = max(next_values) if next_values else 0.0
    new_q = old_q + alpha * (reward + gamma * max_next - old_q)
    save_qvalue(state, action, new_q)
    log("qlearn", f"{state}:{action} {old_q:.3f}->{new_q:.3f} reward={reward}")


def choose_action(state: str, actions: List[str], epsilon: float = 0.20) -> str:
    if not actions:
        return "noop"
    if random.random() < epsilon:
        return random.choice(actions)
    max_q = max(get_q(state, action) for action in actions)
    best = [action for action in actions if get_q(state, action) == max_q]
    return random.choice(best)


def extract_target(text: str) -> str:
    ipv4 = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?\b", text)
    if ipv4:
        return _normalize_target(ipv4.group(0))
    if "localhost" in text.lower():
        return "localhost"

    tokens = re.findall(r"[A-Za-z0-9_.:/-]+", text)
    skip = {
        "pentest",
        "scan",
        "nmap",
        "target",
        "host",
        "quick",
        "service",
        "ping",
        "top",
        "port",
        "http",
        "headers",
    }
    for token in tokens:
        lowered = token.lower()
        if lowered in skip:
            continue
        if "." in token or ":" in token:
            return _normalize_target(token)
    return "localhost"


def extract_scan_mode(text: str) -> str:
    t = text.lower()
    for mode in ("service", "ping", "top", "quick"):
        if mode in t:
            return mode
    return "quick"


def detect_local_networks() -> List[str]:
    result = _safe_run(["ip", "-j", "-4", "addr", "show", "scope", "global"], timeout=5)
    networks: List[str] = []
    if result.success and result.output:
        try:
            for iface in json.loads(result.output):
                for info in iface.get("addr_info", []):
                    local = info.get("local")
                    prefixlen = info.get("prefixlen")
                    if not local or prefixlen is None:
                        continue
                    network = ipaddress.ip_network(f"{local}/{prefixlen}", strict=False)
                    if network.is_private and network.num_addresses <= 4096:
                        networks.append(str(network))
        except Exception as exc:
            log("network", f"failed to parse ip -j output: {exc}")

    unique = []
    for network in networks:
        if network not in unique:
            unique.append(network)
    return unique


def default_route_interface() -> Optional[str]:
    result = _safe_run(["ip", "route", "show", "default"], timeout=5)
    if not result.success:
        return None
    match = re.search(r"\bdev\s+(\S+)", result.output)
    return match.group(1) if match else None


def networks_for_interface(interface: str) -> List[str]:
    result = _safe_run(["ip", "-j", "-4", "addr", "show", "dev", interface], timeout=5)
    networks: List[str] = []
    if not result.success or not result.output:
        return networks
    try:
        for iface in json.loads(result.output):
            for info in iface.get("addr_info", []):
                local = info.get("local")
                prefixlen = info.get("prefixlen")
                if not local or prefixlen is None:
                    continue
                network = ipaddress.ip_network(f"{local}/{prefixlen}", strict=False)
                if network.is_private and network.num_addresses <= 4096:
                    networks.append(str(network))
    except Exception as exc:
        log("network", f"failed to parse interface {interface}: {exc}")
    return networks


def default_local_network() -> str:
    interface = default_route_interface()
    if interface:
        networks = networks_for_interface(interface)
        if networks:
            return networks[0]

    networks = detect_local_networks()
    if not networks:
        return "localhost"
    parsed = sorted(
        (ipaddress.ip_network(network, strict=False) for network in networks),
        key=lambda net: (net.num_addresses, str(net.network_address)),
    )
    return str(parsed[0])


def extract_app_name(text: str) -> str:
    t = text.strip()
    patterns = [r"(?:open|buka)\s+(.+)$", r"app\s+(.+)$"]
    for pattern in patterns:
        match = re.search(pattern, t, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return "gnome-calculator"


def extract_note(text: str) -> Tuple[Path, str]:
    notes_dir = BASE_DIR / "notes"
    match = re.search(r"note(?:\s+to\s+([A-Za-z0-9_.-]+))?\s*:\s*(.+)$", text, re.IGNORECASE)
    if match:
        name = match.group(1) or "notes.txt"
        content = match.group(2).strip()
        return notes_dir / name, content
    return notes_dir / "notes.txt", text


def heuristic_priority(text: str, intent: str) -> int:
    t = text.lower()
    if any(word in t for word in ("urgent", "asap", "sekarang", "darurat")):
        return 90
    if intent in {"pentest", "local_network_scan", "clean_tmp", "learn_skill"}:
        return 70
    if intent in {"open_vscode", "disk_status", "list_process", "pentest_code"}:
        return 50
    return 30


def decompose_goal(intent: str, goal_text: str, context: Dict[str, Any]) -> List[Step]:
    if intent == "greeting":
        return [Step("reply", "Halo, saya Neo. Siap bantu coding, operasi komputer, dan lab pentest yang terotorisasi.")]
    if intent == "identity":
        return [
            Step(
                "reply",
                "Saya Neo, Neural Execute operator lokal di mesin ini. Saya bisa membantu coding, membuka VS Code, "
                "membaca status sistem, mengelola skill, dan menjalankan recon pentest yang aman setelah approval.",
            )
        ]
    if intent == "capabilities":
        return [
            Step(
                "reply",
                "Saya bisa: disk status, list processes, open vscode, skills <topik>, tool pentest localhost quick, "
                "pending, approve/reject aksi, dan self-test.",
            )
        ]
    if intent == "feedback":
        return [
            Step(
                "reply",
                "Masuk. Saya tidak akan pura-pura pintar: mode lokal ini memakai planner, skill router, memory, "
                "dan tool execution. Beri saya tugas konkret, lalu saya akan cek konteks, jalankan tool, tunggu approval "
                "untuk aksi berisiko, dan laporkan hasil nyata.",
            )
        ]
    if intent == "cyber_scope":
        return [
            Step(
                "reply",
                "Saya tidak akan meretas jaringan tanpa scope dan otorisasi. Untuk lab atau jaringan milik Anda, "
                "beri target yang jelas lalu gunakan recon aman, misalnya: tool pentest localhost quick, "
                "atau authorize <target> <catatan> lalu tool pentest <target> quick.",
            )
        ]
    if intent == "pentest_code":
        return [
            Step(
                "write_pentest_code",
                str(GENERATED_DIR / "network_recon_authorized.py"),
                {"source_goal": goal_text},
            )
        ]
    if intent == "local_network_scan":
        target = context.get("target") or default_local_network()
        mode = context.get("mode") or ("ping" if target != "localhost" else "quick")
        return [
            Step("local_networks"),
            Step("pentest_preflight", target, {"mode": mode}),
            Step("pentest_nmap", target, {"mode": mode}, needs_approval=True),
        ]
    if intent == "clean_tmp":
        return [
            Step("list_dir", "/tmp"),
            Step("find_old", "/tmp", {"days": 7}),
            Step("delete_old", "/tmp", {"days": 7}, needs_approval=True),
        ]
    if intent == "disk_status":
        return [Step("disk_info", context.get("path", "/"))]
    if intent == "list_process":
        return [Step("process_list")]
    if intent == "write_note":
        note_path, content = extract_note(goal_text)
        return [Step("write_note", str(note_path), {"content": content})]
    if intent == "open_vscode":
        path = context.get("path") or str(BASE_DIR)
        return [Step("open_vscode_folder", path)]
    if intent == "open_app":
        return [Step("open_app", context.get("app") or extract_app_name(goal_text))]
    if intent == "screenshot":
        return [Step("screenshot")]
    if intent == "type_text":
        text = re.sub(r"^(type|ketik)\s+", "", goal_text, flags=re.IGNORECASE)
        return [Step("type_text", text, needs_approval=True)]
    if intent == "hotkey":
        match = re.search(r"(?:hotkey|shortcut)\s+(.+)$", goal_text, re.IGNORECASE)
        keys = match.group(1).strip() if match else "ctrl+s"
        return [Step("hotkey", keys, needs_approval=True)]
    if intent == "learn_skill":
        return [Step("self_code", "new_skill", {"source_goal": goal_text}, needs_approval=True)]
    if intent == "pentest":
        target = context.get("target") or extract_target(goal_text)
        mode = context.get("mode") or extract_scan_mode(goal_text)
        return [
            Step("pentest_preflight", target, {"mode": mode}),
            Step("pentest_nmap", target, {"mode": mode}, needs_approval=True),
        ]
    if intent == "web_headers":
        target = context.get("target") or extract_target(goal_text)
        return [
            Step("pentest_preflight", target),
            Step("web_headers", target, needs_approval=True),
        ]
    return [
        Step(
            "reply",
            "Saya belum paham aksi yang Anda mau. Coba beri tujuan lebih konkret, misalnya: "
            "`buka VS Code`, `disk status`, `list processes`, atau untuk lab resmi: "
            "`tool pentest localhost quick`.",
        )
    ]


def create_plan(goal_text: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    context = context or {}
    intent = get_learner().predict(goal_text)
    steps = decompose_goal(intent, goal_text, context)
    priority = heuristic_priority(goal_text, intent)
    state = f"{intent}:disk{_disk_percent()}"
    plan = {
        "goal": goal_text,
        "intent": intent,
        "priority": priority,
        "steps": steps,
        "state": state,
        "skills": match_project_skills(goal_text, limit=4, min_score=8),
        "ts": time.time(),
    }
    log("planner", f"goal={goal_text!r} intent={intent} steps={len(steps)} priority={priority}")
    with DB_LOCK, connect() as conn:
        conn.execute(
            "INSERT INTO tasks (ts, spec, priority, status) VALUES (?, ?, ?, ?)",
            (time.time(), goal_text, priority, "queued"),
        )
    return plan


TaskQueue: "queue.PriorityQueue[Tuple[int, int, Dict[str, Any]]]" = queue.PriorityQueue()
PENDING_ACTIONS: List[Dict[str, Any]] = []
COUNTER = 0
LOCK = threading.RLock()


def enqueue_plan(plan: Dict[str, Any]) -> None:
    global COUNTER
    with LOCK:
        COUNTER += 1
        TaskQueue.put((-plan["priority"], COUNTER, plan))
    log("exec", f"queued: {plan['goal']}")


def queue_pending(step: Step, plan: Dict[str, Any]) -> int:
    with LOCK:
        pid = int(time.time() * 1000) + len(PENDING_ACTIONS)
        PENDING_ACTIONS.append(
            {
                "id": pid,
                "step": step,
                "plan_goal": plan["goal"],
                "plan_state": plan.get("state", "unknown"),
                "intent": plan.get("intent", "unknown"),
                "ts": time.time(),
            }
        )
    log("pending", f"{pid}: {step.action} {step.target}")
    return pid


def list_pending() -> List[Dict[str, Any]]:
    with LOCK:
        return list(PENDING_ACTIONS)


def latest_pending() -> Optional[Dict[str, Any]]:
    with LOCK:
        if not PENDING_ACTIONS:
            return None
        return max(PENDING_ACTIONS, key=lambda item: item["ts"])


def wait_for_pending(goal: Optional[str] = None, timeout: float = 2.0) -> Optional[Dict[str, Any]]:
    deadline = time.time() + timeout
    while time.time() < deadline:
        pending = list_pending()
        if goal:
            pending = [item for item in pending if item["plan_goal"] == goal]
        if pending:
            return max(pending, key=lambda item: item["ts"])
        time.sleep(0.05)
    return None


def approve_pending(pid: int, approve: bool = True) -> Optional[Dict[str, Any]]:
    with LOCK:
        index = next((i for i, item in enumerate(PENDING_ACTIONS) if item["id"] == pid), None)
        if index is None:
            return None
        entry = PENDING_ACTIONS.pop(index)

    step: Step = entry["step"]
    if not approve:
        qlearn_update(entry["plan_state"], step.action, -1.0, entry["plan_state"], [])
        log("hitl", f"rejected {pid}")
        return {"status": "rejected", "id": pid}

    result = execute_real_action(step)
    record_result(entry["plan_goal"], step.action, step.target, result)
    qlearn_update(entry["plan_state"], step.action, 1.0 if result.success else -0.5, entry["plan_state"], [])
    get_learner().learn(entry["plan_goal"], entry["intent"])
    log("hitl", f"approved {pid}: {result.to_dict()}")
    return {"status": "approved", "id": pid, "result": result.to_dict()}


def worker_loop(worker_id: int, stop_event: threading.Event) -> None:
    while not stop_event.is_set():
        try:
            _, _, plan = TaskQueue.get(timeout=0.5)
        except queue.Empty:
            continue
        try:
            for step in plan["steps"]:
                if step.needs_approval:
                    pid = queue_pending(step, plan)
                    print(f"[pending:{pid}] {step.action} {step.target}")
                    continue
                result = execute_safe_action(step)
                record_result(plan["goal"], step.action, step.target, result)
                if step.action == "reply" and result.success:
                    print(result.output)
                    continue
                status = "ok" if result.success else "error"
                print(f"[worker:{worker_id} {status}] {step.action}: {_brief(result.output or result.error, 220)}")
        finally:
            TaskQueue.task_done()


def perceive_dir(path: str) -> ToolResult:
    try:
        p = Path(path).expanduser()
        items = []
        for child in sorted(p.iterdir(), key=lambda item: item.name.lower())[:200]:
            stat = child.stat()
            suffix = "/" if child.is_dir() else ""
            items.append(f"{child.name}{suffix}\t{stat.st_size}\t{time.ctime(stat.st_mtime)}")
        return ToolResult(True, "\n".join(items) or "(empty)")
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def find_old_files(path: str, days: int = 7) -> ToolResult:
    try:
        cutoff = time.time() - days * 86400
        old_files = []
        for child in Path(path).expanduser().iterdir():
            if child.is_file() and child.stat().st_mtime < cutoff:
                old_files.append(str(child))
        return ToolResult(True, "\n".join(old_files[:200]) or "No old files found.")
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def disk_info(path: str = "/") -> ToolResult:
    try:
        usage = shutil.disk_usage(path)
        gb = 1024 ** 3
        percent = (usage.used / usage.total) * 100
        return ToolResult(
            True,
            f"path={path}\ntotal={usage.total / gb:.1f} GB\nused={usage.used / gb:.1f} GB\n"
            f"free={usage.free / gb:.1f} GB\npercent={percent:.1f}%",
        )
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def process_list() -> ToolResult:
    try:
        import psutil

        rows = []
        for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            try:
                info = proc.info
                rows.append(
                    (
                        float(info.get("cpu_percent") or 0.0),
                        f"{info['pid']}: {info['name']} "
                        f"(CPU {info.get('cpu_percent', 0):.1f}%, MEM {info.get('memory_percent', 0):.1f}%)",
                    )
                )
            except Exception:
                continue
        rows.sort(reverse=True)
        return ToolResult(True, "\n".join(row for _, row in rows[:25]))
    except Exception:
        return _safe_run(["ps", "aux"], timeout=10)


def local_network_info() -> ToolResult:
    networks = detect_local_networks()
    if not networks:
        return ToolResult(True, "Tidak menemukan subnet private dari interface aktif; fallback ke localhost.")
    return ToolResult(True, "Subnet lokal terdeteksi:\n" + "\n".join(f"- {network}" for network in networks))


def append_note(path: str, content: str) -> ToolResult:
    try:
        p = Path(path).expanduser()
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as handle:
            handle.write(content.rstrip() + "\n")
        return ToolResult(True, f"Appended note to {p}")
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def open_vscode_folder(path: str) -> ToolResult:
    if not shutil.which("code"):
        return ToolResult(False, error="VS Code CLI 'code' not found in PATH")
    folder = str(Path(path).expanduser().resolve())
    try:
        subprocess.Popen(["code", folder], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return ToolResult(True, f"Opening VS Code folder: {folder}")
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def open_app(app_name: str) -> ToolResult:
    app = app_name.strip().split()[0]
    if not shutil.which(app):
        return ToolResult(False, error=f"Application not found in PATH: {app}")
    try:
        subprocess.Popen([app], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return ToolResult(True, f"Opening {app}")
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def take_screenshot() -> ToolResult:
    shot = DATA_DIR / f"screenshot-{int(time.time())}.png"
    if shutil.which("gnome-screenshot"):
        return _safe_run(["gnome-screenshot", "-f", str(shot)], timeout=20)
    try:
        import pyautogui

        image = pyautogui.screenshot()
        image.save(shot)
        return ToolResult(True, f"Screenshot saved: {shot}")
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def type_text(text: str) -> ToolResult:
    try:
        import pyautogui

        pyautogui.write(text, interval=0.01)
        return ToolResult(True, "Text typed.")
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def press_hotkey(keys: str) -> ToolResult:
    try:
        import pyautogui

        key_list = [key.strip() for key in keys.split("+") if key.strip()]
        pyautogui.hotkey(*key_list)
        return ToolResult(True, f"Hotkey pressed: {'+'.join(key_list)}")
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def generate_new_skill(source_goal: str = "") -> str:
    created = time.ctime()
    return f'''"""Auto-generated Neo skill.

Created: {created}
Source goal: {source_goal}
"""

from __future__ import annotations

import json
import shutil


def system_health() -> str:
    """Return a compact local system health snapshot as JSON."""
    total, used, free = shutil.disk_usage("/")
    return json.dumps({{
        "disk_total_gb": round(total / (1024 ** 3), 2),
        "disk_used_gb": round(used / (1024 ** 3), 2),
        "disk_free_gb": round(free / (1024 ** 3), 2),
    }})
'''


def generate_network_pentest_code(source_goal: str = "") -> str:
    return f'''#!/usr/bin/env python3
"""Authorized network reconnaissance helper generated by Neo.

Source goal: {source_goal}

Scope:
- Non-destructive discovery only.
- Run only against systems you own or are explicitly authorized to test.
- Requires --confirm-authorized before any scan.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import shutil
import subprocess
import sys
from pathlib import Path


SCAN_MODES = {{
    "ping": ["nmap", "-sn"],
    "quick": ["nmap", "-Pn", "-T3", "-F"],
    "service": ["nmap", "-Pn", "-T3", "-sV", "--version-light"],
    "top": ["nmap", "-Pn", "-T3", "--top-ports", "100"],
}}


def private_or_local(target: str) -> bool:
    host = target.split("/", 1)[0].strip("[]")
    if host in {{"localhost", "ip6-localhost"}}:
        return True
    try:
        if "/" in target:
            network = ipaddress.ip_network(target, strict=False)
            return network.is_private or network.is_loopback or network.is_link_local
        address = ipaddress.ip_address(host)
        return address.is_private or address.is_loopback or address.is_link_local
    except ValueError:
        return False


def run_scan(target: str, mode: str) -> dict:
    if not shutil.which("nmap"):
        return {{"ok": False, "error": "nmap not found in PATH"}}
    args = SCAN_MODES[mode] + [target]
    proc = subprocess.run(args, capture_output=True, text=True, timeout=300, check=False)
    output = (proc.stdout + proc.stderr).strip()
    return {{"ok": proc.returncode == 0, "command": args, "output": output}}


def main() -> int:
    parser = argparse.ArgumentParser(description="Authorized network recon helper")
    parser.add_argument("target", help="Target host or CIDR, e.g. localhost or 192.168.56.0/24")
    parser.add_argument("--mode", choices=sorted(SCAN_MODES), default="quick")
    parser.add_argument("--confirm-authorized", action="store_true", help="Confirm you own or are authorized to test target")
    parser.add_argument("--allow-external", action="store_true", help="Allow explicitly authorized external targets")
    parser.add_argument("--json", action="store_true", help="Print JSON result")
    args = parser.parse_args()

    if not args.confirm_authorized:
        print("Refusing to scan: pass --confirm-authorized after confirming written scope.", file=sys.stderr)
        return 2
    if not args.allow_external and not private_or_local(args.target):
        print("Refusing external target without --allow-external and explicit authorization.", file=sys.stderr)
        return 2

    result = run_scan(args.target, args.mode)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(result.get("output") or result.get("error", "No output"))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
'''


def write_pentest_code(path: str, source_goal: str = "") -> ToolResult:
    try:
        p = Path(path).expanduser()
        if not p.is_absolute():
            p = (BASE_DIR / p).resolve()
        generated_root = GENERATED_DIR.resolve()
        p.parent.mkdir(parents=True, exist_ok=True)
        if generated_root not in p.resolve().parents and p.resolve() != generated_root:
            return ToolResult(False, error=f"Refusing to write outside generated directory: {p}")
        p.write_text(generate_network_pentest_code(source_goal), encoding="utf-8")
        p.chmod(0o755)
        return ToolResult(
            True,
            "Saya buat skrip recon pentest aman untuk target terotorisasi.\\n"
            f"File: {p}\\n"
            "Contoh: python3 generated/network_recon_authorized.py localhost --mode quick --confirm-authorized",
        )
    except Exception as exc:
        return ToolResult(False, error=str(exc))


def execute_safe_action(step: Step) -> ToolResult:
    action = step.action
    target = step.target
    params = step.params
    log("exec", f"safe {action} {target}")

    if action == "list_dir":
        return perceive_dir(str(target))
    if action == "find_old":
        return find_old_files(str(target), int(params.get("days", 7)))
    if action == "disk_info":
        return disk_info(str(target or "/"))
    if action == "process_list":
        return process_list()
    if action == "local_networks":
        return local_network_info()
    if action == "write_note":
        return append_note(str(target), str(params.get("content", "")))
    if action == "write_pentest_code":
        return write_pentest_code(str(target), str(params.get("source_goal", "")))
    if action == "open_vscode_folder":
        return open_vscode_folder(str(target))
    if action == "open_app":
        return open_app(str(target))
    if action == "screenshot":
        return take_screenshot()
    if action == "pentest_preflight":
        return pentest_preflight(str(target))
    if action == "reply":
        return ToolResult(True, str(target))
    if action == "help":
        return ToolResult(
            True,
            "Try: chat open vscode, chat disk status, chat pentest localhost quick, "
            "authorize example.com lab-target, pending, approve <id>.",
        )
    return ToolResult(False, error=f"Unknown safe action: {action}")


def execute_real_action(step: Step) -> ToolResult:
    action = step.action
    target = step.target
    params = step.params
    log("exec", f"real {action} {target}")

    if action == "delete_old":
        root = Path(str(target)).expanduser().resolve()
        if root != Path("/tmp"):
            return ToolResult(False, error="delete_old is restricted to /tmp")
        days = int(params.get("days", 7))
        cutoff = time.time() - days * 86400
        deleted = []
        try:
            for child in root.iterdir():
                if child.is_file() and child.stat().st_mtime < cutoff:
                    child.unlink()
                    deleted.append(str(child))
            return ToolResult(True, "\n".join(deleted) or "No files deleted.")
        except Exception as exc:
            return ToolResult(False, error=str(exc))
    if action == "self_code":
        SKILL_DIR.mkdir(parents=True, exist_ok=True)
        path = SKILL_DIR / f"skill_{int(time.time())}.py"
        path.write_text(generate_new_skill(str(params.get("source_goal", ""))), encoding="utf-8")
        return ToolResult(True, f"New skill written: {path}")
    if action == "type_text":
        return type_text(str(target))
    if action == "hotkey":
        return press_hotkey(str(target))
    if action == "pentest_nmap":
        return run_nmap_scan(str(target), str(params.get("mode", "quick")))
    if action == "web_headers":
        return fetch_http_headers(str(target))
    return execute_safe_action(step)


def speak(text: str) -> None:
    if TTS_OK:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    else:
        print(f"TTS unavailable: {text}")


def voice_listen(model_path: str = "models/vosk-model-small", duration: int = 5) -> Optional[str]:
    if not VOSK_OK:
        print("Voice module unavailable. Install vosk and sounddevice.")
        return None
    model_dir = BASE_DIR / model_path
    if not model_dir.is_dir():
        print(f"Voice model not found: {model_dir}")
        return None
    model = Model(str(model_dir))
    recognizer = KaldiRecognizer(model, 16000)
    print("Listening...")
    recording = sd.rec(int(duration * 16000), samplerate=16000, channels=1, dtype="int16")
    sd.wait()
    data = recording.tobytes()
    result = json.loads(recognizer.Result() if recognizer.AcceptWaveform(data) else recognizer.FinalResult())
    text = result.get("text", "").strip()
    return text or None


def print_pending(wait: bool = False) -> None:
    pending = list_pending()
    if wait and not pending:
        wait_for_pending(timeout=2.0)
        pending = list_pending()
    if not pending:
        print("No pending actions.")
        return
    for item in pending:
        step: Step = item["step"]
        print(f"ID {item['id']}: {step.action} {step.target} params={step.params} from '{item['plan_goal']}'")


def print_results(limit: int = 10) -> None:
    rows = latest_results(limit)
    if not rows:
        print("No results yet.")
        return
    for row in rows:
        print(f"#{row['id']} {row['status']} {row['action']} {row['target']}")
        print(_brief(row["output"] or "", 300))


def handle_tool_command(parts: List[str]) -> None:
    if not parts:
        print("Usage: tool pentest <target> [quick|service|ping|top] | tool vscode [path] | tool status")
        return
    name = parts[0]
    if name == "pentest":
        target = parts[1] if len(parts) > 1 else "localhost"
        mode = parts[2] if len(parts) > 2 else "quick"
        plan = create_plan(f"pentest {target} {mode}", {"target": target, "mode": mode})
        enqueue_plan(plan)
        print(f"Saya cek scope dan target {target} dulu. Kalau aman, scan {mode} akan masuk pending approval.")
        pending = wait_for_pending(plan["goal"], timeout=3.0)
        if pending:
            print(f"Approval needed: approve {pending['id']}  (atau: approve last)")
        return
    if name == "headers":
        target = parts[1] if len(parts) > 1 else "localhost"
        plan = create_plan(f"http headers {target}", {"target": target})
        enqueue_plan(plan)
        print(f"Saya cek target {target} dulu. Jika scope valid, HTTP header check akan masuk pending approval.")
        pending = wait_for_pending(plan["goal"], timeout=3.0)
        if pending:
            print(f"Approval needed: approve {pending['id']}  (atau: approve last)")
        return
    if name == "vscode":
        path = parts[1] if len(parts) > 1 else str(BASE_DIR)
        plan = create_plan("open vscode", {"path": path})
        enqueue_plan(plan)
        return
    if name == "status":
        print(execute_safe_action(Step("disk_info", "/")).output)
        return
    print(f"Unknown tool: {name}")


def resolve_pending_id(parts: List[str]) -> Optional[int]:
    if len(parts) < 2:
        pending = latest_pending()
        return int(pending["id"]) if pending else None

    token = parts[1].strip().lower()
    if token in {"last", "latest", "terakhir"}:
        pending = latest_pending()
        return int(pending["id"]) if pending else None
    if token in {"<id>", "id"}:
        return None
    try:
        return int(token)
    except ValueError:
        return None


def approve_all_pending(approve: bool) -> List[Dict[str, Any]]:
    results = []
    while True:
        pending = latest_pending()
        if not pending:
            break
        result = approve_pending(int(pending["id"]), approve)
        if result:
            results.append(result)
    return results


def run_self_test() -> int:
    init_db()
    load_qtable()
    get_learner()
    plan = create_plan("pentest localhost quick", {})
    preflight = execute_safe_action(plan["steps"][0])
    checks = {
        "db": DB.exists(),
        "intent": plan["intent"] == "pentest",
        "steps": len(plan["steps"]) == 2,
        "preflight_success": preflight.success,
        "sklearn": SKLEARN_OK,
        "tts_optional": TTS_OK,
        "voice_optional": VOSK_OK,
    }
    print(json.dumps(checks, indent=2))
    return 0 if checks["db"] and checks["intent"] and checks["steps"] else 1


def run_cli(workers_count: int = 2) -> None:
    init_db()
    load_qtable()
    get_learner()

    print("===== Neo - Neural Execute operator =====")
    print(f"Root: {BASE_DIR}")
    print("Commands: chat <text>, tool <name>, authorize <target> [note], pending, approve <id|last>, reject <id|last>")
    print("          authorized, results, skills [query], voice, self-test, exit")
    print("          You can also type natural language directly, e.g. hi neo or disk status.")
    print("Example:  chat open visual studio code")
    print("Example:  authorize 192.168.56.101 lab-vm")
    print("Example:  chat pentest 192.168.56.101 service")
    print("--------------------------------------------")

    stop_event = threading.Event()
    workers = [
        threading.Thread(target=worker_loop, args=(i, stop_event), daemon=True)
        for i in range(workers_count)
    ]
    for worker in workers:
        worker.start()

    try:
        while True:
            try:
                raw = normalize_cli_input(input("neo> "))
            except EOFError:
                break
            if not raw:
                continue
            if raw in {"exit", "quit"}:
                break
            if raw == "pending":
                print_pending(wait=True)
                continue
            if raw == "authorized":
                rows = authorized_targets()
                if not rows:
                    print("No external targets authorized. Local/private targets are allowed by default.")
                for row in rows:
                    print(f"{row['target']} - {row['note']} ({time.ctime(row['ts'])})")
                continue
            if raw.startswith("authorize "):
                _, target, *note_parts = raw.split()
                note = " ".join(note_parts) or "user-authorized"
                print(f"Authorized: {authorize_target(target, note)}")
                continue
            if raw == "approve all":
                print(json.dumps(approve_all_pending(True) or [{"error": "No pending actions"}], indent=2))
                continue
            if raw.startswith("approve"):
                pid = resolve_pending_id(raw.split())
                if pid is None:
                    print("Tidak ada ID pending yang valid. Pakai `pending`, lalu `approve <id>` atau `approve last`.")
                    continue
                result = approve_pending(pid, True)
                print(json.dumps(result or {"error": "ID not found"}, indent=2))
                continue
            if raw == "reject all":
                print(json.dumps(approve_all_pending(False) or [{"error": "No pending actions"}], indent=2))
                continue
            if raw.startswith("reject"):
                pid = resolve_pending_id(raw.split())
                if pid is None:
                    print("Tidak ada ID pending yang valid. Pakai `pending`, lalu `reject <id>` atau `reject last`.")
                    continue
                result = approve_pending(pid, False)
                print(json.dumps(result or {"error": "ID not found"}, indent=2))
                continue
            if raw.startswith("chat "):
                goal = raw[5:].strip()
                plan = create_plan(goal)
                enqueue_plan(plan)
                print(f"Queued intent={plan['intent']} priority={plan['priority']}")
                if plan.get("skills"):
                    labels = ", ".join(skill["path"] for skill in plan["skills"][:3])
                    print(f"Skills: {labels}")
                continue
            if raw.startswith("skills"):
                query = raw[6:].strip() or " ".join(["coding", "security", "lab"])
                matches = match_project_skills(query, limit=8)
                if not matches:
                    print("No matching skills.")
                for match in matches:
                    tags = ", ".join(match["tags"])
                    tools = ", ".join(match["mcp_tools"])
                    print(f"{match['score']:>3} {match['path']} | {match['title']} | tags={tags} | tools={tools}")
                continue
            if raw.startswith("tool "):
                handle_tool_command(raw.split()[1:])
                continue
            if raw == "results":
                print_results()
                continue
            if raw == "voice":
                text = voice_listen()
                if text:
                    print(f"Heard: {text}")
                    enqueue_plan(create_plan(text))
                continue
            if raw == "self-test":
                run_self_test()
                continue
            if is_greeting(raw):
                print("Halo, saya Neo. Siap bantu coding, operasi komputer, dan lab pentest yang terotorisasi.")
                continue

            plan = create_plan(raw)
            enqueue_plan(plan)
            print(f"Queued intent={plan['intent']} priority={plan['priority']}")
            if plan.get("skills"):
                labels = ", ".join(skill["path"] for skill in plan["skills"][:3])
                print(f"Skills: {labels}")
    finally:
        stop_event.set()
        for worker in workers:
            worker.join(timeout=2)
        print("Neo shut down.")


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Neo - Neural Execute operator local computer and coding assistant")
    parser.add_argument("--self-test", action="store_true", help="run startup checks and exit")
    parser.add_argument("--workers", type=int, default=2, help="worker pool size")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    if args.self_test:
        return run_self_test()
    run_cli(max(1, args.workers))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
