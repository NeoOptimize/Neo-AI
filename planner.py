#!/usr/bin/env python3
"""CGC Planner"""
import json
import uuid
from openai import OpenAI

from config_v2 import config
from memory import NEOMemory


class CGCTask:
    def __init__(self, goal, steps, tools, conf, domain):
        self.id         = str(uuid.uuid4())
        self.goal       = goal
        self.steps      = steps
        self.tools      = tools
        self.confidence = conf
        self.domain     = domain


class CGCPlanner:
    def __init__(self, memory: NEOMemory):
        self.memory = memory
        self.client = OpenAI(base_url=config.API_URL, api_key=config.API_KEY)

    def plan(self, goal: str, domain: str = "coding") -> CGCTask:
        past    = self.memory.search(goal)
        mem_ctx = "\n".join(
            f"Q:{p.get('input','')[:40]}→{p.get('action','')[:20]}(r:{p.get('reward',0):.1f})"
            for p in past
        ) or "(no past experience)"

        prompt = (
            f"CGC PLANNER [{domain.upper()}]\n"
            f"GOAL: {goal}\n"
            f"PAST: {mem_ctx}\n\n"
            f"Reply with ONLY JSON (no markdown):\n"
            f'{"{"}"steps":["step1","step2"],"tools":["tool1"],"confidence":0.85{"}"}'
        )

        try:
            resp = self.client.chat.completions.create(
                model=config.MODELS.get("planner", config.MODELS["coder"]),
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
            )
            raw = resp.choices[0].message.content.strip()
            # Strip markdown fences if model adds them
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            data = json.loads(raw)
            return CGCTask(
                goal,
                data.get("steps", [goal]),
                data.get("tools", []),
                float(data.get("confidence", 0.5)),
                domain,
            )
        except Exception as e:
            print(f"[planner] fallback ({e})")
            return CGCTask(goal, [goal], [], config.MIN_CONFIDENCE, domain)
