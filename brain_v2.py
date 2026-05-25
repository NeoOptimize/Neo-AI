#!/usr/bin/env python3
"""CGC Brain Engine"""
import json
import openai
from pathlib import Path
from openai import OpenAI

from config_v2 import config
from planner import CGCPlanner, CGCTask
from memory import NEOMemory, Experience
from tools_v2 import DISPATCH, TOOL_SCHEMAS, ToolResult


class CGCAgent:
    def __init__(self, memory: NEOMemory):
        self.memory  = memory
        self.planner = CGCPlanner(memory)
        self.llm     = OpenAI(base_url=config.API_URL, api_key=config.API_KEY)

    # ── Public ────────────────────────────────────────────────
    def run(self, goal: str, domain: str = "coding") -> str:
        task = self.planner.plan(goal, domain)
        conf_bar = "█" * int(task.confidence * 10) + "░" * (10 - int(task.confidence * 10))
        print(f"📋 CGC [{conf_bar}] {task.confidence:.0%} | {len(task.steps)} steps")

        results = []
        for i, step in enumerate(task.steps, 1):
            print(f"\n  🔄 [{i}/{len(task.steps)}] {step[:70]}")
            res    = self._do_step(step, domain)
            reward = 0.9 if res.get("success") else 0.3
            emoji  = "✅" if reward >= 0.7 else "❌"
            print(f"       {emoji} reward={reward:.1f}")

            exp = Experience(
                task.id, step,
                res.get("action", ""),
                res.get("output", "")[:400],
                reward,
                lesson=f"{'good' if reward>=0.7 else 'failed'}: {step[:50]}",
            )
            self.memory.store(exp)
            results.append(res)

        return self._summarize(goal, results)

    def chat(self, msg: str) -> str:
        """Single-turn chat with ReAct tool execution capabilities."""
        model = config.MODELS["coder"]
        
        # Load system prompt from .agent.md if available
        system_prompt = (
            "You are NEO, a highly capable local AI assistant. You can operate the computer using tools. "
            "Be brief, clear, and direct. Respond in the user's language (Indonesian/English)."
        )
        agent_md = Path("/home/zenthralix/neo-ai/.agent.md")
        if agent_md.exists():
            try:
                system_prompt = agent_md.read_text(encoding="utf-8")
            except Exception as e:
                pass
                
        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            {"role": "user", "content": msg}
        ]
        MAX_ITER = 5
        for _ in range(MAX_ITER):
            try:
                resp = self.llm.chat.completions.create(
                    model=model,
                    messages=messages,
                    tools=TOOL_SCHEMAS,
                    tool_choice="auto",
                    temperature=0.2,
                )
            except openai.NotFoundError:
                return f"❌ Model '{model}' tidak ditemukan. Jalankan: ollama pull {model}"
            except openai.InternalServerError as e:
                if "memory" in str(e).lower():
                    return "❌ Memori RAM tidak mencukupi untuk model ini."
                return f"❌ Ollama error: {e}"
            except Exception as e:
                return f"❌ Error: {e}"

            choice = resp.choices[0]
            msg_ = choice.message

            # If there are no tool calls, return the text content
            if not msg_.tool_calls:
                return msg_.content or "Done."

            # Append the assistant message with tool calls
            messages.append({
                "role": "assistant",
                "content": msg_.content or "",
                "tool_calls": [
                    {"id": tc.id, "type": "function",
                     "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                    for tc in msg_.tool_calls
                ]
            })

            # Execute the tools
            for tc in msg_.tool_calls:
                try:
                    args = json.loads(tc.function.arguments)
                except json.JSONDecodeError:
                    args = {}
                
                print(f"Executing: {tc.function.name}({args})")
                tool_res = DISPATCH.get(
                    tc.function.name,
                    lambda a, n=tc.function.name: ToolResult(False, "", f"unknown tool: {n}")
                )(args)
                
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps({"success": tool_res.success, "output": tool_res.output, "error": tool_res.error})
                })
        
        # Fallback completion without tools if loop limit reached
        try:
            resp = self.llm.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.2,
            )
            return resp.choices[0].message.content or "Done."
        except Exception as e:
            return f"❌ Error: {e}"

    # ── Internal ──────────────────────────────────────────────
    def _do_step(self, step: str, domain: str) -> dict:
        """Execute one CGC step via LLM + tool calling."""
        model    = config.MODELS.get(config.DOMAINS.get(domain, "coder"), config.MODELS["coder"])
        messages = [
            {"role": "system", "content": f"You are NEO, expert {domain} agent. Execute the step using tools."},
            {"role": "user",   "content": step},
        ]

        MAX_ITER = 4
        for _ in range(MAX_ITER):
            try:
                resp = self.llm.chat.completions.create(
                    model=model, messages=messages,
                    tools=TOOL_SCHEMAS, tool_choice="auto",
                    temperature=0.1,
                )
            except openai.NotFoundError:
                hint = f"ollama pull {model}"
                return {"action": "error", "output": f"Model '{model}' tidak ada. Jalankan: {hint}", "success": False}
            except openai.InternalServerError as e:
                if "memory" in str(e).lower():
                    return {"action": "error",
                            "output": ("RAM tidak cukup. Gunakan model lebih kecil:\n"
                                       "  ollama pull qwen2.5-coder:1.5b-instruct-q4_K_M\n"
                                       "Lalu set di ~/.neo/.env:\n"
                                       "  NEO_MODEL_CODER=qwen2.5-coder:1.5b-instruct-q4_K_M"),
                            "success": False}
                return {"action": "error", "output": f"Ollama error: {e}", "success": False}

            choice = resp.choices[0]
            msg_   = choice.message

            # No tool calls → pure reasoning answer
            if not msg_.tool_calls:
                return {"action": "reason", "output": msg_.content or "", "success": True}

            # Append assistant message with tool_calls
            messages.append({
                "role":       "assistant",
                "content":    msg_.content or "",
                "tool_calls": [
                    {"id": tc.id, "type": "function",
                     "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                    for tc in msg_.tool_calls
                ],
            })

            # Execute each tool
            last: ToolResult = ToolResult(False, "")
            for tc in msg_.tool_calls:
                try:
                    args = json.loads(tc.function.arguments)
                except json.JSONDecodeError:
                    args = {}
                print(f"         🔧 {tc.function.name}({list(args.keys())})")
                last = DISPATCH.get(
                    tc.function.name,
                    lambda a, n=tc.function.name: ToolResult(False, "", f"unknown tool: {n}")
                )(args)
                messages.append({
                    "role":         "tool",
                    "tool_call_id": tc.id,
                    "content":      json.dumps({"success": last.success, "output": last.output, "error": last.error}),
                })

            if last.success:
                return {"action": tc.function.name, "output": last.output, "success": True}

        return {"action": "max_iter", "output": "Max iterations reached.", "success": False}

    def _summarize(self, goal: str, results: list) -> str:
        total   = len(results)
        success = sum(1 for r in results if r.get("success"))
        lines   = "\n".join(f"  • {r.get('action','?')}: {r.get('output','')[:80]}" for r in results)
        return (
            f"{'='*56}\n"
            f"🎯 Goal: {goal}\n"
            f"📊 Steps: {success}/{total} succeeded\n"
            f"📝 Details:\n{lines}\n"
            f"{'='*56}"
        )
