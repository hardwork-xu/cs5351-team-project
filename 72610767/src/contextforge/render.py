"""Pure bundle rendering (T4, spec section 11.2). render.py depends only on models.

render_bundle is the single source of truth for size. It never reads config, time or files.
extract_bundle_rule_ids re-reads a rendered bundle with the same fence awareness Markdown would
use, so a ``## Rule ...`` line inside an excerpt or a code sample is never mistaken for a wrapper.
"""

from __future__ import annotations

import re

BUNDLE_HEADER = (
    "# ContextForge bundle\n\n"
    "Sources are repository-relative; raw rule excerpts follow.\n\n"
)

RULE_HEADING_PREFIX = "## Rule "
_FENCE_LINE_RE = re.compile(r"^ {0,3}(`+|~+)(.*)$")


def render_bundle(rules) -> bytes:
    parts = [BUNDLE_HEADER]
    ordered = sorted(rules, key=lambda r: (r.source.path, r.source.start_line, r.id))
    for rule in ordered:
        longest = max((len(m.group(0)) for m in re.finditer(r"`+", rule.text)), default=0)
        longest_tilde = max((len(m.group(0)) for m in re.finditer(r"~+", rule.text)), default=0)
        fence = "`" * max(3, longest + 1)
        if longest_tilde >= len(fence):
            fence = "~" * max(3, longest_tilde + 1)
        source = rule.source
        parts.append(
            f"{RULE_HEADING_PREFIX}{rule.id}\n\n"
            f"Source: {source.path}:{source.start_line}-{source.end_line}\n\n"
            f"{fence}markdown\n"
        )
        parts.append(rule.text)
        if not rule.text.endswith("\n"):
            parts.append("\n")
        parts.append(f"{fence}\n\n")
    return "".join(parts).encode("utf-8")


def rendered_rule_bytes(rule) -> int:
    """Exact additive block cost for excerpt-v1; include wrappers, fences and UTF-8.

    The fixed header is charged once by the selector. Keep this derived from the real
    renderer so format changes cannot silently introduce a second byte meter.
    """
    return len(render_bundle((rule,))) - len(BUNDLE_HEADER.encode("utf-8"))


def extract_bundle_rule_ids(bundle_text: str) -> set[str]:
    """Wrapper rule ids of a rendered bundle, ignoring every line inside a code fence."""
    ids: set[str] = set()
    open_char = ""
    open_len = 0
    for line in bundle_text.split("\n"):
        match = _FENCE_LINE_RE.match(line)
        if match:
            run, rest = match.group(1), match.group(2)
            if not open_len:
                if len(run) >= 3:
                    open_char, open_len = run[0], len(run)
            elif run[0] == open_char and len(run) >= open_len and rest.strip() == "":
                open_char, open_len = "", 0
            continue
        if open_len:
            continue
        if line.startswith(RULE_HEADING_PREFIX):
            ids.add(line[len(RULE_HEADING_PREFIX):].strip())
    return ids
