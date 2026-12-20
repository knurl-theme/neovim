#!/usr/bin/env python3
"""Fill src with each accent from palette.json, and write the Neovim color schemes."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent

# Backgrounds that code can sit on, and the least WCAG contrast every token must keep there.
BACKGROUNDS = {
    "Normal": 4.5,
    "CursorLine": 4.5,
    "Visual": 4,
    "Search": 4,
    "DiffAdd": 4,
    "DiffChange": 4,
    "DiffText": 3.5,
}
# The sixteen terminal colors, in order.
TERMINAL = "ansi-black red green yellow blue keyword cyan ansi-white ansi-bright-black red green yellow blue keyword cyan ansi-bright-white"


def blend(hex_color, page):
    """The color seen when a hex, possibly with transparency, lies over the page."""
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in range(1, len(hex_color), 2)]
    alpha = channels.pop() if len(channels) == 4 else 1
    return [c * alpha + p * (1 - alpha) for c, p in zip(channels, page)]


def contrast(a, b):
    def luminance(rgb):
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def check(name, text, background, least, page="#000000"):
    page = blend(page, [0, 0, 0])
    ratio = contrast(blend(text, page), blend(background, page))
    if ratio < least:
        raise SystemExit(f"{name} is only {ratio:.2f}:1, below {least}")


def variants():
    """Every accent in light and dark: its name, accent, mode and colors."""
    palette = json.loads((ROOT / "palette.json").read_text())
    roles = json.loads((ROOT / "src/roles.json").read_text())
    for accent, modes in palette["accent"].items():
        for mode, shades in modes.items():
            colors = {f"gray-{step}": color["hex"] for step, color in palette["gray"].items()}
            colors |= {name: color["hex"] for name, color in shades.items()}
            colors |= {name: color[mode]["hex"] for name, color in palette["signal"].items()}
            colors["highlight"] = palette["highlight"][mode]["hex"]
            # A role names another color, or is a hex of its own.
            colors |= {role: colors.get(value, value) for role, value in roles[mode].items()}
            yield f"Knurl {accent.title()} {mode.title()}", accent, mode, colors


def fill(template, colors):
    return re.sub(r"\{([a-z0-9-]+)\}", lambda match: colors[match[1]], template)


def solid(look, page):
    """Neovim has no transparency, so mix see-through colors with the page."""
    return {
        key: "#" + "".join(f"{round(c * 255):02x}" for c in blend(value, blend(page, [0, 0, 0])))
        if isinstance(value, str) else value
        for key, value in look.items()
    }


def lua(value):
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{key} = {lua(item)}" for key, item in value.items()) + " }" if value else "{}"
    return json.dumps(value)


def write(template, **values):
    text = re.sub(r"\{(name|id|mode|terminal|groups)\}", lambda match: values[match[1]], (ROOT / "src" / template).read_text())
    (ROOT / "colors" / f"{values['id']}.lua").write_text(text)


template = (ROOT / "src/groups.json").read_text()
(ROOT / "colors").mkdir(exist_ok=True)
for name, accent, mode, colors in variants():
    page = colors["editor"]
    groups = json.loads(fill(template, colors))
    groups = {group: {"link": look} if isinstance(look, str) else solid(look, page) for group, look in groups.items()}
    missing = [look["link"] for look in groups.values() if look.get("link", "Normal") not in groups]
    if missing:
        raise SystemExit(f"Links to unknown groups: {missing}")

    names = list(groups)
    for group in names[names.index("Comment") :]:
        if "fg" in groups[group]:
            for background, least in BACKGROUNDS.items():
                if group in ("Error", "@comment.error"):  # red marks, not tokens in code
                    least = min(least, 3.5)
                check(f"{name}: {group} on {background}", groups[group]["fg"], groups[background]["bg"], least)
    for group, look in groups.items():
        # Line numbers, borders and filler are meant to be faint.
        if "fg" in look and "bg" in look and group not in ("FloatBorder", "DiffDelete"):
            check(f"{name}: {group}", look["fg"], look["bg"], 4.5)

    lines = "\n".join(f'\t["{group}"] = {lua(look)},' for group, look in groups.items())
    terminal = ", ".join(f'"{colors[color]}"' for color in TERMINAL.split())
    write("theme.lua", name=name, id=f"knurl-{accent}-{mode}", mode=mode, terminal=terminal, groups=lines)
    write("auto.lua", name=f"Knurl {accent.title()}", id=f"knurl-{accent}")
    print(name)
