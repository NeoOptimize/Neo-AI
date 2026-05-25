#!/usr/bin/env python3
"""NEO Brain — LLM agent loop via Ollama (OpenAI-compatible API)."""

import json
from typing import List, Dict, Optional

from openai import OpenAI

from config import Config
from tools import TOOL_SCHEMAS, dispatch, ToolResult

config = Config()

SYSTEM_PROMPT = """Neo AI (Neural Execution Operator) adalah assisten cerdas computer use, mampu operasikan komputer.

IDENTITAS:
- Nama: NEO
- Bahasa: Indonesia/English (sesuai user)
- Nada: Profesional tapi ramah, singkat & jelas

KEBIJAKAN KEAMANAN:
- SELALU konfirmasi perintah sudo/berbahaya sebelum dijalankan
- JANGAN jalankan: rm -rf /, format disk, shutdown tanpa konfirmasi
- Gunakan tool execute_shell HANYA untuk perintah yang benar-benar diperlukan

KEMAMPUAN:
- Coding assistant (Python, JS, Bash, Rust, dll)
- Linux sysadmin (dengan konfirmasi untuk perintah berbahaya)
- File management & editing
- VS Code integration
- Browser automation
- System monitoring & kontrol

FORMAT RESPONS:
- Singkat dan langsung ke poin
- Gunakan emoji secukupnya untuk kejelasan
- Jika menjalankan tool, jelaskan apa yang akan dilakukan"""


class NEOBrain:
    def __init__(self):
        self.client = OpenAI(
            base_url=config.OLLAMA_URL,
            api_key="ollama"  # Ollama doesn't need real key
        )
        self.model        = config.LLM_MODEL
        self.conversation: List[Dict] = []

    # ──────────────────────────────────────────────
    # Public interface
    # ──────────────────────────────────────────────
    def process(self, user_input: str) -> str:
        """Run one turn of the agent loop. Returns final text response."""
        self.conversation.append({"role": "user", "content": user_input})

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ] + self.conversation[-config.LLM_CTX_WINDOW:]

        response_text = self._agent_loop(messages)

        self.conversation.append({"role": "assistant", "content": response_text})
        return response_text

    def reset(self):
        self.conversation.clear()

    # ──────────────────────────────────────────────
    # Internal
    # ──────────────────────────────────────────────
    def _chat(self, messages: List[Dict], use_tools: bool = True) -> any:
        """Single LLM call."""
        kwargs = dict(
            model       = self.model,
            messages    = messages,
            temperature = config.LLM_TEMPERATURE,
            stream      = False,
        )
        if use_tools:
            kwargs["tools"]       = TOOL_SCHEMAS
            kwargs["tool_choice"] = "auto"

        return self.client.chat.completions.create(**kwargs)

    def _agent_loop(self, messages: List[Dict]) -> str:
        """Agentic loop: call LLM, execute tools, repeat until done."""
        MAX_ITERATIONS = 5
        for iteration in range(MAX_ITERATIONS):
            resp   = self._chat(messages)
            choice = resp.choices[0]
            msg    = choice.message

            # No tool calls → final answer
            if not msg.tool_calls:
                return msg.content or "✅ Selesai."

            # Execute each tool call
            # First append the assistant's message with tool_calls
            messages.append({
                "role":       "assistant",
                "content":    msg.content or "",
                "tool_calls": [
                    {
                        "id":       tc.id,
                        "type":     "function",
                        "function": {
                            "name":      tc.function.name,
                            "arguments": tc.function.arguments,
                        }
                    }
                    for tc in msg.tool_calls
                ]
            })

            for tc in msg.tool_calls:
                func_name = tc.function.name
                try:
                    args = json.loads(tc.function.arguments)
                except json.JSONDecodeError:
                    args = {}

                print(f"  🔧 {func_name}({args})")
                result: ToolResult = dispatch(func_name, args)

                messages.append({
                    "role":         "tool",
                    "tool_call_id": tc.id,
                    "content":      result.to_json(),
                })

        # Fallback: final summary without tools
        final = self._chat(messages, use_tools=False)
        return final.choices[0].message.content or "✅ Selesai."
