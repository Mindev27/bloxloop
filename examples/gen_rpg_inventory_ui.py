"""High-Craft Dark Sci-Fi / RPG Inventory & Loadout UI (Pinevex JSON Generator).

Demonstrates a sleek modern RPG aesthetic (contrast to the bright cartoon Star Shop):
- Deep obsidian glass panel with crisp cyan/gold rarity accents
- Left 3x3 rarity-coded gear grid (Mythic, Legendary, Epic, Rare)
- Right selected item inspector with stat bars and glowing EQUIP / UPGRADE CTAs
"""

from __future__ import annotations

import json
from pathlib import Path


def txt(
    name: str,
    size: list,
    pos: list,
    text: str,
    color: list[int] | None = None,
    font: str = "Montserrat",
    weight: str = "Bold",
    align_x: str = "Left",
    stroke: int = 0,
    z: int = 10,
) -> dict:
    node = {
        "type": "TextLabel",
        "name": name,
        "size": size,
        "position": pos,
        "anchor": [0.5, 0.5],
        "bgTransparency": 1,
        "text": text,
        "textColor": color or [240, 245, 255],
        "textScaled": True,
        "font": font,
        "fontWeight": weight,
        "textXAlignment": align_x,
        "textYAlignment": "Center",
        "zIndex": z,
    }
    if stroke > 0:
        node["strokes"] = [{"thickness": stroke, "color": [8, 12, 20]}]
    return node


def stat_bar(name: str, y_pos: float, label: str, val_text: str, pct: float, bar_top: str, bar_bot: str) -> dict:
    return {
        "type": "Frame",
        "name": name,
        "size": [0.88, 0, 0.115, 0],
        "position": [0.5, 0, y_pos, 0],
        "anchor": [0.5, 0.5],
        "bgTransparency": 1,
        "zIndex": 8,
        "children": [
            txt(f"{name}_L", [0.48, 0, 0.44, 0], [0.24, 0, 0.24, 0], label, color=[150, 170, 200], weight="Bold", align_x="Left", z=9),
            txt(f"{name}_V", [0.48, 0, 0.44, 0], [0.76, 0, 0.24, 0], val_text, color=[255, 255, 255], weight="Heavy", align_x="Right", z=9),
            {
                "type": "Frame",
                "name": f"{name}_Track",
                "size": [1, 0, 0.36, 0],
                "position": [0.5, 0, 0.76, 0],
                "anchor": [0.5, 0.5],
                "bg": [16, 22, 34],
                "corner": 0.45,
                "clipsDescendants": True,
                "strokes": [{"thickness": 1.5, "color": [46, 60, 88], "applyMode": "Border"}],
                "zIndex": 9,
                "children": [
                    {
                        "type": "Frame",
                        "name": f"{name}_Fill",
                        "size": [pct, 0, 1, 0],
                        "position": [0, 0, 0, 0],
                        "bg": [255, 255, 255],
                        "corner": 0.45,
                        "gradient": {"rotation": 0, "colors": [[0, bar_top], [1, bar_bot]], "transparency": [[0, 0], [1, 0]]},
                        "zIndex": 10,
                    }
                ],
            },
        ],
    }


def build_ui() -> dict:
    slots = [
        ("PLASMA", "MK-IV", "MYTHIC", "#ff3d8b", "#8a124e", [255, 72, 152], True),
        ("RAILGUN", "LV.12", "MYTHIC", "#ff3d8b", "#8a124e", [255, 72, 152], False),
        ("AETHER", "BLADE", "LEGEND", "#ffb82e", "#b36200", [255, 192, 52], False),
        ("VOID", "CORE", "LEGEND", "#ffb82e", "#b36200", [255, 192, 52], False),
        ("CRYO", "SHIELD", "EPIC", "#9c54ff", "#4d1fa8", [176, 108, 255], False),
        ("NOVA", "BOOTS", "EPIC", "#9c54ff", "#4d1fa8", [176, 108, 255], False),
        ("PULSE", "DRONE", "RARE", "#36a6ff", "#1252a8", [74, 184, 255], False),
        ("ION", "VISOR", "RARE", "#36a6ff", "#1252a8", [74, 184, 255], False),
        ("TITAN", "PLATE", "RARE", "#36a6ff", "#1252a8", [74, 184, 255], False),
    ]

    grid_nodes = []
    for idx, (t1, t2, rar, g1, g2, border_c, selected) in enumerate(slots):
        r, c = divmod(idx, 3)
        px = 0.175 + c * 0.325
        py = 0.18 + r * 0.32
        grid_nodes.append(
            {
                "type": "Frame",
                "name": f"Slot_{idx}",
                "size": [0.295, 0, 0.285, 0],
                "position": [px, 0, py, 0],
                "anchor": [0.5, 0.5],
                "bg": [255, 255, 255],
                "corner": 0.12,
                "clipsDescendants": True,
                "gradient": {"rotation": 135, "colors": [[0, g1], [1, g2]], "transparency": [[0, 0], [1, 0]]},
                "strokes": [
                    {
                        "thickness": 4 if selected else 2.5,
                        "color": [255, 255, 255] if selected else border_c,
                        "applyMode": "Border",
                    }
                ],
                "zIndex": 7,
                "children": [
                    {
                        "type": "Frame",
                        "name": f"SlotInner_{idx}",
                        "size": [0.88, 0, 0.84, 0],
                        "position": [0.5, 0, 0.5, 0],
                        "anchor": [0.5, 0.5],
                        "bg": [14, 18, 30],
                        "bgTransparency": 0.35,
                        "corner": 0.10,
                        "zIndex": 8,
                        "children": [
                            txt(f"S{idx}_T1", [0.88, 0, 0.34, 0], [0.5, 0, 0.34, 0], t1, font="FredokaOne", stroke=2, align_x="Center", z=9),
                            txt(f"S{idx}_T2", [0.84, 0, 0.24, 0], [0.5, 0, 0.64, 0], t2, color=[215, 232, 255], align_x="Center", z=9),
                            txt(f"S{idx}_R", [0.84, 0, 0.18, 0], [0.5, 0, 0.87, 0], rar, color=border_c, weight="Heavy", align_x="Center", z=9),
                        ],
                    }
                ],
            }
        )

    return {
        "type": "Frame",
        "name": "RpgRoot",
        "size": [1, 0, 1, 0],
        "position": [0, 0, 0, 0],
        "bg": [10, 14, 24],
        "children": [
            {
                "type": "Frame",
                "name": "InventoryModal",
                "size": [0.84, 0, 0.84, 0],
                "position": [0.5, 0, 0.5, 0],
                "anchor": [0.5, 0.5],
                "bg": [18, 24, 38],
                "corner": 0.035,
                "clipsDescendants": True,
                "strokes": [{"thickness": 3, "color": [54, 78, 120], "applyMode": "Border"}],
                "children": [
                    # Top Sleek Header
                    {
                        "type": "Frame",
                        "name": "TopBar",
                        "size": [1, 0, 0.125, 0],
                        "position": [0.5, 0, 0, 0],
                        "anchor": [0.5, 0],
                        "bg": [26, 36, 58],
                        "strokes": [{"thickness": 2, "color": [48, 70, 110], "applyMode": "Border"}],
                        "zIndex": 5,
                        "children": [
                            txt("Title", [0.36, 0, 0.62, 0], [0.21, 0, 0.5, 0], "ARMORY LOADOUT", font="FredokaOne", color=[255, 255, 255], stroke=2, z=7),
                            # Filter tabs
                            {
                                "type": "Frame",
                                "name": "TabWeapons",
                                "size": [0.14, 0, 0.58, 0],
                                "position": [0.52, 0, 0.5, 0],
                                "anchor": [0.5, 0.5],
                                "bg": [36, 178, 255],
                                "corner": 0.28,
                                "zIndex": 7,
                                "children": [txt("TabW_T", [0.84, 0, 0.68, 0], [0.5, 0, 0.5, 0], "WEAPONS", color=[10, 18, 30], weight="Heavy", align_x="Center", z=8)],
                            },
                            {
                                "type": "Frame",
                                "name": "TabArmor",
                                "size": [0.14, 0, 0.58, 0],
                                "position": [0.68, 0, 0.5, 0],
                                "anchor": [0.5, 0.5],
                                "bg": [34, 46, 72],
                                "corner": 0.28,
                                "zIndex": 7,
                                "children": [txt("TabA_T", [0.84, 0, 0.68, 0], [0.5, 0, 0.5, 0], "ARMOR", color=[170, 190, 220], weight="Bold", align_x="Center", z=8)],
                            },
                            {
                                "type": "Frame",
                                "name": "CloseBtn",
                                "size": [0.055, 0, 0.66, 0],
                                "position": [0.955, 0, 0.5, 0],
                                "anchor": [0.5, 0.5],
                                "bg": [224, 54, 76],
                                "corner": 0.24,
                                "zIndex": 7,
                                "children": [txt("CloseX", [0.7, 0, 0.72, 0], [0.5, 0, 0.5, 0], "X", font="FredokaOne", align_x="Center", z=8)],
                            },
                        ],
                    },
                    # Left 3x3 Gear Grid Panel
                    {
                        "type": "Frame",
                        "name": "GridPanel",
                        "size": [0.55, 0, 0.80, 0],
                        "position": [0.30, 0, 0.56, 0],
                        "anchor": [0.5, 0.5],
                        "bg": [13, 18, 30],
                        "corner": 0.04,
                        "strokes": [{"thickness": 2, "color": [36, 50, 78], "applyMode": "Border"}],
                        "zIndex": 5,
                        "children": grid_nodes,
                    },
                    # Right Item Inspector Panel
                    {
                        "type": "Frame",
                        "name": "InspectorPanel",
                        "size": [0.37, 0, 0.80, 0],
                        "position": [0.785, 0, 0.56, 0],
                        "anchor": [0.5, 0.5],
                        "bg": [22, 30, 48],
                        "corner": 0.04,
                        "strokes": [{"thickness": 2, "color": [64, 90, 138], "applyMode": "Border"}],
                        "zIndex": 5,
                        "children": [
                            # Mythic Header Badge
                            {
                                "type": "Frame",
                                "name": "MythicTag",
                                "size": [0.42, 0, 0.075, 0],
                                "position": [0.27, 0, 0.08, 0],
                                "anchor": [0.5, 0.5],
                                "bg": [255, 255, 255],
                                "corner": 0.35,
                                "gradient": {"rotation": 0, "colors": [[0, "#ff4294"], [1, "#a81c68"]], "transparency": [[0, 0], [1, 0]]},
                                "zIndex": 7,
                                "children": [txt("MTxt", [0.85, 0, 0.72, 0], [0.5, 0, 0.5, 0], "MYTHIC TIER", weight="Heavy", align_x="Center", z=8)],
                            },
                            txt("ItemTitle", [0.88, 0, 0.095, 0], [0.5, 0, 0.18, 0], "PLASMA RAILGUN MK-IV", font="FredokaOne", color=[255, 255, 255], stroke=2, z=7),
                            txt("ItemSub", [0.88, 0, 0.055, 0], [0.5, 0, 0.26, 0], "Twin-Barrel Piercing Energy Turret", color=[148, 174, 212], z=7),
                            # 3 Stat Bars
                            stat_bar("StatDmg", 0.39, "DAMAGE", "4,850 / s", 0.92, "#ff5c93", "#ff2a6d"),
                            stat_bar("StatRng", 0.52, "RANGE", "64 STUDS", 0.80, "#4ce6ff", "#1c8cff"),
                            stat_bar("StatSpd", 0.65, "FIRE RATE", "0.25s", 0.86, "#ffd84d", "#ff941a"),
                            # Bottom Dual Buttons (EQUIP + UPGRADE)
                            {
                                "type": "Frame",
                                "name": "EquipBtn",
                                "size": [0.42, 0, 0.125, 0],
                                "position": [0.27, 0, 0.86, 0],
                                "anchor": [0.5, 0.5],
                                "bg": [255, 255, 255],
                                "corner": 0.24,
                                "gradient": {"rotation": 90, "colors": [[0, "#42f59b"], [1, "#14a85c"]], "transparency": [[0, 0], [1, 0]]},
                                "strokes": [{"thickness": 3, "color": [10, 48, 28], "applyMode": "Border"}],
                                "zIndex": 8,
                                "children": [txt("EqT", [0.85, 0, 0.58, 0], [0.5, 0, 0.5, 0], "EQUIP", font="FredokaOne", stroke=2, align_x="Center", z=9)],
                            },
                            {
                                "type": "Frame",
                                "name": "UpgradeBtn",
                                "size": [0.42, 0, 0.125, 0],
                                "position": [0.73, 0, 0.86, 0],
                                "anchor": [0.5, 0.5],
                                "bg": [255, 255, 255],
                                "corner": 0.24,
                                "gradient": {"rotation": 90, "colors": [[0, "#ffd84a"], [1, "#f08c00"]], "transparency": [[0, 0], [1, 0]]},
                                "strokes": [{"thickness": 3, "color": [72, 38, 0], "applyMode": "Border"}],
                                "zIndex": 8,
                                "children": [txt("UpT", [0.85, 0, 0.58, 0], [0.5, 0, 0.5, 0], "UPGRADE", font="FredokaOne", stroke=2, align_x="Center", z=9)],
                            },
                        ],
                    },
                ],
            }
        ],
    }


if __name__ == "__main__":
    out_path = Path(__file__).resolve().parents[1] / "out" / "general" / "rpg_inventory_ui.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(build_ui(), indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")
