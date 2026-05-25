#!/usr/bin/env python3
"""Route a task to the most relevant project skill files."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, List

try:
    import yaml
except Exception:  # pragma: no cover
    yaml = None


ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".ai" / "skills"


def parse_frontmatter(text: str) -> Dict[str, Any]:
    if not text.startswith("---"):
        return {}
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return {}
    raw = match.group(1)
    if yaml:
        data = yaml.safe_load(raw) or {}
        return data if isinstance(data, dict) else {}

    data: Dict[str, Any] = {}
    for line in raw.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            data[key.strip()] = [item.strip() for item in value[1:-1].split(",") if item.strip()]
        else:
            data[key.strip()] = value
    return data


def load_skills() -> List[Dict[str, Any]]:
    skills = []
    for path in sorted(SKILLS.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        meta = parse_frontmatter(text)
        if not meta:
            continue
        skills.append(
            {
                "path": str(path.relative_to(ROOT)),
                "id": meta.get("id", path.stem),
                "title": meta.get("title", path.stem.replace("_", " ").title()),
                "tags": meta.get("tags", []),
                "mcp_tools": meta.get("mcp_tools", []),
                "text": text,
            }
        )
    return skills


def score_skill(skill: Dict[str, Any], query: str) -> int:
    q = query.lower()
    words = set(re.findall(r"[a-z0-9_+-]+", q))
    haystack = " ".join(
        [
            str(skill["id"]),
            skill["title"],
            " ".join(skill.get("tags", [])),
            " ".join(skill.get("mcp_tools", [])),
        ]
    ).lower()
    score = 0
    for word in words:
        if word in haystack:
            score += 4
        if word in skill["text"].lower():
            score += 1
    for tag in skill.get("tags", []):
        tag_text = str(tag).replace("-", " ").replace("_", " ")
        if tag_text in q:
            score += 6
    return score


def route(query: str, limit: int = 6) -> List[Dict[str, Any]]:
    ranked = []
    for skill in load_skills():
        score = score_skill(skill, query)
        if score:
            item = {key: skill[key] for key in ("path", "id", "title", "tags", "mcp_tools")}
            item["score"] = score
            ranked.append(item)
    ranked.sort(key=lambda item: (-item["score"], item["path"]))
    return ranked[:limit]


def main() -> int:
    parser = argparse.ArgumentParser(description="Route a task to project AI skills")
    parser.add_argument("query", nargs="*", help="task text")
    parser.add_argument("--limit", type=int, default=6)
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args()

    query = " ".join(args.query).strip()
    matches = route(query, args.limit)
    if args.json:
        print(json.dumps(matches, indent=2))
    else:
        for match in matches:
            tags = ", ".join(match["tags"])
            tools = ", ".join(match["mcp_tools"])
            print(f"{match['score']:>3} {match['path']} | {match['title']} | tags={tags} | tools={tools}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
