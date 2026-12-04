import argparse
import glob
import json
import math
import os
import subprocess
from datetime import datetime
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
DEFAULT_ASSETS_DIR = os.path.join(REPO_ROOT, "assets")
DEFAULT_GQL_JSON = os.path.join(SCRIPT_DIR, "fawk_qp_gql_latest.json")
DEFAULT_NAGA_SOURCE = os.path.join(DEFAULT_ASSETS_DIR, "banner-bottom.png")

# Strict Echidna Monochrome Editorial Palette
CANVAS_BG = "#0D1117"
CANVAS_RGB = (13, 17, 23)
BG_TOP = "#0B0E14"
BG_BOT = "#101319"
CHIP_BG = "#12161E"
TRACK_BG = "#161B22"
BORDER_COLOR = "#242933"
DIVIDER_LINE = "#1C212B"

TITLE_COLOR = "#F2F4F8"   # Porcelain white
BODY_COLOR = "#B4BCC8"    # Cool silver
META_COLOR = "#7A8291"    # Muted ash

ACCENT_PURE = "#FFFFFF"
ACCENT_BRIGHT = "#D0D7DE"
ACCENT_MID = "#8B949E"
ACCENT_DIM = "#484F58"

BRANCH_INK = "#07090D"
BRANCH_CORE = "#141922"
BRANCH_RIM = "#384150"
BRANCH_FINE = "#505A6B"
BLOSSOM_WHITE = "#F2F4F8"
BLOSSOM_PURE = "#FFFFFF"
BLOSSOM_SHADE = "#C5CDD9"

# Pillow resolves bare font names through the platform font directories.
FONT_BOLD = ["segoeuib.ttf", "DejaVuSans-Bold.ttf"]
FONT_REG = ["segoeui.ttf", "DejaVuSans.ttf"]
FONT_MONO = ["consolab.ttf", "DejaVuSansMono-Bold.ttf"]

# Project verification snapshot, not a live CI feed.
SHOWCASE = {
    "ChGhost": {"version": "v2.4.2", "tests": "377 xUnit", "duration": "2 s"},
    "batt-tray": {
        "version": "v1.4.0",
        "binary": "280,064 bytes (273.5 KiB)",
        "tests": "CI: Rust 17 Win / 2 Linux; C++ 8 Win / 3 Linux",
    },
    "Neuro_Project": {"cv": "98.06% CV", "tests": "45 tests"},
    "campusmind": {"tests": "58 pytest"},
    "financial_exchange": {
        "tests": "30 passed, 30 subtests",
        "duration": "1.65s",
        "smoke": "3 Windows Release smoke modes",
    },
}


def pick_font(candidates, size):
    """Load the first available TrueType font at the requested size."""
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def smoothstep(edge0, edge1, x):
    """Smooth Hermite interpolation in [0, 1]; supports descending ranges when edge0 > edge1."""
    if edge0 > edge1:
        return 1.0 - smoothstep(edge1, edge0, x)
    t = np.clip((x - edge0) / max(1e-6, edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def resolve_tree_source(assets_dir, explicit_path=None):
    """Locate real cherry tree photograph via CLI flag, assets/sources/, or assets/."""
    if explicit_path:
        if not os.path.exists(explicit_path):
            raise FileNotFoundError(f"Cherry tree source not found: {explicit_path}")
        return explicit_path
    search_dirs = [os.path.join(assets_dir, "sources"), assets_dir]
    for sdir in search_dirs:
        for ext in ("jpg", "jpeg", "png", "webp"):
            candidate = os.path.join(sdir, f"tree-source.{ext}")
            if os.path.exists(candidate):
                return candidate
        matches = sorted(glob.glob(os.path.join(sdir, "tree-source.*")))
        if matches:
            return matches[0]
    raise FileNotFoundError("No real cherry tree source found (expected assets/sources/tree-source.*).")


def resolve_echidna_source(assets_dir, explicit_path=None):
    """Locate authentic anime Echidna frame via CLI flag, assets/sources/, or assets/."""
    if explicit_path:
        if not os.path.exists(explicit_path):
            raise FileNotFoundError(f"Echidna source not found: {explicit_path}")
        return explicit_path
    search_dirs = [os.path.join(assets_dir, "sources"), assets_dir]
    for sdir in search_dirs:
        for stem in ("echidna-new", "echidna-source"):
            for ext in ("png", "jpg", "jpeg", "webp"):
                candidate = os.path.join(sdir, f"{stem}.{ext}")
                if os.path.exists(candidate):
                    return candidate
            matches = sorted(glob.glob(os.path.join(sdir, f"{stem}.*")))
            if matches:
                return matches[0]
    raise FileNotFoundError("No authentic Echidna source found (expected assets/sources/echidna-source.*).")


def resolve_naga_source(assets_dir, explicit_path=None):
    """Locate existing Naga source artwork inside assets/ without modifying it."""
    if explicit_path:
        if not os.path.exists(explicit_path):
            raise FileNotFoundError(f"Naga source not found: {explicit_path}")
        return explicit_path
    for candidate in (
        glob.glob(os.path.join(assets_dir, "naga-source.*"))
        + [os.path.join(assets_dir, "banner-bottom.png"), os.path.join(assets_dir, "banner.jpg")]
    ):
        if os.path.exists(candidate):
            return candidate
    raise FileNotFoundError("No Naga source artwork found in assets/.")


def refresh_gql_snapshot(gql_path):
    """Query GitHub GraphQL API via gh CLI for live public telemetry."""
    query = (
        'query { user(login: "fawk-qp") { '
        "repositories(first: 20, privacy: PUBLIC, isFork: false) { "
        "totalCount nodes { name defaultBranchRef { name target { ... on Commit { history { totalCount } } } } "
        "languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } } } "
        "contributionsCollection { totalCommitContributions restrictedContributionsCount "
        "contributionCalendar { totalContributions weeks { contributionDays { date contributionCount weekday } } } } } }"
    )
    raw = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={query}"], text=True)
    parsed = json.loads(raw)
    with open(gql_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(parsed, f, ensure_ascii=False)
    print(f"Refreshed GraphQL telemetry at {gql_path}")
    return parsed


def grade_obsidian_mono(
    img: Image.Image,
    shadow_floor: float = 0.28,
    highlight_gamma: float = 1.0,
    sky_suppress: float = 0.0,
    sharpness: float = 1.15,
) -> Image.Image:
    """Unified monochrome obsidian grading curve shared across all three banners."""
    has_alpha = img.mode == "RGBA"
    alpha_band = img.getchannel("A") if has_alpha else None
    rgb = ImageEnhance.Sharpness(img.convert("RGB")).enhance(sharpness)
    arr = np.asarray(rgb, dtype=np.float32) / 255.0

    # Photographic luminance weighting: sinks blue skies & indigo shadows cleanly to #0D1117
    # while lifting porcelain-white blossoms, Echidna's hair, and Naga's highlights.
    lum = 0.54 * arr[..., 0] + 0.40 * arr[..., 1] + 0.06 * arr[..., 2]
    if sky_suppress > 0.0:
        gb_excess = np.clip(0.5 * (arr[..., 1] + arr[..., 2]) - arr[..., 0], 0.0, 1.0)
        lum = np.clip(lum - sky_suppress * gb_excess, 0.0, 1.0)

    norm = np.clip((lum - shadow_floor) / max(1e-5, 1.0 - shadow_floor), 0.0, 1.0)
    if highlight_gamma != 1.0:
        norm = np.power(norm, highlight_gamma)
    s_curve = norm * norm * (3.0 - 2.0 * norm)
    toned = np.clip(0.58 * np.power(norm, 0.92) + 0.42 * s_curve, 0.0, 1.0)

    # Strictly neutral cool-obsidian palette stops: #0D1117 -> #161B22 -> #7A8291 -> #B4BCC8 -> #F2F4F8
    stops_t = np.array([0.0, 0.05, 0.48, 0.73, 1.0], dtype=np.float32)
    stops_r = np.array([13.0, 22.0, 122.0, 180.0, 242.0], dtype=np.float32)
    stops_g = np.array([17.0, 27.0, 130.0, 188.0, 244.0], dtype=np.float32)
    stops_b = np.array([23.0, 34.0, 145.0, 200.0, 248.0], dtype=np.float32)

    out = np.empty((arr.shape[0], arr.shape[1], 3), dtype=np.float32)
    out[..., 0] = np.interp(toned, stops_t, stops_r)
    out[..., 1] = np.interp(toned, stops_t, stops_g)
    out[..., 2] = np.interp(toned, stops_t, stops_b)

    graded = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    if alpha_band is not None:
        graded.putalpha(alpha_band)
    return graded


def draw_pil_sparkle(draw, cx, cy, r_outer, r_inner, color, rotation_deg=0.0):
    """Draw a crisp 4-point geometric UI bullet star."""
    pts = []
    for i in range(8):
        ang = math.radians(i * 45.0 + rotation_deg)
        rad = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=color)


def create_obsidian_canvas(width, height, halo_center=None, halo_radii=(360.0, 240.0), dot_opacity=0.055):
    """Create a deep #0D1117 obsidian base with subtle editorial micro-dot grain and soft silver halo."""
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    canvas = np.zeros((height, width, 3), dtype=np.float32)
    canvas[..., 0] = CANVAS_RGB[0]
    canvas[..., 1] = CANVAS_RGB[1]
    canvas[..., 2] = CANVAS_RGB[2]

    sp = 16.0
    gx = (xx % sp) - sp * 0.5
    gy = (yy % sp) - sp * 0.5
    dist = np.sqrt(gx * gx + gy * gy)
    edge_mask = (
        smoothstep(0.0, 96.0, xx)
        * smoothstep(width, width - 96.0, xx)
        * smoothstep(0.0, 52.0, yy)
        * smoothstep(height, height - 52.0, yy)
    )
    dot_alpha = np.clip((1.15 - dist) / 1.1, 0.0, 1.0) * dot_opacity * edge_mask
    canvas = canvas * (1.0 - dot_alpha[..., None]) + np.array([150.0, 162.0, 180.0])[None, None, :] * dot_alpha[..., None]

    if halo_center is not None:
        hx, hy = halo_center
        rx, ry = halo_radii
        d2 = ((xx - hx) / rx) ** 2 + ((yy - hy) / ry) ** 2
        halo = np.exp(-d2 * 1.45) * edge_mask
        canvas += halo[..., None] * np.array([18.0, 22.0, 29.0])[None, None, :]

    return Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")


def apply_feathered_mask(img_rgba: Image.Image, left_fade=160.0, right_fade=48.0, top_fade=22.0, bottom_fade=22.0):
    """Multiply existing alpha with smooth 4-edge gradient fading cleanly into #0D1117."""
    w, h = img_rgba.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    m_left = smoothstep(0.0, left_fade, xx) if left_fade > 0 else 1.0
    m_right = smoothstep(float(w), float(w) - right_fade, xx) if right_fade > 0 else 1.0
    m_top = smoothstep(0.0, top_fade, yy) if top_fade > 0 else 1.0
    m_bot = smoothstep(float(h), float(h) - bottom_fade, yy) if bottom_fade > 0 else 1.0
    mask = m_left * m_right * m_top * m_bot

    existing = np.asarray(img_rgba.getchannel("A"), dtype=np.float32) / 255.0
    out_alpha = np.clip(existing * mask * 255.0, 0, 255).astype(np.uint8)
    res = img_rgba.copy()
    res.putalpha(Image.fromarray(out_alpha, mode="L"))
    return res


def apply_radial_feather(img_rgba: Image.Image, cx_frac=0.5, cy_frac=0.5, rx_frac=0.50, ry_frac=0.52, inner=0.45):
    """Multiply alpha with a smooth elliptical radial falloff so subjects emerge organically from #0D1117."""
    w, h = img_rgba.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt(((xx - w * cx_frac) / max(1.0, w * rx_frac)) ** 2 + ((yy - h * cy_frac) / max(1.0, h * ry_frac)) ** 2)
    mask = smoothstep(1.0, inner, dist)
    existing = np.asarray(img_rgba.getchannel("A"), dtype=np.float32) / 255.0
    out_alpha = np.clip(existing * mask * 255.0, 0, 255).astype(np.uint8)
    res = img_rgba.copy()
    res.putalpha(Image.fromarray(out_alpha, mode="L"))
    return res


def blend_outer_border_obsidian(img_rgba: Image.Image, edge_x=22.0, edge_y=16.0) -> Image.Image:
    """Ensure all four outer edges dissolve seamlessly to exact GitHub Dark #0D1117."""
    w, h = img_rgba.size
    arr = np.asarray(img_rgba.convert("RGB"), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    border_fade = (
        smoothstep(0.0, edge_x, xx)
        * smoothstep(float(w), float(w) - edge_x, xx)
        * smoothstep(0.0, edge_y, yy)
        * smoothstep(float(h), float(h) - edge_y, yy)
    )
    bg_arr = np.array(CANVAS_RGB, dtype=np.float32)[None, None, :]
    blended = bg_arr * (1.0 - border_fade[..., None]) + arr * border_fade[..., None]
    return Image.fromarray(np.clip(blended, 0, 255).astype(np.uint8), mode="RGB")


def build_hero_tree_banner(assets_dir, tree_art_path=None):
    """Build Banner 1 (Top Hero — assets/banner-hero-tree.png, 1600x480) with nocturnal cherry branches."""
    W, H = 1600, 480
    source_path = resolve_tree_source(assets_dir, tree_art_path)
    raw_tree = Image.open(source_path).convert("RGB")
    base = create_obsidian_canvas(W, H, halo_center=(1180.0, 240.0), halo_radii=(420.0, 240.0), dot_opacity=0.05)

    # Crop watermark-free nocturnal yozakura branch region before mirroring so branches arch inward from right
    tw, th = raw_tree.size
    clean_crop = raw_tree.crop((int(tw * 0.02), int(th * 0.01), int(tw * 0.89), int(th * 0.85)))
    flipped_tree = clean_crop.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    target_w = 1040
    cw, ch = flipped_tree.size
    scaled_h = int(round(target_w * (ch / float(cw))))
    resized = flipped_tree.resize((target_w, scaled_h), Image.Resampling.LANCZOS)
    if scaled_h > H:
        y_off = (scaled_h - H) // 2
        resized = resized.crop((0, y_off, target_w, y_off + H))

    graded = grade_obsidian_mono(
        resized,
        shadow_floor=0.14,
        highlight_gamma=1.45,
        sharpness=1.25,
    )
    feathered = apply_feathered_mask(graded, left_fade=340.0, right_fade=72.0, top_fade=34.0, bottom_fade=44.0)

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(feathered, (W - target_w, (H - feathered.height) // 2), feathered)
    base = Image.alpha_composite(base, layer)

    # Left ~42% crisp monochrome Radim typography block
    f_eyebrow = pick_font(FONT_MONO, 14)
    f_handle = pick_font(FONT_MONO, 15)
    f_title = pick_font(FONT_BOLD, 92)
    f_sub = pick_font(FONT_BOLD, 22)
    f_loc = pick_font(FONT_REG, 18)
    f_pill = pick_font(FONT_MONO, 14)
    f_micro = pick_font(FONT_MONO, 12)

    x0 = 68
    draw = ImageDraw.Draw(base)

    # Subtle hairline editorial rule on far left edge
    draw.rectangle((42, 60, 44, 418), fill=(36, 41, 51, 220))
    draw.rectangle((42, 60, 44, 128), fill=(242, 244, 248, 220))

    # Top eyebrow bar
    eyebrow = "AI SYSTEMS  //  BACKEND  //  SECURITY"
    ebb = draw.textbbox((0, 0), eyebrow, font=f_eyebrow)
    eb_w = (ebb[2] - ebb[0]) + 28
    draw.rounded_rectangle((x0, 60, x0 + eb_w, 89), radius=5, fill=(18, 22, 30, 245), outline=(43, 50, 64, 235), width=1)
    draw.rectangle((x0, 60, x0 + 4, 89), fill=(242, 244, 248, 255))
    draw.text((x0 + 14, 67), eyebrow, font=f_eyebrow, fill=(208, 215, 222, 255))

    # @fawk-qp handle pill
    h_text = "@fawk-qp"
    hbb = draw.textbbox((0, 0), h_text, font=f_handle)
    hx = x0 + eb_w + 10
    hw = (hbb[2] - hbb[0]) + 22
    draw.rounded_rectangle((hx, 60, hx + hw, 89), radius=5, fill=(18, 22, 30, 245), outline=(56, 65, 80, 235), width=1)
    draw.text((hx + 11, 66), h_text, font=f_handle, fill=(242, 244, 248, 255))

    # Crisp porcelain-white Radim title with subtle obsidian separation shadow
    title_y = 104
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.text((x0, title_y + 4), "Radim", font=f_title, fill=(5, 7, 10, 220))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=6))
    base = Image.alpha_composite(base, shadow)
    draw = ImageDraw.Draw(base)
    draw.text((x0, title_y), "Radim", font=f_title, fill=(242, 244, 248, 255))

    # Subtitle & ITMO location
    draw.text((x0 + 2, 216), "AI Engineering · Backend Architecture", font=f_sub, fill=(208, 215, 222, 255))
    draw_pil_sparkle(draw, x0 + 8, 260, 6.0, 1.8, (242, 244, 248, 235))
    draw.text((x0 + 22, 249), "Systems & Security · ITMO (Saint Petersburg)", font=f_loc, fill=(139, 148, 158, 255))

    # 2x2 crisp monochrome domain pills
    pills = [
        ("Python / FastAPI", (255, 255, 255, 245)),
        ("C# / .NET 10", (208, 215, 222, 240)),
        ("Rust / C++17", (180, 188, 200, 235)),
        ("AI Red Teaming", (139, 148, 158, 235)),
    ]
    px, py = x0, 312
    for idx, (label, dot_col) in enumerate(pills):
        bb = draw.textbbox((0, 0), label, font=f_pill)
        pw = (bb[2] - bb[0]) + 34
        ph = 32
        draw.rounded_rectangle((px, py, px + pw, py + ph), radius=6, fill=(18, 22, 30, 245), outline=(43, 50, 64, 240), width=1)
        draw.ellipse((px + 10, py + 12, px + 17, py + 19), fill=dot_col)
        draw.text((px + 24, py + 8), label, font=f_pill, fill=(242, 244, 248, 255))
        if idx == 1:
            px = x0
            py += 42
        else:
            px += pw + 12

    draw.text((x0, 412), "MONOCHROME EDITION  //  OBSIDIAN · SAKURA · ECHIDNA · NAGA", font=f_micro, fill=(122, 130, 145, 225))

    out_img = blend_outer_border_obsidian(base, edge_x=22.0, edge_y=16.0)
    out_path = os.path.join(assets_dir, "banner-hero-tree.png")
    out_img.save(out_path, format="PNG", optimize=True)
    print(f"Saved {out_path} ({os.path.getsize(out_path)} bytes, {W}x{H}, real cherry tree photo)")


def grade_echidna_fullframe_mono(img: Image.Image, echidna_accent: str = "none") -> Image.Image:
    """Grade full-frame Echidna illustration into highlight-preserving cool obsidian monochrome."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0

    # Balanced anime luminance preserves delicate skin shading, eyelashes, collar lace, and hair strands.
    lum = 0.28 * arr[..., 0] + 0.52 * arr[..., 1] + 0.20 * arr[..., 2]
    cyan_signal = np.clip((arr[..., 1] + arr[..., 2]) * 0.5 - arr[..., 0], 0.0, 1.0)
    red_signal = np.clip(arr[..., 0] - 0.58 * arr[..., 1] - 0.25 * arr[..., 2], 0.0, 1.0)
    lum = np.clip(lum + 0.14 * cyan_signal, 0.0, 1.0)

    # Fine micro-contrast sharpens eyelashes, iris highlights, hair wisps, and collar stitching without halos.
    blur_fine = np.asarray(
        Image.fromarray(np.clip(lum * 255.0, 0, 255).astype(np.uint8), mode="L").filter(
            ImageFilter.GaussianBlur(radius=0.8)
        ),
        dtype=np.float32,
    ) / 255.0
    lum_crisp = np.clip(lum + 0.35 * (lum - blur_fine), 0.0, 1.0)

    # Highlight-preserving cool obsidian curve: anchors dark sky to #0B0E14/#0D1117 without blowing out face highlights.
    black_pt = 0.045
    x = np.clip((lum_crisp - black_pt) / (1.0 - black_pt), 0.0, 1.0)
    ctrl_x = np.array([0.0, 0.06, 0.16, 0.30, 0.46, 0.62, 0.76, 0.88, 0.96, 1.0], dtype=np.float32)
    ctrl_y = np.array([0.0, 0.024, 0.112, 0.275, 0.49, 0.695, 0.85, 0.935, 0.980, 0.996], dtype=np.float32)
    toned = np.interp(x, ctrl_x, ctrl_y)

    # Strictly neutral cool-obsidian palette stops: #0B0E14 -> #0D1117 -> #161B22 -> #7A8291 -> #B4BCC8 -> #F2F4F8.
    stops_t = np.array([0.0, 0.04, 0.12, 0.48, 0.74, 1.0], dtype=np.float32)
    stops_r = np.array([11.0, 13.0, 22.0, 122.0, 180.0, 242.0], dtype=np.float32)
    stops_g = np.array([14.0, 17.0, 27.0, 130.0, 188.0, 244.0], dtype=np.float32)
    stops_b = np.array([20.0, 23.0, 34.0, 145.0, 200.0, 248.0], dtype=np.float32)

    out = np.empty_like(arr)
    out[..., 0] = np.interp(toned, stops_t, stops_r)
    out[..., 1] = np.interp(toned, stops_t, stops_g)
    out[..., 2] = np.interp(toned, stops_t, stops_b)

    if echidna_accent == "crimson":
        # Optional subtle #8F2432 muted crimson accent on floral/butterfly color signals only.
        accent_mask = smoothstep(0.10, 0.32, np.maximum(red_signal * 1.4, cyan_signal * 0.9)) * smoothstep(0.08, 0.28, toned)
        crim = np.array([143.0, 36.0, 50.0], dtype=np.float32)[None, None, :] * (0.55 + 0.55 * toned[..., None])
        out = out * (1.0 - accent_mask[..., None]) + np.clip(crim, 13.0, 168.0) * accent_mask[..., None]

    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")


def apply_hairline_card_frame(img_rgb: Image.Image, inset: int = 2, radius: int = 22, border_w: int = 2) -> Image.Image:
    """Frame an image with a supersampled #242933 hairline rounded border matching profile cards."""
    w, h = img_rgb.size
    ss = 2
    box = (inset * ss, inset * ss, (w - inset) * ss - 1, (h - inset) * ss - 1)
    mask_hi = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(mask_hi).rounded_rectangle(box, radius=radius * ss, fill=255)
    mask = mask_hi.resize((w, h), Image.Resampling.LANCZOS)

    bg = Image.new("RGBA", (w, h), CANVAS_RGB + (255,))
    framed = Image.composite(img_rgb.convert("RGBA"), bg, mask)

    border_hi = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    ImageDraw.Draw(border_hi).rounded_rectangle(
        box, radius=radius * ss, outline=(36, 41, 51, 255), width=border_w * ss
    )
    border = border_hi.resize((w, h), Image.Resampling.LANCZOS)
    return Image.alpha_composite(framed, border).convert("RGB")


def build_echidna_banner(assets_dir, echidna_art_path=None, echidna_accent="none"):
    """Render an opt-in static preview without touching the profile's animated banner."""
    W, H = 1600, 400
    ech_path = resolve_echidna_source(assets_dir, echidna_art_path)
    raw_ech = Image.open(ech_path).convert("RGB")
    rw, rh = raw_ech.size

    # Intentional 4:1 widescreen crop centered cleanly on Echidna's eyes, face, collar, butterfly clip, and flowing hair.
    crop_h = max(1, min(rh, rw // 4))
    y0 = max(0, min(rh - crop_h, int(round(rh * (336.0 / 2480.0)))))
    cropped = raw_ech.crop((0, y0, rw, y0 + crop_h)).resize((W, H), Image.Resampling.LANCZOS)

    graded = grade_echidna_fullframe_mono(cropped, echidna_accent=echidna_accent)

    # Gently anchor subtle lower-right corner glow to #0B0E14 without smudging crisp hair edges at top/bottom.
    arr = np.asarray(graded, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    corner_dim = 1.0 - 0.58 * smoothstep(W * 0.72, float(W), xx) * smoothstep(H * 0.72, float(H), yy)
    keep = np.clip(corner_dim, 0.0, 1.0)[..., None]
    obsidian = np.array([11.0, 14.0, 20.0], dtype=np.float32)[None, None, :]
    anchored = Image.fromarray(np.clip(obsidian * (1.0 - keep) + arr * keep, 0, 255).astype(np.uint8), mode="RGB")

    out_img = apply_hairline_card_frame(anchored, inset=2, radius=22, border_w=2)
    out_path = os.path.join(assets_dir, "echidna-preview.png")
    out_img.save(out_path, format="PNG", optimize=True)
    print(
        f"Saved {out_path} ({os.path.getsize(out_path)} bytes, {W}x{H}, "
        f"full-frame obsidian Echidna Path A [accent={echidna_accent}])"
    )


def build_naga_footer_banner(assets_dir, naga_mode="mono", naga_source=None, tree_art_path=None):
    """Build Banner 3 (Bottom Footer — assets/banner-naga.png, 1600x480) from untouched Naga artwork."""
    del tree_art_path
    W, H = 1600, 480
    src_path = resolve_naga_source(assets_dir, naga_source)
    raw = Image.open(src_path).convert("RGB")

    # Widen Naga smoothly across the horizontal canvas while keeping 100% of her hat dome, face, collar, and trident
    target_w = 1480
    scaled_h = int(round(raw.height * (target_w / float(raw.width))))
    resized = raw.resize((target_w, scaled_h), Image.Resampling.LANCZOS)
    if scaled_h > H:
        y0 = min(scaled_h - H, 4)
        resized = resized.crop((0, y0, target_w, y0 + H))

    if naga_mode == "mono":
        graded = grade_obsidian_mono(resized)
    elif naga_mode == "color":
        enhanced = ImageEnhance.Contrast(ImageEnhance.Sharpness(resized).enhance(1.10)).enhance(1.04)
        graded = enhanced.convert("RGBA")
    else:
        raise ValueError(f"Unsupported --naga-mode: {naga_mode}")

    feathered = apply_feathered_mask(graded, left_fade=145.0, right_fade=145.0, top_fade=22.0, bottom_fade=34.0)

    base = create_obsidian_canvas(W, H, halo_center=(800.0, 240.0), halo_radii=(620.0, 220.0), dot_opacity=0.045)
    paste_x = (W - target_w) // 2
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(feathered, (paste_x, (H - feathered.height) // 2), feathered)
    base = Image.alpha_composite(base, layer)

    out_img = blend_outer_border_obsidian(base, edge_x=22.0, edge_y=16.0)
    out_path = os.path.join(assets_dir, "banner-naga.png")
    out_img.save(out_path, format="PNG", optimize=True)
    print(f"Saved {out_path} ({os.path.getsize(out_path)} bytes, {W}x{H}, naga_mode={naga_mode})")


def svg_sakura_blossom(cx, cy, r, rot_deg=0, accent=ACCENT_BRIGHT, opacity=0.92):
    """Return a crisp monochrome 5-petal white cherry blossom SVG group."""
    p = (
        f"M 0 {-0.08*r:.2f} "
        f"C {-0.36*r:.2f} {-0.34*r:.2f}, {-0.44*r:.2f} {-0.78*r:.2f}, {-0.17*r:.2f} {-0.98*r:.2f} "
        f"Q {-0.06*r:.2f} {-0.95*r:.2f}, 0 {-0.82*r:.2f} "
        f"Q {0.06*r:.2f} {-0.95*r:.2f}, {0.17*r:.2f} {-0.98*r:.2f} "
        f"C {0.44*r:.2f} {-0.78*r:.2f}, {0.36*r:.2f} {-0.34*r:.2f}, 0 {-0.08*r:.2f} Z"
    )
    petals = []
    for k in range(5):
        ang = k * 72
        petals.append(
            f'<g transform="rotate({ang})">'
            f'<path d="{p}" fill="{BLOSSOM_WHITE}" stroke="{BLOSSOM_SHADE}" stroke-width="0.45" stroke-opacity="0.45"/>'
            f'<path d="{p}" transform="scale(0.48, 0.42)" fill="{ACCENT_MID}" fill-opacity="0.16"/>'
            f'<line x1="0" y1="-{0.14*r:.2f}" x2="0" y2="-{0.56*r:.2f}" stroke="{ACCENT_MID}" stroke-width="0.45" stroke-opacity="0.34"/>'
            f"</g>"
        )
    stamens = []
    for k in range(7):
        ang = math.radians(k * (360.0 / 7.0) + 14.0)
        sx = r * 0.26 * math.cos(ang)
        sy = r * 0.26 * math.sin(ang)
        stamens.append(
            f'<line x1="0" y1="0" x2="{sx:.2f}" y2="{sy:.2f}" stroke="{META_COLOR}" stroke-width="0.58" stroke-opacity="0.75"/>'
            f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="{max(0.65, r*0.052):.2f}" fill="{accent}" fill-opacity="0.92"/>'
        )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot_deg:.1f})" opacity="{opacity:.2f}">'
        f'{"".join(petals)}'
        f'<circle cx="0" cy="0" r="{r*0.16:.2f}" fill="{ACCENT_BRIGHT}" fill-opacity="0.40"/>'
        f'{"".join(stamens)}'
        f'<circle cx="0" cy="0" r="{max(0.85, r*0.082):.2f}" fill="{BRANCH_CORE}"/>'
        f"</g>"
    )


def svg_sakura_petal(cx, cy, r, rot_deg=0, opacity=0.62, fill=BLOSSOM_WHITE):
    """Return a single notched monochrome cherry petal."""
    p = (
        f"M 0 {-0.08*r:.2f} "
        f"C {-0.34*r:.2f} {-0.34*r:.2f}, {-0.40*r:.2f} {-0.78*r:.2f}, {-0.15*r:.2f} {-0.98*r:.2f} "
        f"Q {-0.05*r:.2f} {-0.94*r:.2f}, 0 {-0.82*r:.2f} "
        f"Q {0.05*r:.2f} {-0.94*r:.2f}, {0.15*r:.2f} {-0.98*r:.2f} "
        f"C {0.40*r:.2f} {-0.78*r:.2f}, {0.34*r:.2f} {-0.34*r:.2f}, 0 {-0.08*r:.2f} Z"
    )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot_deg:.1f})" opacity="{opacity:.2f}">'
        f'<path d="{p}" fill="{fill}" stroke="{BLOSSOM_SHADE}" stroke-width="0.35" stroke-opacity="0.38"/>'
        f"</g>"
    )


def svg_sakura_bud(cx, cy, r, rot_deg=0, opacity=0.86):
    """Return a closed monochrome white sakura bud."""
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot_deg:.1f})" opacity="{opacity:.2f}">'
        f'<path d="M 0 0 C {-0.38*r:.2f} {-0.35*r:.2f}, {-0.32*r:.2f} {-0.82*r:.2f}, 0 {-r:.2f} '
        f'C {0.32*r:.2f} {-0.82*r:.2f}, {0.38*r:.2f} {-0.35*r:.2f}, 0 0 Z" fill="{BLOSSOM_WHITE}" stroke="{BLOSSOM_SHADE}" stroke-width="0.45"/>'
        f'<path d="M {-0.26*r:.2f} {-0.16*r:.2f} Q 0 {0.16*r:.2f} {0.26*r:.2f} {-0.16*r:.2f} L 0 0.08 Z" fill="{BRANCH_CORE}"/>'
        f"</g>"
    )


def svg_sakura_branch(d_path, stroke_w=2.0):
    """Return a sumi-e dark branch stroke with subtle cool silver highlight."""
    return (
        f'<path d="{d_path}" stroke="{BRANCH_CORE}" stroke-width="{stroke_w:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{d_path}" stroke="{BRANCH_RIM}" stroke-width="{max(0.55, stroke_w*0.28):.1f}" stroke-linecap="round" stroke-opacity="0.72" transform="translate(0,-0.5)"/>'
    )


def svg_tapered_bough(points_widths):
    """Build a tapered calligraphic sumi-e polygon + rim catchlight along (x, y, width) control points."""
    upper, lower = [], []
    n = len(points_widths)
    for i, (px, py, bw) in enumerate(points_widths):
        if i < n - 1:
            dx = points_widths[i + 1][0] - px
            dy = points_widths[i + 1][1] - py
        else:
            dx = px - points_widths[i - 1][0]
            dy = py - points_widths[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        upper.append((px + nx * bw * 0.5, py + ny * bw * 0.5))
        lower.append((px - nx * bw * 0.5, py - ny * bw * 0.5))

    def smooth_path(pts):
        d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
        for idx in range(len(pts) - 1):
            x0, y0 = pts[idx]
            x1, y1 = pts[idx + 1]
            mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            d += f" Q {x0:.1f} {y0:.1f}, {mx:.1f} {my:.1f}"
        d += f" L {pts[-1][0]:.1f} {pts[-1][1]:.1f}"
        return d

    rev_lower = list(reversed(lower))
    poly_d = smooth_path(upper) + " " + smooth_path(rev_lower).replace("M ", "L ", 1) + " Z"
    rim_d = smooth_path(upper)
    mid_pts = [(p[0], p[1]) for p in points_widths[:-1]]
    bark_d = smooth_path(mid_pts) if len(mid_pts) >= 2 else ""
    parts = [
        f'<path d="{poly_d}" fill="{BRANCH_INK}" stroke="{BRANCH_CORE}" stroke-width="0.8"/>',
        f'<path d="{rim_d}" stroke="{BRANCH_FINE}" stroke-width="0.95" stroke-opacity="0.72" stroke-linecap="round"/>',
    ]
    if bark_d:
        parts.append(f'<path d="{bark_d}" stroke="{BRANCH_RIM}" stroke-width="1.1" stroke-opacity="0.38" stroke-dasharray="14 10 6 12" stroke-linecap="round"/>')
    return "".join(parts)


def estimate_text_px(text, font_size, is_mono):
    """Estimate rendered text width in SVG pixels for bounds verification."""
    if is_mono:
        return len(text) * font_size * 0.635
    total = 0.0
    for ch in text:
        if ch in "ilIj.,:;!|' ":
            total += 0.34
        elif ch in "MW@#%&m":
            total += 0.78
        elif ch.isupper():
            total += 0.66
        else:
            total += 0.54
    return total * font_size


def verify_svg_bounds(svg_text, card_boxes, name):
    """Fail fast if any <text> element overflows its containing card bounds."""
    root = ET.fromstring(svg_text)
    for elem in root.iter():
        if not elem.tag.endswith("text"):
            continue
        x = float(elem.attrib.get("x", "0"))
        y = float(elem.attrib.get("y", "0"))
        anchor = elem.attrib.get("text-anchor", "start")
        fs = float(elem.attrib.get("font-size", "11"))
        fam = elem.attrib.get("font-family", "")
        is_mono = "mono" in fam.lower() or "consolas" in fam.lower() or "jetbrains" in fam.lower()
        txt = "".join(elem.itertext()).strip()
        if not txt:
            continue
        w = estimate_text_px(txt, fs, is_mono)
        if anchor == "end":
            x0, x1 = x - w, x
        elif anchor == "middle":
            x0, x1 = x - w * 0.5, x + w * 0.5
        else:
            x0, x1 = x, x + w

        matched = None
        for bx0, by0, bx1, by1 in card_boxes:
            if bx0 <= x <= bx1 and by0 <= y <= by1:
                matched = (bx0, by0, bx1, by1)
                break
        if matched:
            bx0, _, bx1, _ = matched
            if x0 < bx0 + 12.0 or x1 > bx1 - 12.0:
                raise AssertionError(
                    f"[{name}] Text bounds violation for '{txt}': [{x0:.1f}, {x1:.1f}] vs card [{bx0}, {bx1}]"
                )


def save_svg(path, svg_text, card_boxes=None):
    """Validate XML + text bounds and write SVG file with LF line endings."""
    ET.fromstring(svg_text)
    if card_boxes:
        verify_svg_bounds(svg_text, card_boxes, os.path.basename(path))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg_text)
    print(f"Saved {path} ({len(svg_text)} bytes)")


STACK_ROWS = (
    ("Languages", (
        ("Python", "M4 7V4q0-2 2-2h3q2 0 2 2v3H5Q2 7 2 9v2h3m7-2v3q0 2-2 2H7q-2 0-2-2V9h6q3 0 3-2V5h-3M7 4h.1M9 12h.1"),
        ("C#", "M7 5a4 4 0 1 0 0 6M10 4l-2 8m5-8-2 8M8 7h6M7 10h6"),
        ("Rust", "M8 1l2 2h3v3l2 2-2 2v3h-3l-2 2-2-2H3v-3L1 8l2-2V3h3zM6 11V5h3a2 2 0 0 1 0 4H6m3 0 2 2"),
        ("C++", "M6 5a4 4 0 1 0 0 6m3-5v4m-2-2h4m2-2v4m-2-2h4"),
        ("SQL", "M2 3h7v10H2zM2 6h7M2 9h7m2-4 3 3-3 3"),
        ("JavaScript", "M2 2h12v12H2zM7 5v5q0 2-2 1m7-6H9v3h3v3H9"),
        ("TypeScript", "M2 2h12v12H2zM4 6h4M6 6v5m6-5H9v2h3v3H9"),
    )),
    ("Backend & Data", (
        ("FastAPI", "M8 1a7 7 0 1 0 .1 0M9 3 5 9h3l-1 4 4-6H8z"),
        ("PostgreSQL", "M4 3q4-3 8 0l2 3-2 4h-2v3q-2 3-4 0m3-7v6M4 3 2 6l2 4h3m-2-5h.1m6 0h.1"),
        ("SQLAlchemy", "M8 2l6 11H2zM5 9h6M8 5v5"),
        ("asyncpg", "M2 6a6 6 0 0 1 10-3l2 2m0-4v4h-4M14 10a6 6 0 0 1-10 3l-2-2m0 4v-4h4"),
        ("Alembic", "M6 2h4m-3 0v5l-4 5q-1 2 1 2h8q2 0 1-2l-4-5V2M5 10h6"),
        ("SQLite", "M3 2h6m-6 0v12h10V7M5 11l8-9 1 2-8 9z"),
        ("Telethon", "M1 7l14-5-3 12-4-4-3 2V9l7-5-7 5z"),
    )),
    ("AI / ML / Inference", (
        ("PyTorch", "M8 2l-4 4a5 5 0 1 0 8 0l-2-2m2-2h.1"),
        ("ONNX Runtime", "M2 3h3v3H2zM11 3h3v3h-3zM6 10h4v4H6zM5 6l2 4m4-4-2 4"),
        ("llama-server / LM Studio", "M2 3h12v10H2zM5 6l2 2-2 2m4 0h3"),
        ("MNE / SHAP", "M1 8h3l2-5 3 10 2-5h4"),
        ("XGBoost / SciPy", "M6 2h4v3H6zM8 5v2M4 7h8M4 7v3M12 7v3M2 10h4v4H2zM10 10h4v4h-4z"),
    )),
    ("Systems & Desktop", (
        (".NET 10 WPF", "M2 3h12v10H2zM2 6h12M6 6v7"),
        ("Win32 API", "M2 4l12-2v12L2 12zM7 3v10M2 8h12"),
        ("Bluetooth", "M5 4l7 7-4 3V2l4 3-7 7"),
        ("Qt", "M2 4l12-1v9l-12 1zM6 6h4v4H6zM8 9l3 2"),
    )),
    ("Frontend & Supporting", (
        ("Vue.js", "M1 3h4l3 5 3-5h4L8 14z"),
        ("React", "M2 8c0-4 12-4 12 0S2 12 2 8zM5 3c3-2 9 8 6 10S2 5 5 3zM11 3c3 2-3 12-6 10S8 1 11 3z"),
        ("Vite", "M1 3l7 11 7-11-6 2-1 4-1-5z"),
        ("HTML5", "M2 2h12l-1 11-5 2-5-2zM11 5H5v3h6l-1 3-2 1-2-1"),
        ("CSS3", "M2 2h12l-1 11-5 2-5-2zM5 5h6L8 8h3l-1 3-2 1-3-1"),
        ("Flask", "M4 14h9M6 13l1-5 2-2 1-4 2 1-1 5-2 2 1 3M5 10h2"),
        ("Streamlit", "M1 6l5 2 2-6 2 6 5-2-2 6H3z"),
        ("Pillow", "M2 3h12v10H2zM2 11l4-4 3 3 2-2 3 3m-3-6h.1"),
        ("Tinkoff Invest API", "M2 2v12h12M4 11l3-4 3 1 4-4m-3 0h3v3"),
    )),
    ("Infra & Tools", (
        ("Docker", "M2 8h9l2-2 2 1-2 2q-1 4-6 4Q3 13 2 8zM4 8V5h6v3M7 5v3m0-3V2h3v3"),
        ("Git", "M8 1l7 7-7 7-7-7zM5 4l4 4v4M7 6l4 1"),
        ("GitHub Actions", "M2 5h4v4H2zM10 2h4v4h-4zM10 10h4v4h-4zM6 7h2V4h2M8 7v5h2"),
        ("Linux", "M4 13c-3-3 1-5 1-8a3 3 0 0 1 6 0c0 3 4 5 1 8zM6 6l2 2 2-2zM6 4h.1m4 0h.1"),
        ("VMware", "M2 2h8v8H2zM6 6h8v8H6z"),
    )),
)

SECURITY_ROWS = (
    ("AI Security & Red Teaming", (
        ("Garak", "M8 1l6 3v4q0 4-6 7-6-3-6-7V4zM5 8h6M8 5v6"),
        ("Promptfoo", "M2 3h12v8H8l-4 3v-3H2zM5 7l2 2 4-4"),
    )),
    ("Pentest & Network Recon", (
        ("Parrot OS", "M3 12l3-4V5q0-3 4-3l4 3-4 1v3l-3 2-4 3zM9 4h.1"),
        ("Nmap", "M8 1a7 7 0 1 0 .1 0M8 5a3 3 0 1 0 3 3M8 8l5-5"),
        ("BloodHound", "M5 6 2 3v7l3 3h6l3-3V3l-3 3zM6 8h.1m4 0h.1M7 11h2"),
        ("NetExec", "M2 2h12v8H2zM5 5l2 2-2 1m4 0h3M5 14h6m-3-4v4"),
        ("OSINT / CTF", "M1 8q7-8 14 0-7 8-14 0zM8 5v6M6 8h4"),
    )),
    ("Lab & Hardening", (
        ("VMware (Isolated Host-Only Labs)", "M1 1h14v14H1zM3 3h6v6H3zM7 7h6v6H7z"),
        ("Win32 Process Mitigations", "M8 1l6 3v5l-6 6-6-6V4zM5 8h6v4H5zM6 8V6h4v2"),
        ("Build Provenance / SHA256", "M3 1h7l3 3v11H3zM10 1v4h3M5 8h6m-6 3h6M7 7l-1 6m4-6-1 6"),
    )),
)

# Each card has one icon path, two copy lines, and a separate implementation note.
DOMAIN_CARDS = (
    ("RAG Architectures", "M2 7l10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5",
     ("Route chunks by metadata and", "assemble context with citations."),
     "FastAPI + async PostgreSQL pipelines"),
    ("Vector Search", "M5 5h14l-7 14z M3 5a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M17 5a2 2 0 1 0 4 0a2 2 0 1 0-4 0",
     ("Index dense embeddings. Combine", "lexical filters with semantic scores."),
     "low-latency multi-tenant retrieval"),
    ("Prompt Engineering", "M3 4h18v13H9l-5 4v-4H3z M7 8l3 3-3 3 M13 13h4",
     ("Set JSON constraints and guardrails.", "Budget context for local models."),
     "llama-server / LM Studio tuning"),
)


def profile_text(x, y, label, size, color, *, bold=False, mono=False):
    family = "Consolas, monospace" if mono else "Segoe UI, system-ui, sans-serif"
    weight = ' font-weight="700"' if bold else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}"'
            f'{weight} fill="{color}">{escape(label)}</text>')


def build_stack_grid(assets_dir, compact, *, security=False):
    width = 390 if compact else 980
    divider_x = 240
    start = 16 if compact else 256
    categories = SECURITY_ROWS if security else STACK_ROWS
    title = "Security & AI Red Teaming" if security else "Tech Stack & Core Architecture"
    rows = []
    y = 1
    for idx, (category, items) in enumerate(categories):
        content = [profile_text(16, y + (25 if compact else 32), category, 15, "#F2F4F8", bold=True)]
        x, top = start, y + (36 if compact else 12)
        for label, icon in items:
            chip = math.ceil(estimate_text_px(label, 14, True)) + 44
            if start + chip > width - 16:
                raise ValueError(f"{label} does not fit the {width}px stack grid")
            if x + chip > width - 16:
                x, top = start, top + 37
            content.append(
                f'<g><rect x="{x}" y="{top}" width="{chip}" height="30" rx="7" fill="#141A24" stroke="#283141"/>'
            )
            content.append(
                f'<path d="{icon}" transform="translate({x + 10} {top + 7})" fill="none" stroke="#9DA7B5" '
                f'stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>'
            )
            content.append(profile_text(x + 34, top + 20, label, 14, "#E6EDF3", mono=True) + "</g>")
            x += chip + 7
        bottom = top + 42
        if idx > 0:
            rows.append(f'<path d="M1 {y}h{width - 2}" stroke="#1E2530"/>')
        rows.extend(content)
        y = bottom
    if not compact:
        rows.append(f'<path d="M{divider_x} 1v{y - 1}" stroke="#1E2530"/>')
    body = "\n  ".join(rows)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{y + 1}" viewBox="0 0 {width} {y + 1}">
  <title>{escape(title)}</title>
  <rect x="1" y="1" width="{width - 2}" height="{y - 1}" rx="10" fill="#0B0E14" stroke="#283141"/>
  {body}
</svg>'''
    stem = "security-stack" if security else "stack"
    filename = f"{stem}{'-mobile' if compact else ''}.svg"
    save_svg(os.path.join(assets_dir, filename), svg, [(0, 0, width, y + 1)])


def build_stack_svgs(assets_dir):
    for compact in (False, True):
        for security in (False, True):
            build_stack_grid(assets_dir, compact, security=security)


def build_domain_cards(assets_dir, compact):
    card_width = 360 if compact else 288
    width, height = (360, 448) if compact else (880, 144)
    cards, boxes = [], []
    for i, (title, icon, lines, note) in enumerate(DOMAIN_CARDS):
        x, y = (0, i * 152) if compact else (i * 296, 0)
        cards.extend((
            f'<rect x="{x + 1}" y="{y + 1}" width="{card_width - 2}" height="142" rx="12" fill="#0B0E14" stroke="#283141"/>',
            f'<rect x="{x + 14}" y="{y + 13}" width="28" height="28" rx="7" fill="#141A24" stroke="#283141"/>',
            f'<path transform="translate({x + 19} {y + 18}) scale(0.75)" d="{icon}" fill="none" stroke="#9DA7B5" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>',
            profile_text(x + 52, y + 33, title, 17, "#F2F4F8", bold=True),
            profile_text(x + 16, y + 66, lines[0], 14, BODY_COLOR),
            profile_text(x + 16, y + 87, lines[1], 14, BODY_COLOR),
            f'<path d="M{x + 16} {y + 104}h{card_width - 32}" stroke="#1E2530"/>',
            profile_text(x + 16, y + 128, note, 13, "#8B949E"),
        ))
        boxes.append((x, y, x + card_width, y + 144))
    body = "\n  ".join(cards)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <title>Core architecture</title>
  {body}
</svg>'''
    filename = "domains-mobile.svg" if compact else "domains.svg"
    save_svg(os.path.join(assets_dir, filename), svg, boxes)


def build_divider_svg(assets_dir):
    """Build sleek monochrome sakura section divider SVG."""
    div_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 38" width="900" height="38" fill="none">
  <defs>
    <clipPath id="divClip">
      <rect x="0" y="0" width="900" height="38"/>
    </clipPath>
    <linearGradient id="divGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{CANVAS_BG}" stop-opacity="0"/>
      <stop offset="18%" stop-color="{BORDER_COLOR}" stop-opacity="0.8"/>
      <stop offset="40%" stop-color="{ACCENT_MID}" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="{ACCENT_PURE}" stop-opacity="0.72"/>
      <stop offset="60%" stop-color="{ACCENT_MID}" stop-opacity="0.55"/>
      <stop offset="82%" stop-color="{BORDER_COLOR}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="{CANVAS_BG}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="pulseBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{ACCENT_MID}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{BLOSSOM_PURE}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{ACCENT_MID}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .pulse {{ animation: sweep 5.2s ease-in-out infinite; }}
      @keyframes sweep {{
        0% {{ transform: translateX(-260px); opacity: 0.1; }}
        50% {{ transform: translateX(0px); opacity: 0.65; }}
        100% {{ transform: translateX(260px); opacity: 0.1; }}
      }}
    </style>
  </defs>
  <g clip-path="url(#divClip)">
    <rect x="24" y="18.2" width="852" height="1.2" rx="0.6" fill="url(#divGrad)"/>
    <rect class="pulse" x="350" y="18.0" width="200" height="1.6" rx="0.8" fill="url(#pulseBeam)"/>

    {svg_sakura_branch("M 378 23 C 412 17, 434 14, 456 19 C 480 24, 504 19, 526 13", 2.0)}
    {svg_sakura_branch("M 432 16 C 442 11, 449 9, 456 10", 1.2)}
    {svg_sakura_branch("M 468 20 C 478 25, 488 27, 498 26", 1.2)}

    {svg_sakura_blossom(450, 18.5, 9.8, rot_deg=12, accent=ACCENT_PURE, opacity=0.94)}
    {svg_sakura_blossom(422, 20.0, 6.8, rot_deg=-24, accent=ACCENT_BRIGHT, opacity=0.88)}
    {svg_sakura_blossom(478, 17.0, 7.2, rot_deg=34, accent=ACCENT_BRIGHT, opacity=0.88)}
    {svg_sakura_bud(394, 20.0, 5.2, rot_deg=-52, opacity=0.84)}
    {svg_sakura_bud(514, 14.0, 5.0, rot_deg=60, opacity=0.84)}

    {svg_sakura_petal(346, 13.0, 4.4, rot_deg=26, opacity=0.52)}
    {svg_sakura_petal(366, 26.0, 3.8, rot_deg=-35, opacity=0.45)}
    {svg_sakura_petal(542, 25.0, 4.4, rot_deg=-18, opacity=0.56)}
    {svg_sakura_petal(564, 12.0, 3.8, rot_deg=44, opacity=0.42)}
  </g>
</svg>'''
    save_svg(os.path.join(assets_dir, "divider.svg"), div_svg)


def build_repo_card_svg(
    assets_dir,
    filename,
    title,
    badge_text,
    badge_color,
    accent_bar,
    line1,
    line2,
    lang_label,
    lang_dot,
    right_meta,
    sakura_rot=15,
):
    """Build one 430x116 monochrome engineering project card with strict clipPath and text bounds check."""
    badge_w = 110
    badge_x = 410 - badge_w
    badge_cx = badge_x + badge_w * 0.5
    svg_text = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 430 116" width="430" height="116" fill="none">
  <defs>
    <linearGradient id="cardBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{BG_TOP}"/>
      <stop offset="100%" stop-color="{BG_BOT}"/>
    </linearGradient>
    <radialGradient id="sakuraShade" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{ACCENT_BRIGHT}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{ACCENT_BRIGHT}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="cardClip">
      <rect x="1" y="1" width="428" height="114" rx="11"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="428" height="114" rx="11" fill="url(#cardBg)" stroke="{BORDER_COLOR}" stroke-width="1.25"/>
  <g clip-path="url(#cardClip)">
    <rect x="1" y="18" width="2.5" height="80" rx="1.25" fill="{accent_bar}" fill-opacity="0.82"/>
    <circle cx="405" cy="96" r="24" fill="url(#sakuraShade)"/>

    <text x="20" y="29" fill="{TITLE_COLOR}" font-size="15" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">{title}</text>
    <rect x="{badge_x}" y="15" width="{badge_w}" height="20" rx="5" fill="{TRACK_BG}" stroke="{badge_color}" stroke-opacity="0.42" stroke-width="1"/>
    <text x="{badge_cx:.1f}" y="28.5" text-anchor="middle" fill="{badge_color}" font-size="12" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">{badge_text}</text>

    <text x="20" y="54" fill="{BODY_COLOR}" font-size="12" font-family="Segoe UI, system-ui, sans-serif">{line1}</text>
    <text x="20" y="73" fill="{META_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">{line2}</text>

    <circle cx="24" cy="96" r="3.8" fill="{lang_dot}" fill-opacity="0.90"/>
    <text x="34" y="100" fill="{BODY_COLOR}" font-size="12" font-weight="600" font-family="Segoe UI, system-ui, sans-serif">{lang_label}</text>
    <text x="378" y="100" text-anchor="end" fill="{META_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">{right_meta}</text>

    {svg_sakura_blossom(405, 96, 8.0, rot_deg=sakura_rot, accent=ACCENT_BRIGHT, opacity=0.92)}
    {svg_sakura_petal(386, 105, 4.0, rot_deg=-30, opacity=0.55)}
    {svg_sakura_petal(418, 78, 3.6, rot_deg=42, opacity=0.45)}
  </g>
</svg>'''
    save_svg(os.path.join(assets_dir, filename), svg_text, [(1, 1, 429, 115)])


def build_benchmarks_card_svg(assets_dir):
    """Build the 6th card (430x116) displaying reported project metrics in monochrome."""
    svg_text = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 430 116" width="430" height="116" fill="none">
  <defs>
    <linearGradient id="bmBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{BG_TOP}"/>
      <stop offset="100%" stop-color="{BG_BOT}"/>
    </linearGradient>
    <radialGradient id="bmShade" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{ACCENT_BRIGHT}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{ACCENT_BRIGHT}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="bmClip">
      <rect x="1" y="1" width="428" height="114" rx="11"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="428" height="114" rx="11" fill="url(#bmBg)" stroke="{BORDER_COLOR}" stroke-width="1.25"/>
  <g clip-path="url(#bmClip)">
    <rect x="1" y="18" width="2.5" height="80" rx="1.25" fill="{ACCENT_PURE}" fill-opacity="0.82"/>
    <circle cx="405" cy="96" r="24" fill="url(#bmShade)"/>

    <text x="20" y="29" fill="{TITLE_COLOR}" font-size="15" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">Reported Project Metrics</text>
    <rect x="334" y="15" width="76" height="20" rx="5" fill="{TRACK_BG}" stroke="{ACCENT_BRIGHT}" stroke-opacity="0.45" stroke-width="1"/>
    <circle cx="346" cy="25" r="2.3" fill="{ACCENT_PURE}"/>
    <text x="377" y="28.5" text-anchor="middle" fill="{TITLE_COLOR}" font-size="12" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">Notes</text>

    <text x="20" y="53" fill="{ACCENT_PURE}" font-size="12" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">ChGhost</text>
    <text x="136" y="53" fill="{BODY_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">{SHOWCASE['ChGhost']['tests']} · {SHOWCASE['ChGhost']['duration']}</text>

    <text x="20" y="73" fill="{ACCENT_BRIGHT}" font-size="12" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">batt-tray</text>
    <text x="136" y="73" fill="{BODY_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">Win x64 · {SHOWCASE['batt-tray']['binary']}</text>

    <text x="20" y="93" fill="{ACCENT_MID}" font-size="12" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">Neuro_Project</text>
    <text x="136" y="93" fill="{BODY_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">XGBoost · {SHOWCASE['Neuro_Project']['cv']}</text>

    {svg_sakura_blossom(405, 96, 8.0, rot_deg=-14, accent=ACCENT_BRIGHT, opacity=0.92)}
    {svg_sakura_petal(386, 105, 4.0, rot_deg=28, opacity=0.55)}
    {svg_sakura_petal(418, 78, 3.6, rot_deg=-38, opacity=0.45)}
  </g>
</svg>'''
    save_svg(os.path.join(assets_dir, "card-benchmarks.svg"), svg_text, [(1, 1, 429, 115)])


def build_telemetry_and_showcase(assets_dir, gql_json_path):
    """Build all monochrome telemetry, heatmap, showcase card, domain, and footer SVGs."""
    with open(gql_json_path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    u = data["data"]["user"]
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    total_contribs = cal["totalContributions"]
    total_commits = cc["totalCommitContributions"]

    # Count active public repositories (excluding empty legacy repos)
    nodes = [n for n in u["repositories"]["nodes"] if n.get("defaultBranchRef")]
    repo_count = len(nodes)

    repo_commits = {}
    lang_bytes = {}
    for n in nodes:
        c = n["defaultBranchRef"]["target"]["history"]["totalCount"]
        repo_commits[n["name"]] = c
        for e in n["languages"]["edges"]:
            ln = e["node"]["name"]
            lang_bytes[ln] = lang_bytes.get(ln, 0) + int(e["size"])

    all_cal_days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    active_days = [d for d in all_cal_days if d["contributionCount"] > 0]
    peak_day = max(all_cal_days, key=lambda d: d["contributionCount"])

    longest_streak = 0
    longest_range = ""
    cur_run = 0
    run_start = ""
    for d in all_cal_days:
        if d["contributionCount"] > 0:
            if cur_run == 0:
                run_start = d["date"]
            cur_run += 1
            if cur_run >= longest_streak:
                longest_streak = cur_run
                longest_range = f"{run_start[5:]} to {d['date'][5:]}"
        else:
            cur_run = 0

    curr_streak = 0
    for d in reversed(all_cal_days):
        if d["contributionCount"] > 0:
            curr_streak += 1
        elif curr_streak > 0:
            break

    first_month = datetime.strptime(active_days[0]["date"], "%Y-%m-%d").strftime("%b")
    last_dt = datetime.strptime(active_days[-1]["date"], "%Y-%m-%d")
    date_span = f"{first_month}–{last_dt.strftime('%b %Y')}"

    projects = []
    for name, color in zip(SHOWCASE, (ACCENT_PURE, ACCENT_BRIGHT, BODY_COLOR, ACCENT_MID, "#6E7681"), strict=True):
        metrics = SHOWCASE[name]
        title = f"{name} {metrics['version']}" if "version" in metrics else name
        label = metrics.get("binary", metrics["tests"])
        projects.append((title, label, repo_commits[name], color))
    max_c = max(p[2] for p in projects)

    bars_svg = []
    y_start = 84
    row_h = 28
    bar_x = 228
    bar_max_w = 152
    for i, (name, stack, cnt, col) in enumerate(projects):
        ry = y_start + i * row_h
        bw = max(14, (cnt / max_c) * bar_max_w)
        bars_svg.append(
            f'<text x="20" y="{ry}" fill="{TITLE_COLOR}" font-size="12" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">{name}</text>'
            f'<text x="20" y="{ry + 13}" fill="{META_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">{stack}</text>'
            f'<rect x="{bar_x}" y="{ry - 7}" width="{bar_max_w}" height="8.5" rx="4.25" fill="{TRACK_BG}"/>'
            f'<rect x="{bar_x}" y="{ry - 7}" width="{bw:.1f}" height="8.5" rx="4.25" fill="{col}" fill-opacity="0.90"/>'
            f'<text x="420" y="{ry}" text-anchor="end" fill="{TITLE_COLOR}" font-size="12" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">{cnt}c</text>'
        )

    repo_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 232" width="440" height="232" fill="none">
  <defs>
    <linearGradient id="rtBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{BG_TOP}"/>
      <stop offset="100%" stop-color="{BG_BOT}"/>
    </linearGradient>
    <linearGradient id="rtTrim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{BORDER_COLOR}" stop-opacity="0.8"/>
      <stop offset="50%" stop-color="{ACCENT_BRIGHT}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{BORDER_COLOR}" stop-opacity="0.8"/>
    </linearGradient>
    <clipPath id="rtClip">
      <rect x="1" y="1" width="438" height="230" rx="12"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="438" height="230" rx="12" fill="url(#rtBg)" stroke="{BORDER_COLOR}" stroke-width="1.25"/>
  <g clip-path="url(#rtClip)">
    <rect x="18" y="1" width="404" height="2" rx="1" fill="url(#rtTrim)"/>
    <text x="20" y="27" fill="{TITLE_COLOR}" font-size="15" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">REPOSITORY COMMITS</text>
    <text x="420" y="27" text-anchor="end" fill="{META_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">Snapshot</text>

    <rect x="20" y="38" width="94" height="24" rx="6" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="67" y="54" text-anchor="middle" fill="{BODY_COLOR}" font-size="12" font-weight="700" font-family="JetBrains Mono, Consolas, monospace"><tspan fill="{ACCENT_PURE}">{total_contribs}</tspan> contrib.</text>

    <rect x="122" y="38" width="94" height="24" rx="6" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="169" y="54" text-anchor="middle" fill="{BODY_COLOR}" font-size="12" font-weight="700" font-family="JetBrains Mono, Consolas, monospace"><tspan fill="{ACCENT_PURE}">{total_commits}</tspan> Commits</text>

    <rect x="224" y="38" width="94" height="24" rx="6" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="271" y="54" text-anchor="middle" fill="{BODY_COLOR}" font-size="12" font-weight="700" font-family="JetBrains Mono, Consolas, monospace"><tspan fill="{ACCENT_BRIGHT}">{repo_count}</tspan> Repos</text>

    <rect x="326" y="38" width="94" height="24" rx="6" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="373" y="54" text-anchor="middle" fill="{BODY_COLOR}" font-size="12" font-weight="700" font-family="JetBrains Mono, Consolas, monospace"><tspan fill="{ACCENT_BRIGHT}">{peak_day["contributionCount"]}/d</tspan> Peak</text>

    {"".join(bars_svg)}

    {svg_sakura_petal(398, 219, 4.0, rot_deg=24, opacity=0.52)}
    {svg_sakura_petal(416, 214, 4.6, rot_deg=-18, opacity=0.65)}
    {svg_sakura_petal(378, 221, 3.4, rot_deg=48, opacity=0.38)}
  </g>
</svg>'''
    save_svg(os.path.join(assets_dir, "repo-telemetry.svg"), repo_svg, [(1, 1, 439, 231)])

    tot_b = sum(lang_bytes.values()) or 1
    major = [
        ("C#", lang_bytes.get("C#", 0), ACCENT_PURE),
        ("Python", lang_bytes.get("Python", 0), ACCENT_BRIGHT),
        ("Rust", lang_bytes.get("Rust", 0), ACCENT_MID),
        ("C++", lang_bytes.get("C++", 0), "#5A6370"),
    ]
    other_b = tot_b - sum(x[1] for x in major)
    major.append(("Other", other_b, "#323945"))

    ribbon_w = 400.0
    rx_cur = 20.0
    ribbon_rects = []
    legend_items = []
    for i, (lname, lbytes, col) in enumerate(major):
        pct = (lbytes * 100.0) / tot_b
        seg_w = max(4.0, (lbytes / tot_b) * ribbon_w)
        if i == len(major) - 1:
            seg_w = (20.0 + ribbon_w) - rx_cur
        ribbon_rects.append(f'<rect x="{rx_cur:.1f}" y="42" width="{seg_w:.1f}" height="9" fill="{col}"/>')
        rx_cur += seg_w

        col_idx = i % 2
        row_idx = i // 2
        lx = 20 + col_idx * 204
        ly = 74 + row_idx * 21
        legend_items.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.0" fill="{col}"/>'
            f'<text x="{lx + 15}" y="{ly}" fill="{BODY_COLOR}" font-size="12" font-weight="600" font-family="Segoe UI, system-ui, sans-serif">{lname}</text>'
            f'<text x="{lx + 194}" y="{ly}" text-anchor="end" fill="{TITLE_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">{pct:.1f}%</text>'
        )

    lang_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 232" width="440" height="232" fill="none">
  <defs>
    <linearGradient id="lsBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{BG_TOP}"/>
      <stop offset="100%" stop-color="{BG_BOT}"/>
    </linearGradient>
    <clipPath id="lsClip">
      <rect x="1" y="1" width="438" height="230" rx="12"/>
    </clipPath>
    <clipPath id="ribClip">
      <rect x="20" y="42" width="400" height="9" rx="4.5"/>
    </clipPath>
    <linearGradient id="lsTrim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{BORDER_COLOR}" stop-opacity="0.8"/>
      <stop offset="50%" stop-color="{ACCENT_BRIGHT}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{BORDER_COLOR}" stop-opacity="0.8"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="438" height="230" rx="12" fill="url(#lsBg)" stroke="{BORDER_COLOR}" stroke-width="1.25"/>
  <g clip-path="url(#lsClip)">
    <rect x="18" y="1" width="404" height="2" rx="1" fill="url(#lsTrim)"/>

    <text x="20" y="27" fill="{TITLE_COLOR}" font-size="15" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">LANGUAGES &amp; STREAKS</text>
    <text x="420" y="27" text-anchor="end" fill="{META_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">{date_span}</text>

    <g clip-path="url(#ribClip)">
      {"".join(ribbon_rects)}
    </g>
    {"".join(legend_items)}

    {svg_sakura_blossom(406, 121, 7.0, rot_deg=20, accent=ACCENT_BRIGHT, opacity=0.90)}
    {svg_sakura_petal(384, 127, 3.8, rot_deg=-35, opacity=0.55)}

    <line x1="20" y1="142" x2="420" y2="142" stroke="{DIVIDER_LINE}" stroke-width="1"/>

    <rect x="20" y="154" width="126" height="62" rx="8" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="83" y="177" text-anchor="middle" fill="{ACCENT_PURE}" font-size="17" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">{total_contribs}</text>
    <text x="83" y="194" text-anchor="middle" fill="{TITLE_COLOR}" font-size="12" font-weight="600" font-family="Segoe UI, system-ui, sans-serif">Contributions</text>
    <text x="83" y="207" text-anchor="middle" fill="{META_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">{len(active_days)} active days</text>

    <rect x="157" y="154" width="126" height="62" rx="8" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="220" y="177" text-anchor="middle" fill="{ACCENT_BRIGHT}" font-size="17" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">{curr_streak}d / {longest_streak}d</text>
    <text x="220" y="194" text-anchor="middle" fill="{TITLE_COLOR}" font-size="12" font-weight="600" font-family="Segoe UI, system-ui, sans-serif">Latest / longest</text>
    <text x="220" y="207" text-anchor="middle" fill="{META_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">{longest_range}</text>

    <rect x="294" y="154" width="126" height="62" rx="8" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="357" y="177" text-anchor="middle" fill="{ACCENT_PURE}" font-size="17" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">{peak_day['contributionCount']}</text>
    <text x="357" y="194" text-anchor="middle" fill="{TITLE_COLOR}" font-size="12" font-weight="600" font-family="Segoe UI, system-ui, sans-serif">Peak day</text>
    <text x="357" y="207" text-anchor="middle" fill="{META_COLOR}" font-size="12" font-family="JetBrains Mono, Consolas, monospace">{peak_day['date']}</text>
  </g>
</svg>'''
    save_svg(os.path.join(assets_dir, "lang-streak.svg"), lang_svg, [(1, 1, 439, 231)])

    weeks = cal["weeks"]
    active_weeks = []
    started = False
    for w in weeks:
        days = w["contributionDays"]
        if any(d["date"] >= "2026-07-12" for d in days):
            started = True
        if started:
            active_weeks.append(w)

    weekly_vals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in active_weeks]
    max_w = max(weekly_vals) if weekly_vals else 1
    n_w = len(active_weeks)
    W, H = 880, 318
    cx0, cx1, cy0, cy1 = 56, 842, 62, 152
    step_x = (cx1 - cx0) / max(1, n_w - 1)
    pts = [(cx0 + i * step_x, cy1 - (val / max(1, max_w)) * (cy1 - cy0), val) for i, val in enumerate(weekly_vals)]

    path_d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        x0, y0 = pts[i][0], pts[i][1]
        x1, y1 = pts[i + 1][0], pts[i + 1][1]
        mid = (x0 + x1) * 0.5
        path_d += f" C {mid:.1f} {y0:.1f}, {mid:.1f} {y1:.1f}, {x1:.1f} {y1:.1f}"
    area_d = path_d + f" L {pts[-1][0]:.1f} {cy1:.1f} L {pts[0][0]:.1f} {cy1:.1f} Z"

    grid_lines = []
    for frac in (0.0, 0.5, 1.0):
        gy = cy1 - frac * (cy1 - cy0)
        lv = int(round(frac * max_w))
        grid_lines.append(
            f'<line x1="{cx0}" y1="{gy:.1f}" x2="{cx1}" y2="{gy:.1f}" stroke="{DIVIDER_LINE}" stroke-dasharray="3 4" stroke-width="1"/>'
            f'<text x="{cx0 - 10}" y="{gy + 4:.1f}" text-anchor="end" fill="{META_COLOR}" font-size="10" font-family="JetBrains Mono, Consolas, monospace">{lv}</text>'
        )

    nodes_svg = []
    for i, (px, py, val) in enumerate(pts):
        if val > 0:
            col = ACCENT_PURE if val >= 30 else (ACCENT_BRIGHT if val >= 15 else ACCENT_MID)
            r = 4.0 if val >= 15 else 2.8
            cls = ' class="pulse-node"' if i == len(pts) - 1 or val == max_w else ""
            nodes_svg.append(f'<circle{cls} cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{col}" stroke="{BG_TOP}" stroke-width="1.4"/>')
            if val == max_w or (val >= 20 and i < len(pts) - 1):
                nodes_svg.append(f'<text x="{px:.1f}" y="{py - 9:.1f}" text-anchor="middle" fill="{TITLE_COLOR}" font-size="9.8" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">{val}/wk</text>')

    cell, hm_x0, hm_y0 = 12, 56, 192
    step_cell = (cx1 - hm_x0 - cell) / max(1, n_w - 1)

    def heat_color(cnt):
        if cnt == 0:
            return TRACK_BG
        if cnt <= 2:
            return "#30363D"
        if cnt <= 6:
            return "#6E7681"
        if cnt <= 14:
            return BODY_COLOR
        return ACCENT_PURE

    cells_svg, month_svg = [], []
    seen_m = set()
    for wi, w in enumerate(active_weeks):
        hx = hm_x0 + wi * step_cell
        mk = datetime.strptime(w["contributionDays"][0]["date"], "%Y-%m-%d").strftime("%b")
        if mk not in seen_m:
            seen_m.add(mk)
            month_svg.append(f'<text x="{hx:.1f}" y="{hm_y0 - 8}" fill="{BODY_COLOR}" font-size="10.2" font-weight="600" font-family="JetBrains Mono, Consolas, monospace">{mk}</text>')
        for d in w["contributionDays"]:
            hy = hm_y0 + d["weekday"] * (cell + 2)
            col = heat_color(d["contributionCount"])
            st = f' stroke="{ACCENT_BRIGHT}" stroke-width="0.9"' if d["date"] == peak_day["date"] else ""
            cells_svg.append(f'<rect x="{hx:.1f}" y="{hy}" width="{cell}" height="{cell}" rx="3" fill="{col}"{st}><title>{d["date"]}: {d["contributionCount"]} contributions</title></rect>')

    wd_svg = [
        f'<text x="{hm_x0 - 10}" y="{hm_y0 + wd * (cell + 2) + 9}" text-anchor="end" fill="{META_COLOR}" font-size="9.5" font-family="JetBrains Mono, Consolas, monospace">{lbl}</text>'
        for wd, lbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]
    ]

    act_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" fill="none">
  <defs>
    <linearGradient id="agBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{BG_TOP}"/>
      <stop offset="100%" stop-color="{BG_BOT}"/>
    </linearGradient>
    <clipPath id="agClip">
      <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/>
    </clipPath>
    <linearGradient id="topTrim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{BORDER_COLOR}" stop-opacity="0.8"/>
      <stop offset="50%" stop-color="{ACCENT_PURE}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="{BORDER_COLOR}" stop-opacity="0.8"/>
    </linearGradient>
    <linearGradient id="waveStroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{ACCENT_MID}"/>
      <stop offset="50%" stop-color="{ACCENT_BRIGHT}"/>
      <stop offset="100%" stop-color="{ACCENT_PURE}"/>
    </linearGradient>
    <linearGradient id="waveFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{ACCENT_PURE}" stop-opacity="0.16"/>
      <stop offset="65%" stop-color="{ACCENT_BRIGHT}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{BG_TOP}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .pulse-node {{ animation: ping 2.6s ease-in-out infinite; }}
      @keyframes ping {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.55; }} }}
    </style>
  </defs>

  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="url(#agBg)" stroke="{BORDER_COLOR}" stroke-width="1.25"/>
  <g clip-path="url(#agClip)">
    <rect x="20" y="1" width="{W - 40}" height="2" rx="1" fill="url(#topTrim)"/>

    <circle cx="30" cy="28" r="4.0" fill="{ACCENT_PURE}" class="pulse-node"/>
    <text x="44" y="33" fill="{TITLE_COLOR}" font-size="13.8" font-weight="700" font-family="Segoe UI, system-ui, -apple-system, sans-serif">CONTRIBUTION PULSE &amp; ACTIVITY HEATMAP</text>
    <text x="854" y="33" text-anchor="end" fill="{BODY_COLOR}" font-size="10.8" font-family="JetBrains Mono, Consolas, monospace">{total_contribs} contributions · {total_commits} commits · {len(active_days)} active days ({date_span})</text>

    {"".join(grid_lines)}
    <path d="{area_d}" fill="url(#waveFill)"/>
    <path d="{path_d}" stroke="url(#waveStroke)" stroke-width="2.1" stroke-linecap="round"/>
    {"".join(nodes_svg)}

    <line x1="28" y1="170" x2="852" y2="170" stroke="{DIVIDER_LINE}" stroke-width="1"/>
    {"".join(month_svg)}
    {"".join(wd_svg)}
    {"".join(cells_svg)}

    {svg_sakura_branch("M 14 316 C 48 308, 76 303, 114 306 C 138 308, 160 302, 180 296", 1.8)}
    {svg_sakura_blossom(56, 304, 7.0, rot_deg=14, accent=ACCENT_PURE, opacity=0.92)}
    {svg_sakura_blossom(118, 304, 6.0, rot_deg=-22, accent=ACCENT_BRIGHT, opacity=0.88)}
    {svg_sakura_petal(152, 302, 4.0, rot_deg=36, opacity=0.62)}
    {svg_sakura_petal(188, 305, 3.6, rot_deg=-40, opacity=0.48)}

    <g transform="translate(652, 296)">
      <text x="0" y="9" fill="{META_COLOR}" font-size="9.5" font-family="JetBrains Mono, Consolas, monospace">Less</text>
      <rect x="30" y="0" width="10" height="10" rx="2.5" fill="{TRACK_BG}"/>
      <rect x="44" y="0" width="10" height="10" rx="2.5" fill="#30363D"/>
      <rect x="58" y="0" width="10" height="10" rx="2.5" fill="#6E7681"/>
      <rect x="72" y="0" width="10" height="10" rx="2.5" fill="{BODY_COLOR}"/>
      <rect x="86" y="0" width="10" height="10" rx="2.5" fill="{ACCENT_PURE}"/>
      <text x="102" y="9" fill="{META_COLOR}" font-size="9.5" font-family="JetBrains Mono, Consolas, monospace">More (peak {peak_day["contributionCount"]}/d)</text>
    </g>
  </g>
</svg>'''
    save_svg(os.path.join(assets_dir, "activity-graph.svg"), act_svg, [(1, 1, W - 1, H - 1)])

    # 6 uniform 430x116 monochrome cards for the 3x2 grid
    build_repo_card_svg(
        assets_dir,
        "card-batt-tray.svg",
        title=f"batt-tray {SHOWCASE['batt-tray']['version']}",
        badge_text="Win / Linux",
        badge_color=TITLE_COLOR,
        accent_bar=ACCENT_PURE,
        line1="Tray battery monitor with streaming JSON output",
        line2=SHOWCASE["batt-tray"]["tests"],
        lang_label="Rust / C++17",
        lang_dot=ACCENT_BRIGHT,
        right_meta="SHA-256 verified · MIT",
        sakura_rot=14,
    )
    build_repo_card_svg(
        assets_dir,
        "card-chghost.svg",
        title=f"ChGhost {SHOWCASE['ChGhost']['version']}",
        badge_text="ONNX / UCI",
        badge_color=TITLE_COLOR,
        accent_bar=ACCENT_BRIGHT,
        line1="Chess vision with a click-through WPF overlay",
        line2=f"Stockfish analysis · {SHOWCASE['ChGhost']['tests']}",
        lang_label="C# / Python",
        lang_dot=ACCENT_PURE,
        right_meta="Desktop Trainer",
        sakura_rot=-20,
    )
    build_repo_card_svg(
        assets_dir,
        "card-campusmind.svg",
        title="campusmind",
        badge_text="Study search",
        badge_color=TITLE_COLOR,
        accent_bar=BODY_COLOR,
        line1="Index Telegram chats in PostgreSQL",
        line2=f"Offline search CLI · {SHOWCASE['campusmind']['tests']}",
        lang_label="Python / React",
        lang_dot=ACCENT_BRIGHT,
        right_meta="tg-study-rag · MIT",
        sakura_rot=28,
    )
    build_repo_card_svg(
        assets_dir,
        "card-neuro.svg",
        title="Neuro_Project",
        badge_text="EEG",
        badge_color=TITLE_COLOR,
        accent_bar=ACCENT_PURE,
        line1="Explore EEG rhythms in a Streamlit sandbox",
        line2=f"XGBoost {SHOWCASE['Neuro_Project']['cv']} · {SHOWCASE['Neuro_Project']['tests']}",
        lang_label="Python / FastAPI",
        lang_dot=ACCENT_MID,
        right_meta="Research · MIT",
        sakura_rot=-12,
    )
    financial = SHOWCASE["financial_exchange"]
    build_repo_card_svg(
        assets_dir,
        "card-financial.svg",
        title="financial_exchange",
        badge_text="Optimizer",
        badge_color=TITLE_COLOR,
        accent_bar=ACCENT_BRIGHT,
        line1="Efficient frontier · Offline pytest",
        line2=f"{financial['tests']} passed in {financial['duration']}",
        lang_label="Python / C++17",
        lang_dot=ACCENT_MID,
        right_meta=financial["smoke"],
        sakura_rot=18,
    )
    build_benchmarks_card_svg(assets_dir)

    build_stack_svgs(assets_dir)
    for compact in (False, True):
        build_domain_cards(assets_dir, compact)

    footer_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 120" width="900" height="120" fill="none">
  <defs>
    <linearGradient id="fBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{BG_TOP}"/>
      <stop offset="100%" stop-color="{BG_BOT}"/>
    </linearGradient>
    <clipPath id="fClip">
      <rect x="1" y="1" width="898" height="118" rx="14"/>
    </clipPath>
    <linearGradient id="wave1" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{ACCENT_MID}" stop-opacity="0.14"/>
      <stop offset="35%" stop-color="{ACCENT_BRIGHT}" stop-opacity="0.52"/>
      <stop offset="65%" stop-color="{ACCENT_PURE}" stop-opacity="0.62"/>
      <stop offset="100%" stop-color="{ACCENT_MID}" stop-opacity="0.16"/>
    </linearGradient>
    <linearGradient id="wave2" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{ACCENT_DIM}" stop-opacity="0.18"/>
      <stop offset="50%" stop-color="{ACCENT_BRIGHT}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{ACCENT_DIM}" stop-opacity="0.18"/>
    </linearGradient>
    <pattern id="halftone" width="14" height="14" patternUnits="userSpaceOnUse">
      <circle cx="7" cy="7" r="0.85" fill="{ACCENT_BRIGHT}" fill-opacity="0.06"/>
    </pattern>
  </defs>

  <rect x="1" y="1" width="898" height="118" rx="14" fill="url(#fBg)" stroke="{BORDER_COLOR}" stroke-width="1.25"/>
  <g clip-path="url(#fClip)">
    <rect x="1" y="1" width="898" height="118" rx="14" fill="url(#halftone)"/>

    <path d="M 10 98 C 180 82, 320 110, 460 95 C 600 80, 730 108, 890 90" stroke="url(#wave1)" stroke-width="1.6">
      <animate attributeName="d" dur="6s" repeatCount="indefinite"
        values="M 10 98 C 180 82, 320 110, 460 95 C 600 80, 730 108, 890 90;
                M 10 91 C 180 109, 320 83, 460 98 C 600 109, 730 82, 890 99;
                M 10 101 C 180 108, 320 82, 460 94 C 600 110, 730 84, 890 97;
                M 10 98 C 180 82, 320 110, 460 95 C 600 80, 730 108, 890 90" />
    </path>
    <path d="M 10 104 C 210 111, 340 85, 500 100 C 660 113, 760 87, 890 99" stroke="url(#wave2)" stroke-width="1.3">
      <animate attributeName="d" dur="8s" repeatCount="indefinite"
        values="M 10 104 C 210 111, 340 85, 500 100 C 660 113, 760 87, 890 99;
                M 10 94 C 210 86, 340 111, 500 95 C 660 86, 760 112, 890 93;
                M 10 104 C 210 111, 340 85, 500 100 C 660 113, 760 87, 890 99" />
    </path>

    {svg_sakura_branch("M -4 34 C 34 30, 68 20, 108 8", 2.2)}
    {svg_sakura_branch("M 42 26 C 64 38, 86 44, 106 46", 1.4)}
    {svg_sakura_blossom(46, 26, 10.2, rot_deg=18, accent=ACCENT_PURE, opacity=0.92)}
    {svg_sakura_blossom(88, 16, 7.2, rot_deg=-22, accent=ACCENT_BRIGHT, opacity=0.88)}
    {svg_sakura_bud(116, 44, 5.0, rot_deg=72, opacity=0.84)}
    {svg_sakura_petal(144, 30, 4.4, rot_deg=34, opacity=0.62)}

    {svg_sakura_branch("M 904 34 C 866 30, 832 20, 792 8", 2.2)}
    {svg_sakura_branch("M 858 26 C 836 38, 814 44, 794 46", 1.4)}
    {svg_sakura_blossom(854, 26, 10.2, rot_deg=-18, accent=ACCENT_PURE, opacity=0.92)}
    {svg_sakura_blossom(812, 16, 7.2, rot_deg=22, accent=ACCENT_BRIGHT, opacity=0.88)}
    {svg_sakura_bud(784, 44, 5.0, rot_deg=-72, opacity=0.84)}
    {svg_sakura_petal(756, 30, 4.4, rot_deg=-34, opacity=0.62)}

    <text x="450" y="42" text-anchor="middle" fill="{BODY_COLOR}" font-size="14.2" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">
      Built with <tspan fill="{ACCENT_PURE}">Python</tspan> · <tspan fill="{ACCENT_PURE}">C#</tspan> · <tspan fill="{ACCENT_BRIGHT}">Rust</tspan> · <tspan fill="{ACCENT_BRIGHT}">C++</tspan>
    </text>
    <text x="450" y="65" text-anchor="middle" fill="{META_COLOR}" font-size="11.0" font-family="JetBrains Mono, Consolas, monospace">
      Saint Petersburg · ITMO University · AI Systems, Backend Architecture &amp; Systems Tooling
    </text>
  </g>
</svg>'''
    save_svg(os.path.join(assets_dir, "footer.svg"), footer_svg, [(1, 1, 899, 119)])


def main():
    parser = argparse.ArgumentParser(
        description="Deterministically build Radim (fawk-qp) monochrome Obsidian x Real Sakura x Echidna x Naga assets."
    )
    parser.add_argument("--assets-dir", default=DEFAULT_ASSETS_DIR, help="Output assets directory.")
    parser.add_argument("--tree-art", default=None, help="Real blooming cherry tree photograph path.")
    parser.add_argument("--echidna-art", default=None, help="Echidna source artwork path for --echidna-only.")
    parser.add_argument(
        "--echidna-accent",
        choices=("none", "crimson"),
        default="none",
        help="Accent for --echidna-only: pure monochrome (none, default) or muted #8F2432 crimson.",
    )
    parser.add_argument("--naga-source", default=None, help="Optional Naga source artwork path.")
    parser.add_argument(
        "--naga-mode",
        choices=("mono", "color"),
        default="mono",
        help="Render bottom Naga banner in unified obsidian monochrome (default) or original neon color.",
    )
    parser.add_argument("--gql-json", default=DEFAULT_GQL_JSON, help="Path to GraphQL telemetry JSON snapshot.")
    parser.add_argument("--refresh-gql", action="store_true", help="Refresh GraphQL telemetry via gh CLI before building.")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--banners-only", action="store_true", help="Rebuild the hero and Naga PNG banners without touching SVGs.")
    modes.add_argument("--echidna-only", action="store_true", help="Render echidna-preview.png without touching the animated profile banner.")
    modes.add_argument("--stack-only", action="store_true", help="Rebuild only the desktop and mobile stack SVGs.")
    args = parser.parse_args()

    os.makedirs(args.assets_dir, exist_ok=True)
    if args.stack_only:
        build_stack_svgs(args.assets_dir)
        for compact in (False, True):
            build_domain_cards(args.assets_dir, compact)
        return
    if args.echidna_only:
        build_echidna_banner(
            args.assets_dir,
            echidna_art_path=args.echidna_art,
            echidna_accent=args.echidna_accent,
        )
        return

    if args.refresh_gql and not args.banners_only:
        refresh_gql_snapshot(args.gql_json)

    build_hero_tree_banner(args.assets_dir, tree_art_path=args.tree_art)
    # The profile's echidna_banner.webp is supplied separately and is never generated here.
    build_naga_footer_banner(args.assets_dir, naga_mode=args.naga_mode, naga_source=args.naga_source, tree_art_path=args.tree_art)
    if not args.banners_only:
        build_divider_svg(args.assets_dir)
        build_telemetry_and_showcase(args.assets_dir, args.gql_json)


if __name__ == "__main__":
    main()
