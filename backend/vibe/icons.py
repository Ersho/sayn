"""Generate app-specific launcher icons (Android adaptive, iOS, splash) from icon.svg or a distinct fallback."""
import hashlib
import io
import json
import re
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

try:
    import resvg_py
except ImportError:
    resvg_py = None

from . import workspace

Emit = Callable[[str, str], None]

SIZE = 1024
TEMPLATE_BG = "#E6F4FE"
TEMPLATE_SPLASH_BG = "#208AEF"

# Curated, distinct icon background colors (used when the agent does not pick one or for the fallback monogram).
PALETTE = [
    "#2563EB",  # cobalt
    "#7C3AED",  # violet
    "#DB2777",  # rose
    "#DC2626",  # crimson
    "#EA580C",  # tangerine
    "#D97706",  # amber
    "#16A34A",  # emerald
    "#0D9488",  # teal
    "#0284C7",  # sky
    "#4F46E5",  # indigo
    "#9333EA",  # purple
    "#E11D48",  # berry
    "#059669",  # jade
    "#0891B2",  # cyan
    "#B45309",  # ochre
    "#334155",  # slate
]

_TEMPLATE_ICON_HASH: str | None = None


def _template_icon_hash() -> str:
    global _TEMPLATE_ICON_HASH
    if _TEMPLATE_ICON_HASH is None:
        p = workspace.TEMPLATE / "assets" / "images" / "icon.png"
        _TEMPLATE_ICON_HASH = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else ""
    return _TEMPLATE_ICON_HASH


def _file_hash(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else ""


def _parse_hex(color: str) -> tuple[int, int, int] | None:
    s = color.strip().lstrip("#")
    if len(s) == 3 and re.fullmatch(r"[0-9a-fA-F]{3}", s):
        s = "".join(c * 2 for c in s)
    if len(s) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", s):
        return None
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def _to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def _pick_color(seed: str) -> tuple[int, int, int]:
    idx = int(hashlib.sha256(seed.encode("utf-8")).hexdigest(), 16) % len(PALETTE)
    return _parse_hex(PALETTE[idx]) or (37, 99, 235)


def _clamp(v: float) -> int:
    return max(0, min(255, int(round(v))))


def _blend(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (_clamp(a[0] + (b[0] - a[0]) * t),
            _clamp(a[1] + (b[1] - a[1]) * t),
            _clamp(a[2] + (b[2] - a[2]) * t))


def _make_background(rgb: tuple[int, int, int]) -> Image.Image:
    """Subtle diagonal gradient derived from rgb so icons look polished instead of flat."""
    top = _blend(rgb, (255, 255, 255), 0.14)
    bottom = _blend(rgb, (0, 0, 0), 0.16)
    small = Image.new("RGB", (64, 64))
    px = small.load()
    for y in range(64):
        for x in range(64):
            t = (x + y) / 126.0
            px[x, y] = _blend(top, bottom, t)
    return small.resize((SIZE, SIZE), Image.Resampling.BILINEAR)


def _fit_centered(img: Image.Image, target: int) -> Image.Image:
    """Scale img proportionally to fit inside target x target and center on a SIZE x SIZE transparent canvas."""
    bbox = img.getbbox()
    cropped = img.crop(bbox) if bbox else img
    w, h = cropped.size
    scale = min(target / max(w, 1), target / max(h, 1))
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    canvas.paste(resized, ((SIZE - nw) // 2, (SIZE - nh) // 2), resized)
    return canvas


def _avg_luminance(img: Image.Image) -> float:
    """Average perceived luminance (0..255) of non-transparent pixels."""
    small = img.resize((64, 64), Image.Resampling.BILINEAR)
    total, count = 0.0, 0
    for r, g, b, a in small.getdata():
        if a > 32:
            total += 0.299 * r + 0.587 * g + 0.114 * b
            count += 1
    return total / count if count else 255.0


def _monochrome_from_alpha(img: Image.Image) -> Image.Image:
    alpha = img.getchannel("A")
    white = Image.new("RGBA", img.size, (255, 255, 255, 255))
    white.putalpha(alpha)
    return white


def _monochrome_from_opaque(img: Image.Image, bg: tuple[int, int, int]) -> Image.Image | None:
    """Extract a white silhouette from an opaque icon by separating pixels distinct from its background color."""
    small = img.convert("RGB").resize((256, 256), Image.Resampling.BILINEAR)
    mask = Image.new("L", (256, 256), 0)
    mpx = mask.load()
    spx = small.load()
    lit = 0
    for y in range(256):
        for x in range(256):
            r, g, b = spx[x, y]
            dist = abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2])
            if dist > 60:
                mpx[x, y] = min(255, (dist - 60) * 4)
                lit += 1
    ratio = lit / (256 * 256)
    if not 0.03 <= ratio <= 0.80:
        return None
    full_mask = mask.resize((SIZE, SIZE), Image.Resampling.BILINEAR)
    # Fit the extracted silhouette cleanly inside the adaptive safe zone.
    sil = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 255))
    sil.putalpha(full_mask)
    return _fit_centered(sil, int(SIZE * 0.52))


def _rounded_splash(img: Image.Image) -> Image.Image:
    """Rounded-square version of an opaque icon on a transparent canvas for the splash screen."""
    small = img.convert("RGBA").resize((int(SIZE * 0.80), int(SIZE * 0.80)), Image.Resampling.LANCZOS)
    w, h = small.size
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=int(w * 0.22), fill=255)
    canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    canvas.paste(small, ((SIZE - w) // 2, (SIZE - h) // 2), mask)
    return canvas


def _initials(name: str) -> str:
    clean = re.sub(r"^my[:\s]+", "", name.strip(), flags=re.I)
    words = re.findall(r"[A-Za-z0-9]+", clean)
    if not words:
        return "A"
    if len(words) == 1:
        return words[0][:2].upper() if len(words[0]) > 1 else words[0][0].upper()
    return (words[0][0] + words[1][0]).upper()


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
        "/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def _fallback_emblem(name: str) -> Image.Image:
    """Crisp white rounded badge + bold monogram on a transparent canvas."""
    canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    # Subtle outer ring so every fallback icon looks intentional, not just raw letters.
    draw.rounded_rectangle((140, 140, SIZE - 140, SIZE - 140), radius=190,
                           fill=(255, 255, 255, 42), outline=(255, 255, 255, 110), width=18)
    text = _initials(name)
    font = _load_font(340 if len(text) == 1 else 280)
    draw.text((SIZE // 2, SIZE // 2), text, fill=(255, 255, 255, 255), font=font, anchor="mm")
    return canvas


def _render_svg(svg_path: Path) -> Image.Image | None:
    if resvg_py is None:
        return None
    try:
        svg_text = svg_path.read_text("utf-8-sig")
        if "xmlns=" not in svg_text[:300]:
            svg_text = re.sub(r"<svg\b", '<svg xmlns="http://www.w3.org/2000/svg"', svg_text, count=1)
        png = resvg_py.svg_to_bytes(svg_string=svg_text, width=SIZE, height=SIZE)
        img = Image.open(io.BytesIO(png)).convert("RGBA")
        return img if img.getbbox() else None
    except Exception:
        return None


def _is_transparent_bg(img: Image.Image) -> bool:
    pts = [(0, 0), (SIZE - 1, 0), (0, SIZE - 1), (SIZE - 1, SIZE - 1),
           (SIZE // 2, 0), (SIZE // 2, SIZE - 1), (0, SIZE // 2), (SIZE - 1, SIZE // 2)]
    transparent = sum(1 for x, y in pts if img.getpixel((x, y))[3] < 16)
    return transparent >= 5


def _corner_color(img: Image.Image) -> tuple[tuple[int, int, int], int]:
    """(average RGB of corners, max per-channel spread across corners)."""
    corners = [img.getpixel(p)[:3] for p in ((0, 0), (SIZE - 1, 0), (0, SIZE - 1), (SIZE - 1, SIZE - 1))]
    avg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
    spread = max(max(c[i] for c in corners) - min(c[i] for c in corners) for i in range(3))
    return avg, spread


def _read_app_json(app: Path) -> dict:
    return json.loads((app / "app.json").read_text("utf-8-sig"))


def _sync_app_json_colors(app: Path, bg_hex: str, force_adaptive: bool = False) -> None:
    """Keep adaptiveIcon.backgroundColor and expo-splash-screen.backgroundColor in sync when still stock Expo blue."""
    path = app / "app.json"
    data = _read_app_json(app)
    expo = data.setdefault("expo", {})
    changed = False

    adaptive = expo.setdefault("android", {}).setdefault("adaptiveIcon", {})
    cur_bg = adaptive.get("backgroundColor", "").upper()
    if (force_adaptive and cur_bg != bg_hex.upper()) or cur_bg in ("", TEMPLATE_BG):
        adaptive["backgroundColor"] = bg_hex
        changed = True

    for plugin in expo.get("plugins", []):
        if isinstance(plugin, list) and len(plugin) >= 2 and plugin[0] == "expo-splash-screen" and isinstance(plugin[1], dict):
            if plugin[1].get("backgroundColor", "").upper() in ("", TEMPLATE_SPLASH_BG):
                plugin[1]["backgroundColor"] = bg_hex
                changed = True

    if changed:
        path.write_text(json.dumps(data, indent=2) + "\n", "utf-8")


def _configured_bg(app: Path) -> tuple[int, int, int] | None:
    try:
        bg = _read_app_json(app)["expo"]["android"]["adaptiveIcon"].get("backgroundColor", "")
    except (KeyError, TypeError, json.JSONDecodeError, OSError):
        return None
    if bg.upper() == TEMPLATE_BG:
        return None
    return _parse_hex(bg)


def ensure(app: Path, emit: Emit) -> None:
    """Ensure the app has its own launcher and splash icons instead of the stock Expo template ones.

    - If assets/images/icon.svg exists (written by the agent), renders it into all 5 Expo icon PNGs.
    - Otherwise, if assets/images/icon.png is still identical to the template's icon, generates a distinct
      colored monogram icon so no app ever ships with the stock Expo chevron.
    - Leaves custom PNGs untouched when an agent replaced them directly without icon.svg.
    """
    images = app / "assets" / "images"
    images.mkdir(parents=True, exist_ok=True)
    icon_png = images / "icon.png"
    svg_path = images / "icon.svg"

    vibe = workspace.read_vibe(app.name)
    name = vibe.get("name") or app.name
    is_template = (not icon_png.exists()) or (_file_hash(icon_png) == _template_icon_hash())

    svg_img = None
    if svg_path.exists():
        # Skip re-rendering if PNGs were already rendered after the latest edit to icon.svg and app.json.
        app_json = app / "app.json"
        latest_input = max(svg_path.stat().st_mtime, app_json.stat().st_mtime if app_json.exists() else 0)
        if not is_template and icon_png.exists() and icon_png.stat().st_mtime >= latest_input:
            return
        svg_img = _render_svg(svg_path)
        if svg_img is None:
            emit("build", "icon.svg could not be rendered; using generated monogram icon")
    elif not is_template:
        return

    configured_bg = _configured_bg(app)

    opaque_svg = svg_img is not None and not _is_transparent_bg(svg_img)
    if opaque_svg:
        # Agent drew a full-bleed icon with its own background inside icon.svg.
        corner_rgb, spread = _corner_color(svg_img)
        bg_rgb = corner_rgb
        bg_img = Image.new("RGB", (SIZE, SIZE), corner_rgb)
        icon_out = svg_img.convert("RGB")
        if spread <= 18:
            # Solid background: scale into the safe zone seamlessly against the matching background layer.
            fg_inner = svg_img.resize((int(SIZE * 0.72), int(SIZE * 0.72)), Image.Resampling.LANCZOS)
            fg_out = Image.new("RGBA", (SIZE, SIZE), (*corner_rgb, 255))
            off = (SIZE - fg_inner.size[0]) // 2
            fg_out.paste(fg_inner, (off, off), fg_inner)
        else:
            fg_out = svg_img
        mono_out = _monochrome_from_opaque(svg_img, corner_rgb) or _monochrome_from_alpha(_fit_centered(_fallback_emblem(name), int(SIZE * 0.52)))
        splash_out = _rounded_splash(svg_img)
        source = "icon.svg"
    else:
        emblem = svg_img if svg_img is not None else _fallback_emblem(name)
        if configured_bg is not None:
            bg_rgb = configured_bg
        else:
            picked = _pick_color(f"{app.name}:{name}")
            # If the agent drew a very dark emblem without setting a background color, tint it light for contrast.
            bg_rgb = _blend(picked, (255, 255, 255), 0.84) if (svg_img is not None and _avg_luminance(emblem) < 80) else picked
        bg_img = _make_background(bg_rgb)
        fg_out = _fit_centered(emblem, int(SIZE * 0.52))
        icon_emblem = _fit_centered(emblem, int(SIZE * 0.66))
        icon_out = bg_img.convert("RGBA")
        icon_out.alpha_composite(icon_emblem)
        icon_out = icon_out.convert("RGB")
        mono_out = _monochrome_from_alpha(fg_out)
        splash_out = _fit_centered(emblem, int(SIZE * 0.80))
        source = "icon.svg" if svg_img is not None else "generated monogram"

    # Update app.json before saving icon.png so icon.png's mtime stays >= app.json's mtime.
    _sync_app_json_colors(app, _to_hex(bg_rgb), force_adaptive=opaque_svg)
    fg_out.save(images / "android-icon-foreground.png", "PNG")
    bg_img.save(images / "android-icon-background.png", "PNG")
    mono_out.save(images / "android-icon-monochrome.png", "PNG")
    splash_out.save(images / "splash-icon.png", "PNG")
    icon_out.save(images / "icon.png", "PNG")
    emit("build", f"icons ready ({source}, background {_to_hex(bg_rgb)})")
