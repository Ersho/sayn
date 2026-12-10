"""User design taste & personal memory, stored in ~/vibeapping/memory.json and merged into each new app's AGENTS.md.

Single source of truth: the dashboard's Memory tab displays the exact final AGENTS.md that workspace.create_app()
writes into newly created apps for both Claude Code and Codex."""
import json
from pathlib import Path

from . import workspace

MEMORY_FILE = workspace.ROOT / "memory.json"

DEFAULT_STYLE = {
    "pack": "tactile",
    "motion": "snappy",
    "mode": "auto",
    "corners": "plush",
}

STYLE_SPECS = {
    "tactile": {
        "name": "Soft Tactile",
        "inspired_by": "Airbnb, Copilot Money",
        "default_mode": "light",
        "accent": "#FF385C",
        "light": "Canvas #FFFFFF, soft chip surfaces #F5F5F7, primary ink #1A1A1F, muted #71717A",
        "dark": "Canvas #131316, elevated cards #1C1D22, primary ink #F4F4F6, muted #9A9AA6",
        "typography": "Clean geometric sans-serif with tight display headings (-0.025em), bold hierarchy, and tabular numerals.",
        "surfaces": "Unbordered elevated cards with soft diffused shadows, floating pill search/filter bars, and frosted bottom tab bar.",
        "signature": "Rich hero card accent gradient, warm coral highlights, tactile press feedback, zero boxy gray borders.",
    },
    "obsidian": {
        "name": "Sleek Obsidian",
        "inspired_by": "MILES, Opal, Flighty",
        "default_mode": "dark",
        "accent": "#D4FF3E",
        "light": "Canvas #EEF0F4, crisp white cards #FFFFFF with 1px hairline border, ink #0E1015, accent pill #111318 with #D4FF3E text",
        "dark": "Deep obsidian canvas #0A0B0E, carbon cards #14161C with 1px specular border rgba(255,255,255,0.08), ink #F7F8FA, accent #D4FF3E",
        "typography": "Sharp grotesque sans-serif paired with monospace tabular figures (`fontVariant: ['tabular-nums']`, `Platform.select({ ios: 'Menlo', android: 'monospace', default: 'monospace' })`) for timers, metrics, and counters.",
        "surfaces": "Edge-to-edge canvas, sleek rounded bottom sheets, pill filters, high-contrast primary CTA pills.",
        "signature": "Immediate high-contrast hierarchy, subtle radial accent glow on hero cards, zero decorative clutter.",
    },
    "editorial": {
        "name": "Warm Editorial",
        "inspired_by": "Stoic, Craft, Day One",
        "default_mode": "light",
        "accent": "#1B5E42",
        "light": "Warm paper canvas #F6F2E9, cream cards #FFFDF8, hairline dividers #E2DACB, ink #1F1D19, muted #767066",
        "dark": "Warm espresso canvas #171513, cards #211E1A, hairline dividers #302C26, ink #F3EEE4, accent #7EC79B",
        "typography": "Editorial serif display headings (`Platform.select({ ios: 'Georgia', android: 'serif', default: 'Georgia, serif' })`) paired with warm, generous readable sans-serif body copy and uppercase tracked eyebrows.",
        "surfaces": "Generous negative space, print-inspired hairline list dividers instead of heavy card soup, serene bottom navigation.",
        "signature": "Calm unhurried pacing, restrained botanical accent, clear reading rhythm.",
    },
}

MOTION_SPECS = {
    "calm": "Calm & subtle — gentle 260–340ms ease-out fades, damped Reanimated springs (damping: 26, stiffness: 180), subtle 0.985 press scale, zero bounce.",
    "snappy": "Snappy & native — responsive 170–210ms transitions, crisp Reanimated springs (damping: 20, stiffness: 320), tactile 0.965 press scale.",
    "bouncy": "Bouncy & tactile — expressive Reanimated springs (damping: 14, stiffness: 260), lively icon/check pops and 0.93 press scale.",
}

CORNER_SPECS = {
    "plush": "Plush & rounded — hero cards 22–24px, rows 16px, bottom sheets 28px, buttons and chips full pill (999px).",
    "crisp": "Crisp & structured — hero cards 12–14px, rows 10px, bottom sheets 16px, buttons and chips 10px.",
}


def _clean_style(raw: dict | None) -> dict:
    raw = raw if isinstance(raw, dict) else {}
    return {
        "pack": raw.get("pack") if raw.get("pack") in STYLE_SPECS else DEFAULT_STYLE["pack"],
        "motion": raw.get("motion") if raw.get("motion") in MOTION_SPECS else DEFAULT_STYLE["motion"],
        "mode": raw.get("mode") if raw.get("mode") in ("auto", "light", "dark") else DEFAULT_STYLE["mode"],
        "corners": raw.get("corners") if raw.get("corners") in CORNER_SPECS else DEFAULT_STYLE["corners"],
    }


def _clean_notes(raw: list | None) -> list[str]:
    if not isinstance(raw, list):
        return []
    out: list[str] = []
    for item in raw:
        text = str(item).strip()[:180]
        if text and text not in out:
            out.append(text)
    return out[:20]


def load() -> dict:
    """Return {style, notes} from ~/vibeapping/memory.json, falling back to defaults."""
    if not MEMORY_FILE.exists():
        return {"style": dict(DEFAULT_STYLE), "notes": []}
    try:
        data = json.loads(MEMORY_FILE.read_text("utf-8-sig"))
    except (OSError, ValueError):
        return {"style": dict(DEFAULT_STYLE), "notes": []}
    return {"style": _clean_style(data.get("style")), "notes": _clean_notes(data.get("notes"))}


def save(style: dict | None = None, notes: list[str] | None = None) -> dict:
    cur = load()
    updated = {
        "style": _clean_style(style) if style is not None else cur["style"],
        "notes": _clean_notes(notes) if notes is not None else cur["notes"],
    }
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    MEMORY_FILE.write_text(json.dumps(updated, indent=2) + "\n", "utf-8")
    return updated


MEMORY_HEADING = "## User taste & memory"


def render_memory_section(data: dict | None = None) -> str:
    """The 'User taste & memory' markdown section appended to generated apps' AGENTS.md."""
    mem = data or load()
    style = _clean_style(mem.get("style"))
    notes = _clean_notes(mem.get("notes"))
    spec = STYLE_SPECS[style["pack"]]
    mode_desc = (
        f"Default to {spec['default_mode']} mode (respect system appearance when appropriate)"
        if style["mode"] == "auto"
        else f"Always use {style['mode']} mode"
    )
    lines = [
        MEMORY_HEADING,
        "",
        "The user chose these defaults in sayn. Follow them for every screen unless the user explicitly attached reference pictures (`references/`) or Play Store inspiration (`inspiration/`) that define a different visual direction — in that case, let the reference visuals lead while still respecting the user's personal preferences below.",
        "",
        f"### Visual style: {spec['name']} (inspired by {spec['inspired_by']})",
        f"- **Appearance:** {mode_desc}.",
        f"- **Light palette:** {spec['light']}.",
        f"- **Dark palette:** {spec['dark']}.",
        f"- **Primary accent:** `{spec['accent']}`.",
        f"- **Typography:** {spec['typography']}",
        f"- **Surfaces & navigation:** {spec['surfaces']}",
        f"- **Signature craft:** {spec['signature']}",
        f"- **Geometry:** {CORNER_SPECS[style['corners']]}",
        f"- **Motion (Reanimated):** {MOTION_SPECS[style['motion']]}",
        "- **Mobile UI baseline:** Never use raw emojis as UI chrome or navigation icons — use crisp vector icons from `@expo/vector-icons` (`Ionicons`, `Feather`, `MaterialCommunityIcons`, already pre-installed). Give every screen clear visual hierarchy, generous safe-area padding, tactile press states, and thoughtful empty states.",
    ]
    if notes:
        lines += ["", "### Personal preferences to remember"]
        lines += [f"- {n}" for n in notes]
    return "\n".join(lines) + "\n"


def render_agents_md(data: dict | None = None, template_dir: Path | None = None) -> str:
    """The full final AGENTS.md placed inside each newly created app."""
    base_path = (template_dir or workspace.TEMPLATE) / "AGENTS.md"
    base = base_path.read_text("utf-8").rstrip()
    return base + "\n\n" + render_memory_section(data)


def sync_app(app: Path, data: dict | None = None) -> None:
    """Refresh the 'User taste & memory' section in an existing app's AGENTS.md (used on revise/closer)."""
    agents = app / "AGENTS.md"
    if not agents.exists():
        return
    current = agents.read_text("utf-8")
    idx = current.find(MEMORY_HEADING)
    base = current[:idx].rstrip() if idx != -1 else current.rstrip()
    updated = base + "\n\n" + render_memory_section(data)
    if updated != current:
        agents.write_text(updated, "utf-8")


def payload(data: dict | None = None) -> dict:
    mem = data or load()
    return {
        "style": mem["style"],
        "notes": mem["notes"],
        "memory_md": render_memory_section(mem),
        "agents_md": render_agents_md(mem),
    }
