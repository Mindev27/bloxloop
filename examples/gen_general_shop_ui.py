"""Generate a clean Roblox cartoon Shop UI in the style of Break-and-Steal-an-Egg /
Star Rocket Lab (dark navy modal, thick black strokes, checkerboard-tinted gradient
headers/cards, vibrant cyan/purple/gold/lime-green buttons).
"""

from __future__ import annotations

import json
from pathlib import Path


def checker_overlay(cols: int, rows: int, color: list[int], alpha: float = 0.14, z: int = 2) -> list[dict]:
    """Create a subtle checkerboard tile overlay using Roblox Frames (pure UI, no texture needed)."""
    tiles = []
    cw = 1.0 / cols
    ch = 1.0 / rows
    transp = round(1.0 - alpha, 3)
    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 0:
                tiles.append(
                    {
                        "type": "Frame",
                        "name": f"Chk_{r}_{c}",
                        "size": [round(cw, 4), 0, round(ch, 4), 0],
                        "position": [round(c * cw, 4), 0, round(r * ch, 4), 0],
                        "bg": color,
                        "bgTransparency": transp,
                        "zIndex": z,
                    }
                )
    return tiles


def outlined_text(
    name: str,
    size: list,
    pos: list,
    text: str,
    color: list[int] | None = None,
    font: str = "FredokaOne",
    weight: str = "Bold",
    stroke: int = 3,
    align_x: str = "Center",
    z: int = 10,
) -> dict:
    return {
        "type": "TextLabel",
        "name": name,
        "size": size,
        "position": pos,
        "anchor": [0.5, 0.5],
        "bgTransparency": 1,
        "text": text,
        "textColor": color or [255, 255, 255],
        "textScaled": True,
        "font": font,
        "fontWeight": weight,
        "textXAlignment": align_x,
        "textYAlignment": "Center",
        "strokes": [{"thickness": stroke, "color": [12, 16, 26]}],
        "zIndex": z,
    }


def action_button(name: str, size: list, pos: list, label: str, z: int = 12) -> dict:
    """Bright lime-green checkerboard gradient CTA button (matches '강화하기' button)."""
    return {
        "type": "Frame",
        "name": name,
        "size": size,
        "position": pos,
        "anchor": [0.5, 0.5],
        "bg": [132, 245, 42],
        "corner": 0.22,
        "clipsDescendants": True,
        "gradient": {
            "rotation": 90,
            "colors": [[0, "#b8ff3b"], [1, "#44cc16"]],
            "transparency": [[0, 0], [1, 0]],
        },
        "strokes": [{"thickness": 4, "color": [14, 24, 12], "applyMode": "Border"}],
        "zIndex": z,
        "children": [
            *checker_overlay(10, 3, [255, 255, 255], alpha=0.14, z=z + 1),
            outlined_text(f"{name}_Lbl", [0.86, 0, 0.68, 0], [0.5, 0.5, 0.5, 0], label, stroke=3, z=z + 3),
        ],
    }


def shop_card(
    name: str,
    x_pos: float,
    tag: str,
    title: str,
    subtitle: str,
    price: str,
    grad_top: str,
    grad_bot: str,
    badge_bg: list[int],
    z: int = 6,
) -> dict:
    return {
        "type": "Frame",
        "name": name,
        "size": [0.305, 0, 0.94, 0],
        "position": [x_pos, 0, 0.5, 0],
        "anchor": [0.5, 0.5],
        "bg": [255, 255, 255],
        "corner": 0.08,
        "clipsDescendants": True,
        "gradient": {
            "rotation": 90,
            "colors": [[0, grad_top], [1, grad_bot]],
            "transparency": [[0, 0], [1, 0]],
        },
        "strokes": [{"thickness": 4, "color": [12, 16, 26], "applyMode": "Border"}],
        "zIndex": z,
        "children": [
            *checker_overlay(8, 10, [255, 255, 255], alpha=0.11, z=z + 1),
            # Top rarity/tag pill
            {
                "type": "Frame",
                "name": f"{name}_Tag",
                "size": [0.62, 0, 0.14, 0],
                "position": [0.5, 0, 0.12, 0],
                "anchor": [0.5, 0.5],
                "bg": badge_bg,
                "corner": 0.35,
                "strokes": [{"thickness": 2, "color": [12, 16, 26], "applyMode": "Border"}],
                "zIndex": z + 3,
                "children": [
                    outlined_text(f"{name}_TagTxt", [0.85, 0, 0.72, 0], [0.5, 0, 0.5, 0], tag, stroke=2, z=z + 4),
                ],
            },
            # Center emblem box (dark translucent inset)
            {
                "type": "Frame",
                "name": f"{name}_IconBox",
                "size": [0.78, 0, 0.34, 0],
                "position": [0.5, 0, 0.41, 0],
                "anchor": [0.5, 0.5],
                "bg": [16, 24, 38],
                "bgTransparency": 0.32,
                "corner": 0.16,
                "strokes": [{"thickness": 2, "color": [255, 255, 255], "transparency": 0.65, "applyMode": "Border"}],
                "zIndex": z + 3,
                "children": [
                    outlined_text(f"{name}_Title", [0.88, 0, 0.48, 0], [0.5, 0, 0.38, 0], title, stroke=3, z=z + 4),
                    outlined_text(
                        f"{name}_Sub",
                        [0.88, 0, 0.28, 0],
                        [0.5, 0, 0.74, 0],
                        subtitle,
                        color=[225, 240, 255],
                        font="Montserrat",
                        stroke=2,
                        z=z + 4,
                    ),
                ],
            },
            # Buy button
            action_button(f"{name}_Buy", [0.82, 0, 0.22, 0], [0.5, 0, 0.80, 0], price, z=z + 4),
        ],
    }


def build_ui() -> dict:
    # Fix typo in action_button pos helper cleanly below
    def cta(name: str, size: list, pos: list, label: str, z: int = 12) -> dict:
        return {
            "type": "Frame",
            "name": name,
            "size": size,
            "position": pos,
            "anchor": [0.5, 0.5],
            "bg": [132, 245, 42],
            "corner": 0.22,
            "clipsDescendants": True,
            "gradient": {
                "rotation": 90,
                "colors": [[0, "#b8ff3b"], [1, "#44cc16"]],
                "transparency": [[0, 0], [1, 0]],
            },
            "strokes": [{"thickness": 4, "color": [14, 24, 12], "applyMode": "Border"}],
            "zIndex": z,
            "children": [
                *checker_overlay(10, 3, [255, 255, 255], alpha=0.14, z=z + 1),
                outlined_text(f"{name}_Lbl", [0.86, 0, 0.66, 0], [0.5, 0, 0.5, 0], label, stroke=3, z=z + 3),
            ],
        }

    # Rebuild shop_card using clean cta
    cards = [
        shop_card("CardLuck", 0.165, "POPULAR", "2X LUCK", "30m Boost", "199 R$", "#3cc8ff", "#1c6ee8", [255, 168, 32]),
        shop_card("CardEgg", 0.50, "MYTHIC", "VOID EGG", "3x Hatch", "499 R$", "#b864ff", "#6e29d9", [235, 62, 130]),
        shop_card("CardVip", 0.835, "FOREVER", "VIP PASS", "+50% Gems", "799 R$", "#ff6699", "#cc2255", [255, 210, 48]),
    ]
    # Patch each card's buy button position cleanly
    for card in cards:
        card["children"][-1] = cta(
            card["children"][-1]["name"],
            [0.82, 0, 0.22, 0],
            [0.5, 0, 0.80, 0],
            card["children"][-1]["children"][-1]["text"],
            z=10,
        )

    return {
        "type": "Frame",
        "name": "ShopRoot",
        "size": [1, 0, 1, 0],
        "position": [0, 0, 0, 0],
        "bg": [14, 28, 48],
        "children": [
            # Left quick-menu buttons (matching '연구소 / 내 기지' sidebar)
            {
                "type": "Frame",
                "name": "LeftSidebar",
                "size": [0.16, 0, 0.42, 0],
                "position": [0.02, 0, 0.28, 0],
                "bgTransparency": 1,
                "children": [
                    {
                        "type": "Frame",
                        "name": "GemCounter",
                        "size": [1, 0, 0.26, 0],
                        "position": [0.5, 0, 0.13, 0],
                        "anchor": [0.5, 0.5],
                        "bg": [24, 42, 74],
                        "corner": 0.18,
                        "strokes": [{"thickness": 4, "color": [10, 14, 24], "applyMode": "Border"}],
                        "children": [
                            outlined_text("GemVal", [0.85, 0, 0.52, 0], [0.5, 0, 0.38, 0], "12,850", color=[110, 232, 255], stroke=3, z=4),
                            outlined_text("GemSub", [0.85, 0, 0.28, 0], [0.5, 0, 0.76, 0], "+240 / sec", color=[150, 255, 130], font="Montserrat", stroke=2, z=4),
                        ],
                    },
                    {
                        "type": "Frame",
                        "name": "BtnShop",
                        "size": [1, 0, 0.23, 0],
                        "position": [0.5, 0, 0.46, 0],
                        "anchor": [0.5, 0.5],
                        "bg": [44, 196, 255],
                        "corner": 0.18,
                        "clipsDescendants": True,
                        "gradient": {"rotation": 90, "colors": [[0, "#52e0ff"], [1, "#1a88e5"]], "transparency": [[0, 0], [1, 0]]},
                        "strokes": [{"thickness": 4, "color": [10, 14, 24], "applyMode": "Border"}],
                        "children": [
                            *checker_overlay(8, 3, [255, 255, 255], alpha=0.14, z=2),
                            outlined_text("BtnShopTxt", [0.85, 0, 0.62, 0], [0.5, 0, 0.5, 0], "SHOP", stroke=3, z=4),
                        ],
                    },
                    {
                        "type": "Frame",
                        "name": "BtnPets",
                        "size": [1, 0, 0.23, 0],
                        "position": [0.5, 0, 0.74, 0],
                        "anchor": [0.5, 0.5],
                        "bg": [168, 92, 255],
                        "corner": 0.18,
                        "clipsDescendants": True,
                        "gradient": {"rotation": 90, "colors": [[0, "#c878ff"], [1, "#7b34e0"]], "transparency": [[0, 0], [1, 0]]},
                        "strokes": [{"thickness": 4, "color": [10, 14, 24], "applyMode": "Border"}],
                        "children": [
                            *checker_overlay(8, 3, [255, 255, 255], alpha=0.14, z=2),
                            outlined_text("BtnPetsTxt", [0.85, 0, 0.62, 0], [0.5, 0, 0.5, 0], "PETS", stroke=3, z=4),
                        ],
                    },
                ],
            },
            # Main Center-Right Shop Modal (matching '별로켓 연구소' frame)
            {
                "type": "Frame",
                "name": "MainShopModal",
                "size": [0.74, 0, 0.84, 0],
                "position": [0.58, 0, 0.5, 0],
                "anchor": [0.5, 0.5],
                "bg": [22, 34, 52],
                "corner": 0.04,
                "clipsDescendants": True,
                "strokes": [{"thickness": 5, "color": [10, 14, 24], "applyMode": "Border"}],
                "children": [
                    # Top Blue Checkerboard Header Bar
                    {
                        "type": "Frame",
                        "name": "HeaderBar",
                        "size": [1, 0, 0.135, 0],
                        "position": [0.5, 0, 0, 0],
                        "anchor": [0.5, 0],
                        "bg": [42, 148, 255],
                        "clipsDescendants": True,
                        "gradient": {
                            "rotation": 90,
                            "colors": [[0, "#50c4ff"], [1, "#1e6ee0"]],
                            "transparency": [[0, 0], [1, 0]],
                        },
                        "strokes": [{"thickness": 4, "color": [10, 14, 24], "applyMode": "Border"}],
                        "zIndex": 4,
                        "children": [
                            *checker_overlay(20, 3, [255, 255, 255], alpha=0.14, z=5),
                            outlined_text("HeaderTitle", [0.46, 0, 0.68, 0], [0.27, 0, 0.5, 0], "STAR SHOP", align_x="Left", stroke=4, z=7),
                            # Close X Button
                            {
                                "type": "Frame",
                                "name": "CloseBtn",
                                "size": [0.068, 0, 0.72, 0],
                                "position": [0.952, 0, 0.5, 0],
                                "anchor": [0.5, 0.5],
                                "bg": [242, 62, 74],
                                "corner": 0.22,
                                "gradient": {"rotation": 90, "colors": [[0, "#ff6872"], [1, "#cc2233"]], "transparency": [[0, 0], [1, 0]]},
                                "strokes": [{"thickness": 3, "color": [10, 14, 24], "applyMode": "Border"}],
                                "zIndex": 7,
                                "children": [
                                    outlined_text("CloseX", [0.8, 0, 0.76, 0], [0.5, 0, 0.5, 0], "X", stroke=3, z=8),
                                ],
                            },
                        ],
                    },
                    # Featured Starter Pack Banner (Gold/Yellow Checkerboard)
                    {
                        "type": "Frame",
                        "name": "FeaturedBanner",
                        "size": [0.94, 0, 0.29, 0],
                        "position": [0.5, 0, 0.305, 0],
                        "anchor": [0.5, 0.5],
                        "bg": [255, 206, 42],
                        "corner": 0.08,
                        "clipsDescendants": True,
                        "gradient": {
                            "rotation": 90,
                            "colors": [[0, "#ffe854"], [1, "#ff9d1c"]],
                            "transparency": [[0, 0], [1, 0]],
                        },
                        "strokes": [{"thickness": 4, "color": [10, 14, 24], "applyMode": "Border"}],
                        "zIndex": 5,
                        "children": [
                            *checker_overlay(18, 5, [255, 255, 255], alpha=0.16, z=6),
                            outlined_text("FeatTitle", [0.60, 0, 0.26, 0], [0.34, 0, 0.21, 0], "SUPER STARTER PACK!", align_x="Left", stroke=4, z=8),
                            outlined_text("FeatLimit", [0.24, 0, 0.20, 0], [0.84, 0, 0.22, 0], "1x ONLY", color=[255, 255, 190], stroke=3, z=8),
                            # 3 Mini Reward Boxes inside banner
                            {
                                "type": "Frame",
                                "name": "Rew1",
                                "size": [0.20, 0, 0.50, 0],
                                "position": [0.14, 0, 0.65, 0],
                                "anchor": [0.5, 0.5],
                                "bg": [24, 38, 62],
                                "bgTransparency": 0.25,
                                "corner": 0.16,
                                "strokes": [{"thickness": 3, "color": [12, 16, 26], "applyMode": "Border"}],
                                "zIndex": 8,
                                "children": [
                                    outlined_text("R1T", [0.88, 0, 0.44, 0], [0.5, 0, 0.38, 0], "x3", color=[100, 232, 255], stroke=3, z=9),
                                    outlined_text("R1S", [0.88, 0, 0.30, 0], [0.5, 0, 0.76, 0], "Coin Boost", font="Montserrat", stroke=2, z=9),
                                ],
                            },
                            {
                                "type": "Frame",
                                "name": "Rew2",
                                "size": [0.20, 0, 0.50, 0],
                                "position": [0.36, 0, 0.65, 0],
                                "anchor": [0.5, 0.5],
                                "bg": [24, 38, 62],
                                "bgTransparency": 0.25,
                                "corner": 0.16,
                                "strokes": [{"thickness": 3, "color": [12, 16, 26], "applyMode": "Border"}],
                                "zIndex": 8,
                                "children": [
                                    outlined_text("R2T", [0.88, 0, 0.44, 0], [0.5, 0, 0.38, 0], "VOID", color=[210, 130, 255], stroke=3, z=9),
                                    outlined_text("R2S", [0.88, 0, 0.30, 0], [0.5, 0, 0.76, 0], "Boss Pet", font="Montserrat", stroke=2, z=9),
                                ],
                            },
                            {
                                "type": "Frame",
                                "name": "Rew3",
                                "size": [0.20, 0, 0.50, 0],
                                "position": [0.58, 0, 0.65, 0],
                                "anchor": [0.5, 0.5],
                                "bg": [24, 38, 62],
                                "bgTransparency": 0.25,
                                "corner": 0.16,
                                "strokes": [{"thickness": 3, "color": [12, 16, 26], "applyMode": "Border"}],
                                "zIndex": 8,
                                "children": [
                                    outlined_text("R3T", [0.88, 0, 0.44, 0], [0.5, 0, 0.38, 0], "200K", color=[255, 224, 80], stroke=3, z=9),
                                    outlined_text("R3S", [0.88, 0, 0.30, 0], [0.5, 0, 0.76, 0], "Star Coins", font="Montserrat", stroke=2, z=9),
                                ],
                            },
                            cta("FeaturedBuy", [0.24, 0, 0.42, 0], [0.84, 0, 0.66, 0], "99 R$", z=9),
                        ],
                    },
                    # Bottom 3-Card Grid Container
                    {
                        "type": "Frame",
                        "name": "CardGrid",
                        "size": [0.94, 0, 0.47, 0],
                        "position": [0.5, 0, 0.715, 0],
                        "anchor": [0.5, 0.5],
                        "bg": [16, 24, 38],
                        "corner": 0.06,
                        "strokes": [{"thickness": 3, "color": [10, 14, 24], "applyMode": "Border"}],
                        "zIndex": 5,
                        "children": cards,
                    },
                ],
            },
        ],
    }


if __name__ == "__main__":
    out_path = Path(__file__).resolve().parents[1] / "out" / "general" / "star_shop_ui.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(build_ui(), indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")
