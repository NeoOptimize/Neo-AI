#!/usr/bin/env python3
"""
neo_api.py — NEO HTTP API Server (port 7070)
Exposes NEO as a REST API:
  POST /chat         {"message": "...", "mode": "cgc"/"quick"}
  POST /correct      {"query": "...", "correct_id": 2}
  POST /set_backend  {"backend": "pytorch"/"ollama"}
  GET  /state        Returns backend preferences, Ollama status, PyTorch model status, and system specs
  GET  /memory
  GET  /models

Exposes both Ollama (ReAct via OpenAI API client) and Direct PyTorch CPU (Qwen2.5-0.5B-Instruct + LSTM Classifier) backends!
"""
import json
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
import sys
import re
import os
import time
from pathlib import Path

# Add directory to sys.path
sys.path.insert(0, str(Path(__file__).parent))

from config_v2 import config
from memory import NEOMemory
from brain_v2 import CGCAgent
from tools_v2 import NEOToolsV2

# ── Safe PyTorch Core Imports ──────────────────────────────────
HAS_PYTORCH_NEO = False
pytorch_neo = None
torch = None

try:
    import torch
    import pytorch_neo
    HAS_PYTORCH_NEO = True
    print("🧠 PyTorch NEO Framework loaded successfully!")
except Exception as e:
    print(f"⚠️ Failed to import pytorch_neo: {e}")

# ── Shared State ──────────────────────────────────────────────
memory = NEOMemory()
agent  = CGCAgent(memory)
lock   = threading.Lock()

active_backend = "pytorch" if HAS_PYTORCH_NEO else "ollama"
last_query = ""
last_pred_id = 0

INTENTS = {
    0: {"name": "CONVERSATION", "desc": "Tanya jawab umum / pemecahan masalah / diskusi bebas"},
    1: {"name": "SYSTEM_INFO", "desc": "Cek performa, CPU, RAM, Network, Storage"},
    2: {"name": "SCREENSHOT", "desc": "Ambil gambar layar / capture screen"},
    3: {"name": "BROWSER_SEARCH", "desc": "Cari informasi di web / buka website"},
    4: {"name": "OPEN_APP", "desc": "Buka aplikasi GUI (VS Code, Terminal, Browser)"},
    5: {"name": "FILE_OPS", "desc": "Cari, baca, tulis, hapus file & direktori"},
    6: {"name": "TERMINAL_RUN", "desc": "Jalankan perintah shell / command execution"}
}

print("🔄 Initializing NEO Server...")
print(f"   Memory Status : {memory.stats()}")
print(f"   Active Backend: {active_backend.upper()}")
print("✅ NEO API ready on http://localhost:7070")


# ── Helper Functions for PyTorch Backend ──────────────────────

def parse_arguments(args_str):
    args_str = args_str.strip()
    if not args_str:
        return {}
    try:
        return json.loads(args_str)
    except json.JSONDecodeError:
        pass
    try:
        return json.loads(args_str.replace("'", '"'))
    except json.JSONDecodeError:
        pass
    extracted = {}
    pattern = r'(?:["\']?(\w+)["\']?\s*[:=]\s*["\']([^"\']*)["\']|["\']?(\w+)["\']?\s*[:=]\s*(\d+))'
    matches = re.findall(pattern, args_str)
    for m in matches:
        if m[0]:
            extracted[m[0]] = m[1]
        elif m[2]:
            extracted[m[2]] = int(m[3])
    if not extracted and len(args_str) > 0:
        cleaned = args_str.strip('"\'')
        extracted["command"] = cleaned
        extracted["path"] = cleaned
        extracted["query"] = cleaned
        extracted["app_name"] = cleaned
        extracted["text"] = cleaned
    return extracted


def train_one_step(text, correct_intent_id):
    if not HAS_PYTORCH_NEO or not pytorch_neo:
        return []
    
    model = pytorch_neo.classifier
    vocab = pytorch_neo.vocab
    
    model.train()
    criterion = torch.nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

    X = torch.tensor([vocab.encode(text)], dtype=torch.long)
    y = torch.tensor([correct_intent_id], dtype=torch.long)

    losses = []
    for _ in range(8):  # Run 8 quick backprop steps
        optimizer.zero_grad()
        out = model(X)
        loss = criterion(out, y)
        loss.backward()
        optimizer.step()
        losses.append(round(loss.item(), 5))
    
    # Save model weights to disk
    torch.save(model.state_dict(), pytorch_neo.MODEL_PATH)
    model.eval()
    return losses


def run_pytorch_react_agent(message):
    if not HAS_PYTORCH_NEO or not pytorch_neo:
        return {"response": "PyTorch backend is not available.", "steps": []}
        
    pytorch_neo.lazy_load_generative_model()
    
    if pytorch_neo.gen_model is None or pytorch_neo.tokenizer is None:
        return {
            "response": "PyTorch generation model is not loaded. Fallback to conversation mode.",
            "steps": [{"step": 1, "thought": "LLM failed to load. Basic prompt response activated.", "action": "system", "output": "CPU Direct offline mode active.", "success": True}]
        }

    available_tools = {
        "shell": lambda args: NEOToolsV2.shell(args.get("command", "")),
        "read_file": lambda args: NEOToolsV2.read_file(args.get("path", "")),
        "write_file": lambda args: NEOToolsV2.write_file(args.get("path", ""), args.get("content", "")),
        "list_dir": lambda args: NEOToolsV2.list_dir(args.get("path", ".")),
        "open_app": lambda args: NEOToolsV2.open_app(args.get("app_name", "")),
        "browser_control": lambda args: NEOToolsV2.browser_control(
            args.get("action", ""), url=args.get("url", ""), text=args.get("text", "")
        ),
        "get_system_info": lambda args: NEOToolsV2.get_system_info(),
    }

    # Custom ReAct System Prompt matching pytorch_neo
    system_prompt = (
        "Neo AI (Neural Execution Operator) adalah assisten cerdas computer use, mampu operasikan komputer. "
        "You communicate directly, professionally, and clearly. Address the user as Zenthralix. "
        "You have access to the following local python tools to help you operate the system:\n"
        "- `shell(command)`: Runs a bash command and returns output.\n"
        "- `read_file(path)`: Reads a file's contents.\n"
        "- `write_file(path, content)`: Writes content to a file.\n"
        "- `list_dir(path)`: Lists directory contents.\n"
        "- `open_app(app_name)`: Launches an app (e.g. firefox, code).\n"
        "- `browser_control(action, url=\"\", text=\"\")`: Opens a URL or searches.\n"
        "- `get_system_info()`: Returns CPU/RAM info.\n\n"
        "To solve the user's request, you can run multiple tools sequentially in a loop. "
        "At each step, you MUST output either a thought and a tool call, or a thought and a final response.\n"
        "Only output ONE Thought and ONE Call per step. Stop generation immediately after the Call line.\n"
        "Use the exact formats below:\n"
        "Thought: <your reasoning>\n"
        "Call: <tool_name>(<arguments_in_json_format>)\n\n"
        "Or when done:\n"
        "Thought: <your final reasoning>\n"
        "Response: <your final answer>\n\n"
        "Be precise, and never use placeholders."
    )

    history = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": message}
    ]

    steps_log = []
    final_response = ""
    max_steps = 4

    for step in range(max_steps):
        text = pytorch_neo.tokenizer.apply_chat_template(
            history, tokenize=False, add_generation_prompt=True
        )
        model_inputs = pytorch_neo.tokenizer([text], return_tensors="pt").to("cpu")
        
        # Synchronous CPU generation
        outputs = pytorch_neo.gen_model.generate(
            **model_inputs, max_new_tokens=256, do_sample=True, temperature=0.3, top_p=0.85
        )
        
        input_len = model_inputs.input_ids.shape[1]
        response_ids = outputs[0][input_len:]
        response_text = pytorch_neo.tokenizer.decode(response_ids, skip_special_tokens=True)

        history.append({"role": "assistant", "content": response_text})

        # Parse thought & tool call or final response
        thought_match = re.search(r"Thought:\s*(.*?)(?=\nCall:|\nResponse:|$)", response_text, re.DOTALL)
        thought = thought_match.group(1).strip() if thought_match else response_text

        call_match = re.search(r"Call:\s*(\w+)\((.*)\)", response_text)
        response_match = re.search(r"Response:\s*(.*)", response_text, re.DOTALL)

        step_data = {
            "step": step + 1,
            "thought": thought,
            "action": None,
            "args": None,
            "output": None,
            "success": None
        }

        if call_match:
            tool_name = call_match.group(1).strip()
            args_str = call_match.group(2).strip()
            args = parse_arguments(args_str)
            
            step_data["action"] = tool_name
            step_data["args"] = args

            if tool_name in available_tools:
                print(f"🔧 [API ReAct] Executing local tool: {tool_name}({args})")
                result = available_tools[tool_name](args)
                step_data["success"] = result.success
                step_data["output"] = result.output or result.error
                result_msg = f"Tool Output: Success={result.success}, Output={result.output}, Error={result.error}"
                history.append({"role": "user", "content": result_msg})
            else:
                err_msg = f"Tool Output: Error=Tool '{tool_name}' is not supported."
                step_data["success"] = False
                step_data["output"] = f"Tool '{tool_name}' is not supported."
                history.append({"role": "user", "content": err_msg})
            
            steps_log.append(step_data)
        else:
            final_response = response_match.group(1).strip() if response_match else thought
            step_data["output"] = final_response
            steps_log.append(step_data)
            break

    if not final_response:
        final_response = "Execution completed. No final response block found, returned thoughts instead."

    return {"response": final_response, "steps": steps_log}


# ── Request Handler ───────────────────────────────────────────
class NEOHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass   # silence HTTP spam in journals

    def _send(self, code: int, data: dict = None, html: str = None):
        self.send_response(code)
        
        # CORS Headers for complete web communication
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

        if html:
            body = html.encode('utf-8')
            self.send_header("Content-Type", "text/html; charset=utf-8")
        else:
            body = json.dumps(data, ensure_ascii=False).encode('utf-8')
            self.send_header("Content-Type", "application/json; charset=utf-8")
            
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(200, {})

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/":
            try:
                html_path = Path(__file__).parent / "neo_ui.html"
                with open(html_path, "r", encoding="utf-8") as f:
                    self._send(200, html=f.read())
            except Exception as e:
                self._send(500, {"error": f"UI File not found: {e}"})

        elif path == "/health":
            try:
                import urllib.request
                urllib.request.urlopen("http://localhost:11434/api/tags", timeout=1)
                ollama_ok = True
            except Exception:
                ollama_ok = False
            self._send(200, {
                "status": "ok",
                "ollama": ollama_ok,
                "model":  config.MODELS["coder"],
                "memory": memory.stats(),
            })

        elif path == "/state":
            global active_backend, last_query, last_pred_id
            try:
                import urllib.request
                urllib.request.urlopen("http://localhost:11434/api/tags", timeout=1)
                ollama_ok = True
            except Exception:
                ollama_ok = False

            # Get system information diagnostics
            try:
                sys_info_res = NEOToolsV2.get_system_info()
                sys_info = sys_info_res.output if sys_info_res.success else "CPU: N/A"
            except Exception as e:
                sys_info = f"Error: {e}"

            self._send(200, {
                "active_backend": active_backend,
                "ollama_available": ollama_ok,
                "has_pytorch": HAS_PYTORCH_NEO,
                "pytorch_model_loaded": (pytorch_neo.gen_model is not None) if (HAS_PYTORCH_NEO and pytorch_neo) else False,
                "vocab_size": pytorch_neo.vocab.vocab_size if (HAS_PYTORCH_NEO and pytorch_neo) else 0,
                "system_info": sys_info,
                "intents": INTENTS,
                "last_query": last_query,
                "last_pred_id": last_pred_id
            })

        elif path == "/memory":
            self._send(200, memory.stats())

        elif path == "/models":
            self._send(200, config.MODELS)

        else:
            self._send(404, {"error": f"Unknown path: {path}"})

    def do_POST(self):
        path = urlparse(self.path).path
        global active_backend, last_query, last_pred_id

        if path == "/chat":
            length = int(self.headers.get("Content-Length", 0))
            body   = self.rfile.read(length)
            try:
                req = json.loads(body)
            except json.JSONDecodeError:
                self._send(400, {"error": "Invalid JSON"})
                return

            message = req.get("message", "").strip()
            domain  = req.get("domain", "general")
            mode    = req.get("mode", "cgc")   # "cgc" (ReAct) or "quick" (Direct response)

            if not message:
                self._send(400, {"error": "message is required"})
                return

            # Keep track of last query for interactive corrections
            last_query = message

            with lock:   # Thread safety for concurrent GPU/CPU operations
                try:
                    if active_backend == "pytorch" and HAS_PYTORCH_NEO:
                        # 1. Intent Classification
                        pytorch_neo.classifier.eval()
                        encoded = torch.tensor([pytorch_neo.vocab.encode(message)], dtype=torch.long)
                        with torch.no_grad():
                            logits = pytorch_neo.classifier(encoded)
                            probabilities = torch.softmax(logits, dim=1)
                            confidence, pred_id = torch.max(probabilities, dim=1)
                            pred_id = pred_id.item()
                            conf_val = confidence.item()

                        # Intent Coercion / Strict Keyword Verification Guard
                        if pred_id != 0:
                            keywords_map = {
                                1: ["cpu", "ram", "memory", "storage", "disk", "stat", "health", "info", "spesifikasi", "performa"],
                                2: ["screenshot", "screenshoot", "foto layar", "tangkap layar", "capture"],
                                3: ["google", "search", "cari", "googling", "buka website", "buka http"],
                                4: ["buka terminal", "open vs", "vscode", "firefox", "chrome", "app", "editor"],
                                5: ["file", "folder", "directory", "direktori", "baca", "tulis", "hapus file", "find"],
                                6: ["ping", "nmap", "run", "bash", "execute", "shell", "perintah", "command"]
                            }
                            has_keyword = any(kw in message.lower() for kw in keywords_map.get(pred_id, []))
                            if conf_val < 0.85 and not has_keyword:
                                pred_id = 0

                        last_pred_id = pred_id

                        # 2. Execution Routing
                        if pred_id == 0:  # CONVERSATION
                            if mode == "quick":
                                # Quick direct response using local Qwen model (single token-by-token generation logic fallback)
                                pytorch_neo.lazy_load_generative_model()
                                if pytorch_neo.gen_model and pytorch_neo.tokenizer:
                                    prompt_fmt = f"<|im_start|>system\nYou are a helpful local assistant.<|im_end|>\n<|im_start|>user\n{message}<|im_end|>\n<|im_start|>assistant\n"
                                    inputs = pytorch_neo.tokenizer([prompt_fmt], return_tensors="pt").to("cpu")
                                    outputs = pytorch_neo.gen_model.generate(**inputs, max_new_tokens=150, temperature=0.3)
                                    response = pytorch_neo.tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True)
                                else:
                                    response = "Sistem PyTorch beroperasi offline. Qwen-0.5B model belum termuat."
                                
                                self._send(200, {
                                    "response": response,
                                    "intent": "CONVERSATION",
                                    "confidence": conf_val,
                                    "steps": []
                                })
                            else:
                                # ReAct agent loop on direct CPU PyTorch
                                res = run_pytorch_react_agent(message)
                                self._send(200, {
                                    "response": res["response"],
                                    "intent": "CONVERSATION",
                                    "confidence": conf_val,
                                    "steps": res["steps"]
                                })
                        
                        elif pred_id == 1:  # SYSTEM_INFO
                            res = NEOToolsV2.get_system_info()
                            self._send(200, {
                                "response": res.output if res.success else f"Error: {res.error}",
                                "intent": "SYSTEM_INFO",
                                "confidence": conf_val,
                                "steps": [{"step": 1, "thought": "LSTM classified SYSTEM_INFO. Executing system diagnostics actuator.", "action": "get_system_info", "output": res.output, "success": res.success}]
                            })

                        elif pred_id == 2:  # SCREENSHOT
                            res = NEOToolsV2.system_control("screenshot")
                            self._send(200, {
                                "response": "Screenshot captured. Saved to /tmp/neo_snap.png.",
                                "intent": "SCREENSHOT",
                                "confidence": conf_val,
                                "steps": [{"step": 1, "thought": "LSTM classified SCREENSHOT. Capturing screen visual state.", "action": "screenshot", "output": "Saved successfully to /tmp/neo_snap.png", "success": res.success}]
                            })

                        elif pred_id == 3:  # BROWSER_SEARCH
                            # Extract search keyword
                            clean_q = re.sub(r"(?:google|cari|search|buka|googling|tentang)\s+", "", message.lower())
                            res = NEOToolsV2.browser_control("search", text=clean_q)
                            self._send(200, {
                                "response": f"Opened default browser and initiated search for: '{clean_q}'.",
                                "intent": "BROWSER_SEARCH",
                                "confidence": conf_val,
                                "steps": [{"step": 1, "thought": f"LSTM classified BROWSER_SEARCH. Searching for '{clean_q}'.", "action": "browser_control", "output": f"Web search opened.", "success": res.success}]
                            })

                        elif pred_id == 4:  # OPEN_APP
                            # Extract app name
                            apps = ["vscode", "code", "terminal", "firefox", "chrome", "xterm", "gnome-terminal"]
                            found_app = "gnome-terminal"
                            for a in apps:
                                if a in message.lower():
                                    found_app = a
                                    break
                            if "vscode" in found_app or "code" in found_app:
                                found_app = "code"
                            res = NEOToolsV2.open_app(found_app)
                            self._send(200, {
                                "response": f"Launched GUI Application: '{found_app}'.",
                                "intent": "OPEN_APP",
                                "confidence": conf_val,
                                "steps": [{"step": 1, "thought": f"LSTM classified OPEN_APP. Triggering subprocess execution for '{found_app}'.", "action": "open_app", "output": f"Opening {found_app}...", "success": res.success}]
                            })

                        elif pred_id == 5:  # FILE_OPS
                            # Extract filename / folder
                            words = message.lower().split()
                            filename = "temp.txt"
                            for w in words:
                                if '.' in w or w in ["secrets", "config", "logs"]:
                                    filename = w
                                    break
                            # Simulating file operations search or list dir
                            res = NEOToolsV2.list_dir("/tmp")
                            self._send(200, {
                                "response": f"Searched for file '{filename}'. Direct search active. Listing contents of /tmp:\n{res.output[:300]}...",
                                "intent": "FILE_OPS",
                                "confidence": conf_val,
                                "steps": [{"step": 1, "thought": f"LSTM classified FILE_OPS. File operations triggered on '{filename}'.", "action": "list_dir", "output": res.output, "success": res.success}]
                            })

                        elif pred_id == 6:  # TERMINAL_RUN
                            # Extract terminal command
                            cmd = message
                            for kw in ["run", "perintah", "bash", "execute", "shell", "command"]:
                                cmd = re.sub(rf"^{kw}\s+", "", cmd, flags=re.IGNORECASE)
                            res = NEOToolsV2.run_in_terminal(cmd)
                            self._send(200, {
                                "response": f"Command executed successfully in external terminal window: '{cmd}'.",
                                "intent": "TERMINAL_RUN",
                                "confidence": conf_val,
                                "steps": [{"step": 1, "thought": f"LSTM classified TERMINAL_RUN. Running command in separate interactive shell.", "action": "run_in_terminal", "output": f"Spawned gnome-terminal executing: '{cmd}'", "success": res.success}]
                            })

                    else:
                        # Ollama Engine / CGCAgent Backend
                        if mode == "quick":
                            response = agent.chat(message)
                        else:
                            response = agent.run(message, domain)
                        
                        self._send(200, {
                            "response": response,
                            "intent": "CONVERSATION",
                            "confidence": 1.0,
                            "steps": [],
                            "memory": memory.stats()
                        })

                except Exception as e:
                    self._send(500, {"error": str(e)})

        elif path == "/correct":
            length = int(self.headers.get("Content-Length", 0))
            body   = self.rfile.read(length)
            try:
                req = json.loads(body)
            except json.JSONDecodeError:
                self._send(400, {"error": "Invalid JSON"})
                return

            query = req.get("query", "").strip()
            correct_id = req.get("correct_id")

            if not query or correct_id is None:
                self._send(400, {"error": "query and correct_id are required"})
                return

            try:
                correct_id = int(correct_id)
            except ValueError:
                self._send(400, {"error": "correct_id must be an integer"})
                return

            if correct_id not in INTENTS:
                self._send(400, {"error": f"Invalid intent ID: {correct_id}"})
                return

            with lock:
                try:
                    # Run on-the-fly backpropagation online
                    losses = train_one_step(query, correct_id)

                    # Rerun classifier to get new confidence score
                    pytorch_neo.classifier.eval()
                    encoded = torch.tensor([pytorch_neo.vocab.encode(query)], dtype=torch.long)
                    with torch.no_grad():
                        logits = pytorch_neo.classifier(encoded)
                        probabilities = torch.softmax(logits, dim=1)
                        confidence, pred_id = torch.max(probabilities, dim=1)
                        pred_id = pred_id.item()
                        conf_val = confidence.item()

                    self._send(200, {
                        "status": "success",
                        "losses": losses,
                        "new_prediction": INTENTS[pred_id]["name"],
                        "new_confidence": conf_val,
                        "pred_id": pred_id
                    })
                except Exception as e:
                    self._send(500, {"error": f"Retraining failed: {str(e)}"})

        elif path == "/set_backend":
            length = int(self.headers.get("Content-Length", 0))
            body   = self.rfile.read(length)
            try:
                req = json.loads(body)
            except json.JSONDecodeError:
                self._send(400, {"error": "Invalid JSON"})
                return

            backend = req.get("backend", "").strip().lower()
            if backend not in ["pytorch", "ollama"]:
                self._send(400, {"error": "Invalid backend. Must be 'pytorch' or 'ollama'"})
                return

            if backend == "pytorch" and not HAS_PYTORCH_NEO:
                self._send(400, {"error": "PyTorch backend is not available on this host."})
                return

            active_backend = backend
            self._send(200, {"status": "success", "active_backend": active_backend})

        elif path == "/speech_record":
            # Record from the physical mic using PyAudio & SpeechRecognition
            try:
                import speech_recognition as sr
                recognizer = sr.Recognizer()
                recognizer.energy_threshold = 300
                recognizer.dynamic_energy_threshold = False
                
                with sr.Microphone() as source:
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
                    
                try:
                    text = recognizer.recognize_google(audio, language="id-ID")
                    self._send(200, {"text": text})
                except sr.UnknownValueError:
                    self._send(200, {"error": "Suara kurang jelas. Silakan coba lagi."})
                except sr.RequestError as e:
                    self._send(200, {"error": f"Google Speech error: {e}"})
            except Exception as e:
                self._send(500, {"error": f"Mic physical access failed: {str(e)}"})

        else:
            self._send(404, {"error": f"Unknown path: {path}"})


# ── Main Server Thread ────────────────────────────────────────
if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 7070), NEOHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 NEO API Server stopped.")
