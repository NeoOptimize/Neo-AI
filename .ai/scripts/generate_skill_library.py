#!/usr/bin/env python3
"""Generate parameterized skill stubs from a compact matrix.

This script is intentionally conservative: it creates small, reviewable skill
files that inherit the same frontmatter format as the hand-written starter pack.
"""

from __future__ import annotations

import argparse
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".ai" / "skills" / "generated"


DOMAINS = ["web", "api", "cli", "cloud", "data", "lab"]
LANGUAGES = ["python", "javascript", "typescript", "go", "rust"]
SECURITY = ["owasp_top10", "secrets", "authz", "dependency_hygiene"]
PHASES = ["analysis", "implementation", "testing", "review"]


TEMPLATE = """---
id: generated.{domain}.{language}.{security}.{phase}
title: {title}
tags: [{domain}, {language}, {security}, {phase}, generated]
mcp_tools: [filesystem, git, terminal, test-runner]
---
# {title}

Use this generated skill when the task matches:
- domain: {domain}
- language: {language}
- security requirement: {security}
- SDLC phase: {phase}

## Workflow
1. Load the closest hand-written base skill first.
2. Inspect project files before editing.
3. Apply the `{security}` checklist for `{language}` in `{domain}` work.
4. Run verification appropriate for `{phase}`.
5. Report files changed and remaining risk.
"""


def slug(value: str) -> str:
    return value.lower().replace("+", "p").replace("#", "sharp").replace("_", "-")


def generate(limit: int, dry_run: bool = False) -> int:
    count = 0
    for domain, language, security, phase in product(DOMAINS, LANGUAGES, SECURITY, PHASES):
        if count >= limit:
            break
        rel = Path(domain) / language / f"{slug(security)}-{phase}.md"
        path = OUT / rel
        title = f"{domain.title()} {language.title()} {security.replace('_', ' ').title()} {phase.title()}"
        body = TEMPLATE.format(
            domain=domain,
            language=language,
            security=security,
            phase=phase,
            title=title,
        )
        if dry_run:
            print(path.relative_to(ROOT))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists():
                path.write_text(body, encoding="utf-8")
                print(f"created {path.relative_to(ROOT)}")
        count += 1
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate parameterized AI skill stubs")
    parser.add_argument("--limit", type=int, default=20, help="number of stubs to create")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    count = generate(args.limit, args.dry_run)
    print(f"total={count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
