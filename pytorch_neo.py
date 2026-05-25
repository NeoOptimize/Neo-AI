#!/usr/bin/env python3
"""
N.E.O. (Neural Execution Operator)
Independent PyTorch AI Agent Framework
Created for Zenthralix | Zenthralix SOC Lab

This system implements a local, deep learning-based AI agent using PyTorch
completely independent of Ollama or any external API. It utilizes:
1. A custom trained LSTM intent classifier with online training.
2. A real local Generative Language Model (Qwen2.5-0.5B-Instruct) loaded directly via 
   PyTorch & Hugging Face Transformers for authentic, dynamic conversations with 
   token-by-token streaming output on CPU.
3. Integration with NEOToolsV2 for direct operating system control.
"""

import os
import sys
import json
import re
import time
from threading import Thread
import torch
import torch.nn as nn
import torch.optim as optim

# Import NEO V2 Tools
sys.path.insert(0, os.path.expanduser("~/neo-ai"))
try:
    from tools_v2 import NEOToolsV2
except ImportError:
    class NEOToolsV2:
        @staticmethod
        def system_control(action, val=""): return type('R', (), {'success':True, 'output':f'Mock {action}'})
        @staticmethod
        def get_system_info(): return type('R', (), {'success':True, 'output':'Mock CPU: 5%'})
        @staticmethod
        def list_dir(p): return type('R', (), {'success':True, 'output':'Mock list'})
        @staticmethod
        def shell(c): return type('R', (), {'success':True, 'output':'Mock shell'})

# --- CONFIGURATION & INTENT DEFINITIONS ---
INTENTS = {
    0: {"name": "CONVERSATION", "desc": "Tanya jawab umum / pemecahan masalah / diskusi bebas"},
    1: {"name": "SYSTEM_INFO", "desc": "Cek performa, CPU, RAM, Network, Storage"},
    2: {"name": "SCREENSHOT", "desc": "Ambil gambar layar / capture screen"},
    3: {"name": "BROWSER_SEARCH", "desc": "Cari informasi di web / buka website"},
    4: {"name": "OPEN_APP", "desc": "Buka aplikasi GUI (VS Code, Terminal, Browser)"},
    5: {"name": "FILE_OPS", "desc": "Cari, baca, tulis, hapus file & direktori"},
    6: {"name": "TERMINAL_RUN", "desc": "Jalankan perintah shell / command execution"}
}

MODEL_PATH = os.path.expanduser("~/.neo/pytorch_neo_model.pth")
VOCAB_PATH = os.path.expanduser("~/.neo/pytorch_neo_vocab.json")
os.makedirs(os.path.expanduser("~/.neo"), exist_ok=True)

# --- HYPERPARAMETERS ---
EMBEDDING_DIM = 64
HIDDEN_DIM = 64
EPOCHS = 100
LEARNING_RATE = 0.005
MAX_SEQ_LEN = 15

# --- INITIAL SEED TRAINING DATASET (Indonesian & English) ---
SEED_DATA = [
    # 0: CONVERSATION
    ("halo", 0),
    ("hello", 0),
    ("siapa kamu", 0),
    ("who are you", 0),
    ("introduce yourself", 0),
    ("apa kabar", 0),
    ("how are you doing", 0),
    ("terima kasih", 0),
    ("thank you", 0),
    ("good job", 0),
    ("bantu saya", 0),
    ("kamu bisa apa", 0),
    ("what can you do", 0),
    ("selamat pagi", 0),
    ("audit system", 0),
    ("bisakah anda audit system", 0),
    ("tolong jelaskan algoritma", 0),
    ("bagaimana cara belajar hacking", 0),
    ("buatkan saya resep masakan", 0),

    # 1: SYSTEM_INFO
    ("cek CPU", 1),
    ("info sistem", 1),
    ("cpu usage", 1),
    ("how is the cpu performance", 1),
    ("cek memory ram", 1),
    ("tampilkan status jaringan", 1),
    ("get system stats", 1),
    ("periksa disk space", 1),
    ("cek penyimpanan", 1),
    ("jaringan internet", 1),
    ("network info", 1),
    ("cek pemakaian memori", 1),
    ("bagaimana kondisi ram", 1),

    # 2: SCREENSHOT
    ("ambil screenshot", 2),
    ("capture screen", 2),
    ("foto layar", 2),
    ("screenshoot", 2),
    ("tangkap layar", 2),
    ("take a screenshot", 2),
    ("snapshot screen", 2),
    ("ambil gambar layar", 2),

    # 3: BROWSER_SEARCH
    ("buka google", 3),
    ("cari di web tentang hacking", 3),
    ("google search python tutorial", 3),
    ("search linux cheatsheet on google", 3),
    ("buka website github", 3),
    ("open browser and search", 3),
    ("cari informasi tentang wazuh siem", 3),
    ("googling cara belajar docker", 3),
    ("buka youtube", 3),

    # 4: OPEN_APP
    ("buka terminal", 4),
    ("open vs code", 4),
    ("jalankan vscode", 4),
    ("launch firefox browser", 4),
    ("buka aplikasi", 4),
    ("open text editor", 4),
    ("jalankan gnome-terminal", 4),
    ("open vscode", 4),
    ("buka browser chrome", 4),

    # 5: FILE_OPS
    ("cari file config", 5),
    ("find file secrets.txt", 5),
    ("tampilkan isi folder tmp", 5),
    ("list directory", 5),
    ("hapus file test.txt", 5),
    ("buat file baru", 5),
    ("read file logs.txt", 5),
    ("baca isi file config.py", 5),
    ("search files inside documents", 5),
    ("tulis file baru", 5),

    # 6: TERMINAL_RUN
    ("jalankan perintah nmap", 6),
    ("run shell ping google.com", 6),
    ("execute command ip addr", 6),
    ("command bash ls -la", 6),
    ("lakukan network scan", 6),
    ("run command docker ps", 6),
    ("perintah shell systemctl status", 6),
    ("execute command whoami", 6),
    ("ping target host", 6)
]

# --- TEXT PREPROCESSING & VOCABULARY ---
def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s\.\-]", "", text)
    return text.strip()

class Vocabulary:
    def __init__(self):
        self.word2idx = {"<PAD>": 0, "<UNK>": 1}
        self.idx2word = {0: "<PAD>", 1: "<UNK>"}
        self.vocab_size = 2

    def build_vocab(self, texts):
        for text in texts:
            for word in clean_text(text).split():
                if word not in self.word2idx:
                    self.word2idx[word] = self.vocab_size
                    self.idx2word[self.vocab_size] = word
                    self.vocab_size += 1

    def encode(self, text):
        encoded = []
        for word in clean_text(text).split():
            encoded.append(self.word2idx.get(word, 1))
        if len(encoded) < MAX_SEQ_LEN:
            encoded += [0] * (MAX_SEQ_LEN - len(encoded))
        else:
            encoded = encoded[:MAX_SEQ_LEN]
        return encoded

    def save(self, filepath):
        with open(filepath, 'w') as f:
            json.dump(self.word2idx, f)

    def load(self, filepath):
        with open(filepath, 'r') as f:
            self.word2idx = json.load(f)
        self.idx2word = {int(v): k for k, v in self.word2idx.items()}
        self.vocab_size = len(self.word2idx)

vocab = Vocabulary()

# --- PYTORCH INTENT CLASSIFIER MODEL ---
class NeoNet(nn.Module):
    def __init__(self, vocab_size, embedding_dim, hidden_dim, num_classes):
        super(NeoNet, self).__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        self.lstm = nn.LSTM(embedding_dim, hidden_dim, batch_first=True, bidirectional=True)
        self.dropout = nn.Dropout(0.3)
        self.fc = nn.Linear(hidden_dim * 2, num_classes)

    def forward(self, x):
        embedded = self.embedding(x)
        lstm_out, (hn, cn) = self.lstm(embedded)
        hn = torch.cat((hn[-2,:,:], hn[-1,:,:]), dim=1)
        out = self.dropout(hn)
        logits = self.fc(out)
        return logits

def train_classifier(epochs=EPOCHS, lr=LEARNING_RATE):
    print("[Classifier] Training PyTorch NEO Intent Classifier...")
    texts = [item[0] for item in SEED_DATA]
    labels = [item[1] for item in SEED_DATA]
    
    vocab.build_vocab(texts)
    vocab.save(VOCAB_PATH)

    X = torch.tensor([vocab.encode(t) for t in texts], dtype=torch.long)
    y = torch.tensor(labels, dtype=torch.long)

    model = NeoNet(vocab.vocab_size, EMBEDDING_DIM, HIDDEN_DIM, len(INTENTS))
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)

    model.train()
    for epoch in range(epochs):
        optimizer.zero_grad()
        outputs = model(X)
        loss = criterion(outputs, y)
        loss.backward()
        optimizer.step()
        if (epoch + 1) % 20 == 0:
            print(f"   Epoch [{epoch+1}/{epochs}] | Loss: {loss.item():.4f}")

    torch.save(model.state_dict(), MODEL_PATH)
    print("[Classifier] Intent Classifier trained and saved to:", MODEL_PATH)
    return model

def online_learn(model, text, correct_intent_id):
    model.train()
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.01)

    X = torch.tensor([vocab.encode(text)], dtype=torch.long)
    y = torch.tensor([correct_intent_id], dtype=torch.long)

    for _ in range(5):
        optimizer.zero_grad()
        out = model(X)
        loss = criterion(out, y)
        loss.backward()
        optimizer.step()
    
    torch.save(model.state_dict(), MODEL_PATH)
    print(f"[Online Learning] Intent Classifier weights updated. Loss: {loss.item():.4f}")

# --- INITIALIZE INTENT CLASSIFIER ---
if not os.path.exists(MODEL_PATH) or not os.path.exists(VOCAB_PATH):
    classifier = train_classifier()
else:
    vocab.load(VOCAB_PATH)
    classifier = NeoNet(vocab.vocab_size, EMBEDDING_DIM, HIDDEN_DIM, len(INTENTS))
    classifier.load_state_dict(torch.load(MODEL_PATH))
    classifier.eval()

# --- INITIALIZE REAL GENERATIVE LLM ON CPU VIA PYTORCH & HF ---
GEN_MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"
tokenizer = None
gen_model = None

def lazy_load_generative_model():
    global tokenizer, gen_model
    if gen_model is not None:
        return
    
    print("\n[Loader] Loading Real Local AI Generation Engine (Qwen2.5-0.5B-Instruct)...")
    print("   (Note: Hugging Face will download the weights on first run, approx. 950 MB).")
    
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        tokenizer = AutoTokenizer.from_pretrained(GEN_MODEL_NAME)
        gen_model = AutoModelForCausalLM.from_pretrained(
            GEN_MODEL_NAME,
            torch_dtype=torch.float32,
            device_map="cpu"
        )
        print("[Loader] Real AI loaded successfully on CPU via PyTorch!")
    except Exception as e:
        print(f"[Loader] Failed to load Generative Model: {e}")
        print("   Falling back to basic rule-based conversational agent.")

# --- DYNAMIC TEXT GENERATION (STREAMING TOKEN-BY-TOKEN WITH ReAct AGENT LOOP) ---
def stream_generative_response(user_prompt):
    lazy_load_generative_model()
    
    if gen_model is None or tokenizer is None:
        print("NEO: System online. Active modules: PyTorch intent classification.")
        return

    # List of supported tools for execution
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

    try:
        from transformers import TextIteratorStreamer
        
        system_prompt = (
            "You are NEO, a highly capable, autonomous local AI agent. "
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
            {"role": "user", "content": user_prompt}
        ]

        max_steps = 5
        for step in range(max_steps):
            text = tokenizer.apply_chat_template(
                history,
                tokenize=False,
                add_generation_prompt=True
            )
            model_inputs = tokenizer([text], return_tensors="pt").to("cpu")
            
            streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)
            generation_kwargs = dict(
                model_inputs,
                streamer=streamer,
                max_new_tokens=512,
                do_sample=True,
                temperature=0.3,
                top_p=0.85
            )
            
            # Start generation thread
            thread = Thread(target=gen_model.generate, kwargs=generation_kwargs)
            thread.start()
            
            print(f"\nNEO (Step {step+1}) ❯ ", end="", flush=True)
            response_text = ""
            for token in streamer:
                print(token, end="", flush=True)
                response_text += token
            print()
            
            # Append generated assistant response to conversation history
            history.append({"role": "assistant", "content": response_text})

            # Check if there is a tool call in response
            call_match = re.search(r"Call:\s*(\w+)\((.*)\)", response_text)
            if call_match:
                tool_name = call_match.group(1).strip()
                args_str = call_match.group(2).strip()
                
                args = parse_arguments(args_str)

                # Execute tool
                if tool_name in available_tools:
                    print(f"[Actuator] Executing Local Tool: {tool_name} with arguments: {args}")
                    result = available_tools[tool_name](args)
                    result_msg = f"Tool Output: Success={result.success}, Output={result.output}, Error={result.error}"
                    print(f"[Actuator] {result_msg[:200]}...")
                    # Feed result back to history
                    history.append({"role": "user", "content": result_msg})
                else:
                    err_msg = f"Tool Output: Error=Tool '{tool_name}' is not supported."
                    print(f"[Actuator] {err_msg}")
                    history.append({"role": "user", "content": err_msg})
            else:
                # No Call line means it's finished or returned a simple response
                break

    except Exception as e:
        print(f"\n[Generation Error] {e}")

# --- RULE-BASED VARIABLE EXTRACTION ---
def extract_variables(text, intent_name):
    clean = clean_text(text)
    vars = {}
    if intent_name == "BROWSER_SEARCH":
        match = re.search(r"(?:google|cari|search|buka|googling|tentang|tentang)\s+(.+)", clean)
        vars["query"] = match.group(1) if match else text
    elif intent_name == "OPEN_APP":
        apps = ["vscode", "vs code", "terminal", "firefox", "chrome", "editor", "gnome-terminal"]
        found = "gnome-terminal"
        for a in apps:
            if a in clean:
                found = a
                break
        vars["app_name"] = "code" if "code" in found else found
    elif intent_name == "FILE_OPS":
        words = clean.split()
        for i, w in enumerate(words):
            if '.' in w or w in ["secrets", "config", "logs"]:
                vars["file"] = w
                break
        if "file" not in vars:
            vars["file"] = words[-1] if words else "temp.txt"
    elif intent_name == "TERMINAL_RUN":
        match = re.search(r"(?:perintah|run|command|execute|bash|shell)\s+(.+)", text, re.IGNORECASE)
        vars["command"] = match.group(1) if match else text
    return vars

# --- ACTION EXECUTION BRIDGE ---
def execute_action(intent_id, user_input):
    intent = INTENTS[intent_id]
    intent_name = intent["name"]
    
    if intent_name != "CONVERSATION":
        print(f"\n[Actuator] Executing action for intent: {intent_name}")
    
    vars = extract_variables(user_input, intent_name)
    
    if intent_name == "CONVERSATION":
        # Run real local generative AI streaming on CPU!
        stream_generative_response(user_input)

    elif intent_name == "SYSTEM_INFO":
        print("[System] Retrieving system diagnostics...")
        res = NEOToolsV2.get_system_info()
        if res.success:
            print(f"NEO:\n{res.output}")
        else:
            print(f"Error: {res.error}")

    elif intent_name == "SCREENSHOT":
        print("[System] Capturing system screenshot...")
        res = NEOToolsV2.system_control("screenshot")
        if res.success:
            print("NEO: Screenshot captured. Saved to /tmp/neo_snap.png.")
        else:
            print(f"Error: {res.error}")

    elif intent_name == "BROWSER_SEARCH":
        query = vars.get("query", "NEO AI")
        print(f"[System] Opening default browser searching for: '{query}'...")
        res = NEOToolsV2.browser_control("search", text=query)
        if res.success:
            print(f"NEO: Web search initiated for '{query}'.")
        else:
            print(f"Error: {res.error}")

    elif intent_name == "OPEN_APP":
        app = vars.get("app_name", "gnome-terminal")
        print(f"[System] Launching application: '{app}'...")
        res = NEOToolsV2.open_app(app)
        if res.success:
            print(f"NEO: App '{app}' launched.")
        else:
            print(f"Error: {res.error}")

    elif intent_name == "FILE_OPS":
        filename = vars.get("file", "temp.txt")
        print(f"[System] Searching directories for: '{filename}'...")
        res = NEOToolsV2.search_files(filename, directory="~")
        if res.success and res.output.strip():
            print(f"NEO: Found matching files:\n{res.output}")
        else:
            res_dir = NEOToolsV2.list_dir("/tmp")
            print(f"NEO: File '{filename}' not found. Listing /tmp:\n{res_dir.output[:300]}...")

    elif intent_name == "TERMINAL_RUN":
        cmd = vars.get("command", "whoami")
        if any(pat in cmd for pat in ["rm -rf /", "mkfs", "dd if="]):
            print("[Security] Action blocked! Destructive command detected.")
            return
        
        print(f"[System] Running shell command: '{cmd}'...")
        res = NEOToolsV2.run_in_terminal(cmd)
        if res.success:
            print(f"NEO: Command executed in separate terminal window.")
        else:
            print(f"Error: {res.error}")

# --- MAIN REPL LOOP ---
def main():
    print("--------------------------------------------------------------")
    print("               N.E.O. Local PyTorch AI Framework              ")
    print("          Real Generative AI Streaming | No Ollama Required   ")
    print("--------------------------------------------------------------")
    print("System active. Deep Learning Intent Classification + Qwen2.5 loaded.")
    print("Welcome back, Zenthralix. Type your instructions below.\n")

    while True:
        try:
            user_input = input("Zenthralix ❯ ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "quit", "q"]:
                print("NEO: Operational cycle completed. Shutting down.")
                break
            
            if user_input.lower() in ["help", "/help"]:
                print("\nIntent mappings:")
                for k, v in INTENTS.items():
                    print(f"   [{k}] {v['name']}: {v['desc']}")
                print("Commands:")
                print("   correct <id> - Corrects the classification and triggers on-the-fly backprop.")
                print("   train        - Recalibrates classifier on seed dataset.")
                print("   exit         - Shut down.")
                continue

            if user_input.lower() == "train":
                global classifier
                classifier = train_classifier(epochs=150)
                classifier.eval()
                continue

            # Classify intent
            classifier.eval()
            encoded = torch.tensor([vocab.encode(user_input)], dtype=torch.long)
            with torch.no_grad():
                logits = classifier(encoded)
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
                has_keyword = any(kw in user_input.lower() for kw in keywords_map.get(pred_id, []))
                
                # If confidence is below 85% and no explicit keyword is matched, fallback to CONVERSATION
                if conf_val < 0.85 and not has_keyword:
                    pred_id = 0

            # Only print classification metadata if an actual computer action was triggered
            if pred_id != 0:
                print(f"[Classifier] Predicted Intent: {INTENTS[pred_id]['name']} ({conf_val:.2%} confidence)")

            # Execute
            execute_action(pred_id, user_input)
            print("")

            global last_query, last_pred
            last_query = user_input
            last_pred = pred_id

        except KeyboardInterrupt:
            print("\nNEO: Standing by.")
        except Exception as e:
            print(f"Error: {e}")

last_query = None
last_pred = None

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--train":
        train_classifier()
    else:
        original_input = input
        def input_with_correction(prompt):
            val = original_input(prompt)
            if val.strip().startswith("correct "):
                try:
                    correct_id = int(val.strip().split()[1])
                    if correct_id in INTENTS and last_query:
                        print(f"[Correction] Correcting classification of '{last_query}' to {INTENTS[correct_id]['name']}...")
                        online_learn(classifier, last_query, correct_id)
                        execute_action(correct_id, last_query)
                        print("")
                        return ""
                    else:
                        print("Error: Invalid intent ID or no previous prompt recorded.")
                except Exception as e:
                    print(f"Correction failed: {e}")
                return ""
            return val
        
        input = input_with_correction
        main()
