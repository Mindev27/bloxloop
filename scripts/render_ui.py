#!/usr/bin/env python3
"""Offline Roblox UI Visual-Loop CLI powered by Pinevex Renderer (Apache 2.0).

Renders a Pinevex UI JSON tree into a PNG preview and optionally exports
Roblox-native Luau code, enabling AI agents to visually inspect and iterate
on ScreenGui layouts before injecting them into Roblox Studio.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
PINEVEX_DIR = ROOT_DIR / "tools" / "pinevex-renderer"

sys.path.insert(0, str(PINEVEX_DIR / "src"))
sys.path.insert(0, str(PINEVEX_DIR / "vendor"))

from ui_engine.renderer import render_json  # noqa: E402
from product_output.pinevex_postprocess import postprocess_pinevex_object  # noqa: E402
from product_output.pinevex_to_luau import pinevex_to_luau  # noqa: E402

FONTS_DIR = PINEVEX_DIR / "src" / "ui_engine" / "fonts"
ICONS_DIR = PINEVEX_DIR / "vendor" / "icon_library"
os.environ.setdefault("ICON_CACHE_DIR", "/tmp/pinevex-renderer/cache/icons")


def parse_size(raw: str) -> tuple[int, int]:
    parts = raw.lower().replace(",", "x").split("x")
    if len(parts) != 2:
        raise ValueError(f"Invalid size '{raw}'. Expected WIDTHxHEIGHT (e.g. 1280x720).")
    return int(parts[0].strip()), int(parts[1].strip())


def lint_ui_slop(node: dict, depth: int = 0, findings: list[str] | None = None) -> list[str]:
    """Detect common AI-slop UI anti-patterns before shipping to Roblox Studio."""
    if findings is None:
        findings = []
    name = str(node.get("name") or node.get("type") or "Node")
    text = str(node.get("text") or "")

    if text:
        if "·" in text:
            findings.append(f"[MIDDLE_DOT] {name}: contains '·' in '{text}'")
        if re.search(r"\([^)]{8,}\)", text) or re.search(r"(해요|세요|어요|아요|니다)\b", text):
            findings.append(f"[VERBOSE_COPY] {name}: sentence/parenthetical AI copy in '{text}'")
        if any(ch in text for ch in ("🔒", "🔓", "❓", "⭐", "💎", "🔥")):
            findings.append(f"[SYSTEM_EMOJI] {name}: avoid raw system emoji in '{text}'")

    # Flag opaque black/near-black boxes nested inside cards/panels (depth >= 2)
    bg = node.get("bg")
    bg_t = float(node.get("bgTransparency", 0.0) or 0.0)
    has_grad = bool(node.get("gradient"))
    if depth >= 2 and isinstance(bg, (list, tuple)) and len(bg) >= 3 and not has_grad and bg_t < 0.25:
        r, g, b = int(bg[0]), int(bg[1]), int(bg[2])
        if max(r, g, b) <= 36 and not name.startswith("Chk_"):
            findings.append(f"[DARK_BOX] {name}: opaque near-black box rgb({r},{g},{b}) inside panel — use tinted silhouette, bright pill, or outlined text instead")

    for child in node.get("children") or []:
        if isinstance(child, dict):
            lint_ui_slop(child, depth + 1, findings)
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render Roblox UI JSON to PNG preview + Luau script via Pinevex Renderer."
    )
    parser.add_argument("input_json", type=Path, help="Path to Pinevex UI JSON file")
    parser.add_argument(
        "-o", "--output", type=Path, default=None, help="Output PNG path (default: <input>.png)"
    )
    parser.add_argument(
        "--luau", type=Path, default=None, help="Optional output .luau script path"
    )
    parser.add_argument(
        "--size", default="1280x720", help="Viewport size WIDTHxHEIGHT (default: 1280x720)"
    )
    parser.add_argument(
        "--transparent", action="store_true", help="Use transparent background instead of dark slate"
    )
    parser.add_argument(
        "--bg", default="24,28,36", help="Background RGB when not transparent (default: 24,28,36)"
    )
    parser.add_argument(
        "--strict", action="store_true", help="Exit non-zero if AI-slop lint warnings are found"
    )
    args = parser.parse_args()

    if not args.input_json.is_file():
        print(f"Error: input JSON not found: {args.input_json}", file=sys.stderr)
        return 1

    width, height = parse_size(args.size)
    raw_obj = json.loads(args.input_json.read_text(encoding="utf-8"))
    slop_warnings = lint_ui_slop(raw_obj)
    obj = postprocess_pinevex_object(raw_obj)

    out_png = args.output or args.input_json.with_suffix(".png")
    out_png.parent.mkdir(parents=True, exist_ok=True)

    if args.transparent:
        bg_color = (255, 255, 255, 0)
    else:
        r, g, b = (int(x.strip()) for x in args.bg.split(","))
        bg_color = (r, g, b)

    render_out: dict = {}
    img = render_json(
        obj,
        output_path=None,
        fonts_dir=FONTS_DIR,
        icons_dir=ICONS_DIR,
        width=width,
        height=height,
        bg_color=bg_color,
        default_size_ref="parent",
        out=render_out,
    )
    img.save(out_png, format="PNG")
    print(f"[rvl-ui] PNG saved: {out_png} ({img.width}x{img.height})")

    if args.luau is not None:
        args.luau.parent.mkdir(parents=True, exist_ok=True)
        luau_code = pinevex_to_luau(obj)
        args.luau.write_text(luau_code, encoding="utf-8")
        print(f"[rvl-ui] Luau saved: {args.luau} ({len(luau_code.splitlines())} lines)")

    if slop_warnings:
        print(f"[rvl-ui] AI-SLOP LINT WARNINGS ({len(slop_warnings)}):", file=sys.stderr)
        for w in slop_warnings:
            print(f"  - {w}", file=sys.stderr)
        if args.strict:
            return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
