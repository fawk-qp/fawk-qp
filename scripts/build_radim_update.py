import argparse
import glob
import json
import math
import os
import subprocess
from datetime import datetime
from xml.etree import ElementTree as ET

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

FONT_BOLD = [
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\calibrib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
]
FONT_REG = [
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\calibri.ttf",
    r"C:\Windows\Fonts\arial.ttf",
]
FONT_MONO = [
    r"C:\Windows\Fonts\consolab.ttf",
    r"C:\Windows\Fonts\lucon.ttf",
    r"C:\Windows\Fonts\courbd.ttf",
]


def pick_font(candidates, size):
    """Load the first available TrueType font at the requested size."""
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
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
        for ext in ("png", "jpg", "jpeg", "webp"):
            candidate = os.path.join(sdir, f"echidna-source.{ext}")
            if os.path.exists(candidate):
                return candidate
        matches = sorted(glob.glob(os.path.join(sdir, "echidna-source.*")))
        if matches:
            return matches[0]
    raise FileNotFoundError("No authentic Echidna source found (expected assets/sources/echidna-source.*).")


def resolve_echidna_matte(assets_dir):
    """Locate pre-extracted anime foreground alpha matte for Echidna in assets/sources/ or assets/."""
    for sdir in (os.path.join(assets_dir, "sources"), assets_dir):
        candidate = os.path.join(sdir, "echidna-matte.png")
        if os.path.exists(candidate):
            return candidate
    raise FileNotFoundError("No Echidna alpha matte found (expected assets/sources/echidna-matte.png).")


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


def grade_anime_echidna_mono(img: Image.Image, edge_vignette: bool = False) -> Image.Image:
    """Highlight-preserving cool obsidian monochrome grading tuned for pale anime skin & lineart."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0

    # Cool-balanced anime luminance preserves pink lips/blush shading and blue-white hair strands.
    lum = 0.20 * arr[..., 0] + 0.58 * arr[..., 1] + 0.22 * arr[..., 2]

    # Tame strongly blue background forest light shafts without touching neutral skin or white hair.
    blue_excess = np.clip((arr[..., 2] - arr[..., 0]) - 0.040, 0.0, 1.0)
    lum = np.clip(lum - 0.72 * blue_excess, 0.0, 1.0)

    # Thresholded micro-lineart crispness avoids wide halos and keeps flat cel skin smooth.
    blur_img = Image.fromarray(np.clip(lum * 255.0, 0, 255).astype(np.uint8), mode="L").filter(
        ImageFilter.GaussianBlur(radius=0.85)
    )
    blur_fine = np.asarray(blur_img, dtype=np.float32) / 255.0
    fine_diff = lum - blur_fine
    gate = smoothstep(0.007, 0.022, np.abs(fine_diff))
    line_enh = np.where(fine_diff < 0.0, 0.75 * fine_diff, 0.22 * fine_diff) * gate
    lum_crisp = np.clip(lum + line_enh, 0.0, 1.0)

    # Highlight-preserving tone curve: anchors shadows to #0D1117 while spreading skin & hair stops.
    black_pt = 0.095
    x = np.clip((lum_crisp - black_pt) / (1.0 - black_pt), 0.0, 1.0)
    ctrl_x = np.array([0.0, 0.09, 0.24, 0.44, 0.65, 0.79, 0.89, 0.945, 0.98, 1.0], dtype=np.float32)
    ctrl_y = np.array([0.0, 0.022, 0.095, 0.23, 0.43, 0.60, 0.765, 0.87, 0.945, 0.99], dtype=np.float32)
    toned = np.interp(x, ctrl_x, ctrl_y)

    h, w = toned.shape
    if edge_vignette:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        edge_x = smoothstep(0.0, w * 0.085, xx) * smoothstep(float(w), float(w) - w * 0.085, xx)
        edge_y = smoothstep(0.0, h * 0.070, yy) * smoothstep(float(h), float(h) - h * 0.070, yy)
        toned = toned * (0.76 + 0.24 * edge_x * edge_y)

    # Unified GitHub Obsidian Monochrome stops (#0D1117 -> #161B22 -> #7A8291 -> #B4BCC8 -> #F2F4F8).
    stops_t = np.array([0.0, 0.05, 0.48, 0.73, 1.0], dtype=np.float32)
    stops_r = np.array([13.0, 22.0, 122.0, 180.0, 242.0], dtype=np.float32)
    stops_g = np.array([17.0, 27.0, 130.0, 188.0, 244.0], dtype=np.float32)
    stops_b = np.array([23.0, 34.0, 145.0, 200.0, 248.0], dtype=np.float32)

    out = np.empty((h, w, 3), dtype=np.float32)
    out[..., 0] = np.interp(toned, stops_t, stops_r)
    out[..., 1] = np.interp(toned, stops_t, stops_g)
    out[..., 2] = np.interp(toned, stops_t, stops_b)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")


def extend_interior_rgb(rgb: np.ndarray, alpha: np.ndarray, solid_thresh: float = 0.94, iters: int = 6) -> np.ndarray:
    """Extend clean interior foreground RGB across silhouette edges so outer background glow never causes haloing."""
    solid_u8 = np.where(alpha > solid_thresh, 255, 0).astype(np.uint8)
    eroded = np.asarray(Image.fromarray(solid_u8, "L").filter(ImageFilter.MinFilter(3)), dtype=np.uint8) > 128
    valid = eroded.copy()
    ext = rgb.copy()
    for _ in range(iters):
        need = ~valid
        if not np.any(need):
            break
        acc = np.zeros_like(ext)
        cnt = np.zeros(valid.shape, dtype=np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            sv = np.roll(valid, shift=(dy, dx), axis=(0, 1))
            sc = np.roll(ext, shift=(dy, dx), axis=(0, 1))
            if dy == 1:
                sv[0, :] = False
            elif dy == -1:
                sv[-1, :] = False
            if dx == 1:
                sv[:, 0] = False
            elif dx == -1:
                sv[:, -1] = False
            w = 1.0 if (dy == 0 or dx == 0) else 0.707
            m = sv & need
            acc += np.where(m[..., None], sc * w, 0.0)
            cnt += np.where(m, w, 0.0)
        filled = cnt > 0
        ext = np.where(filled[..., None], acc / np.maximum(1e-5, cnt)[..., None], ext)
        valid = valid | filled
    return ext


def extract_echidna_cutout(ech_path: str, matte_path: str) -> Image.Image:
    """Extract highlight-protected monochrome 1:1 Echidna cutout from source frame + crisp foreground matte."""
    raw_ech = Image.open(ech_path).convert("RGB")
    rw, rh = raw_ech.size
    crop_box = (
        int(round(rw * (600.0 / 1920.0))),
        int(round(rh * (165.0 / 1080.0))),
        int(round(rw * (1315.0 / 1920.0))),
        int(round(rh * (1080.0 / 1080.0))),
    )
    ech_crop = raw_ech.crop(crop_box)
    matte = Image.open(matte_path).convert("L")
    if matte.size != ech_crop.size:
        matte = matte.resize(ech_crop.size, Image.Resampling.LANCZOS)

    rgb = np.asarray(ech_crop, dtype=np.float32) / 255.0
    alpha = np.asarray(matte, dtype=np.float32) / 255.0
    rgb_clean = extend_interior_rgb(rgb, alpha, solid_thresh=0.94, iters=6)
    rgb_clean_im = Image.fromarray(np.clip(rgb_clean * 255.0, 0, 255).astype(np.uint8), mode="RGB")

    mono_rgb = grade_anime_echidna_mono(rgb_clean_im, edge_vignette=False).convert("RGBA")
    mono_rgb.putalpha(matte)
    return mono_rgb


def extract_crisp_sakura_spray(tree_path: str) -> Image.Image:
    """Mask sharp foreground cherry blossom twig & petals cleanly from tree-source without bokeh haze."""
    raw_tree = Image.open(tree_path).convert("RGB")
    tw, th = raw_tree.size
    crop_box = (
        int(round(tw * (780.0 / 2048.0))),
        int(round(th * (445.0 / 1151.0))),
        int(round(tw * (1650.0 / 2048.0))),
        int(round(th * (935.0 / 1151.0))),
    )
    spray = raw_tree.crop(crop_box)
    if spray.size != (870, 490):
        spray = spray.resize((870, 490), Image.Resampling.LANCZOS)

    s_arr = np.asarray(ImageEnhance.Sharpness(spray).enhance(1.32), dtype=np.float32) / 255.0
    sh, sw = s_arr.shape[:2]
    syy, sxx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    lum_s = 0.54 * s_arr[..., 0] + 0.40 * s_arr[..., 1] + 0.06 * s_arr[..., 2]

    # Unified obsidian monochrome curve preserving delicate petal folds
    shadow_floor = 0.13
    norm_s = np.clip((lum_s - shadow_floor) / (1.0 - shadow_floor), 0.0, 1.0)
    norm_s = np.power(norm_s, 1.22)
    s_curve = norm_s * norm_s * (3.0 - 2.0 * norm_s)
    toned_s = np.clip(0.58 * np.power(norm_s, 0.92) + 0.42 * s_curve, 0.0, 1.0)
    stops_t = np.array([0.0, 0.05, 0.48, 0.73, 1.0], dtype=np.float32)
    stops_r = np.array([11.0, 22.0, 122.0, 180.0, 242.0], dtype=np.float32)
    stops_g = np.array([14.0, 27.0, 130.0, 188.0, 244.0], dtype=np.float32)
    stops_b = np.array([20.0, 34.0, 145.0, 200.0, 248.0], dtype=np.float32)
    s_rgb = np.empty_like(s_arr)
    s_rgb[..., 0] = np.interp(toned_s, stops_t, stops_r)
    s_rgb[..., 1] = np.interp(toned_s, stops_t, stops_g)
    s_rgb[..., 2] = np.interp(toned_s, stops_t, stops_b)

    # Isolate razor-sharp foreground twig & unbroken petals while excluding background bokeh pockets
    twig_y = np.interp(sxx, [0.0, 100.0, 200.0, 300.0, 420.0], [200.0, 217.0, 226.0, 212.0, 206.0])
    twig_corridor = smoothstep(20.0, 7.0, np.abs(syy - twig_y)) * smoothstep(450.0, 360.0, sxx)

    upper_cluster = smoothstep(340.0, 366.0, sxx) * smoothstep(78.0, 108.0, syy + 0.25 * np.maximum(0.0, 520.0 - sxx))
    # Suppress faint out-of-focus cloud to the top-left of the crisp flower (x < 410, y < 145)
    upper_cluster *= 1.0 - smoothstep(412.0, 355.0, sxx) * smoothstep(145.0, 105.0, syy)
    lower_hanging = smoothstep(180.0, 204.0, sxx) * smoothstep(240.0, 268.0, syy)
    right_tip = smoothstep(460.0, 525.0, sxx)
    blossom_zone = np.maximum(lower_hanging, np.maximum(upper_cluster, right_tip))
    # Trim out-of-focus background blobs on lower-right & mid-right edges cleanly
    blossom_zone *= 1.0 - smoothstep(580.0, 640.0, sxx) * smoothstep(330.0, 385.0, syy)
    blossom_zone *= 1.0 - smoothstep(730.0, 775.0, sxx) * smoothstep(218.0, 265.0, syy)
    blossom_zone *= smoothstep(sh - 2.0, sh - 18.0, syy) * smoothstep(sw - 2.0, sw - 16.0, sxx)

    zone = np.maximum(twig_corridor, blossom_zone)
    magenta_haze = np.clip((s_arr[..., 0] - s_arr[..., 1]) * 1.4 - 0.08, 0.0, 1.0) * smoothstep(0.36, 0.16, lum_s)
    alpha_s = smoothstep(0.14, 0.27, np.clip(lum_s - magenta_haze, 0.0, 1.0)) * zone

    # Morphological closing keeps shadowed inner petal folds solid
    closed_u8 = np.where(alpha_s > 0.36, 255, 0).astype(np.uint8)
    closed_im = Image.fromarray(closed_u8, "L").filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MinFilter(11))
    solid_bl = np.asarray(closed_im, dtype=np.float32) / 255.0
    alpha_s = np.where((solid_bl > 0.5) & (blossom_zone > 0.5), np.maximum(alpha_s, 0.92 * blossom_zone), alpha_s)

    twig_lum = 0.55 * s_arr[..., 0] + 0.45 * s_arr[..., 1]
    alpha_twig = smoothstep(0.10, 0.20, twig_lum) * twig_corridor
    alpha_s = np.clip(np.maximum(alpha_s, alpha_twig), 0.0, 1.0)

    open_u8 = np.where(alpha_s > 0.20, 255, 0).astype(np.uint8)
    open_im = Image.fromarray(open_u8, "L").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5))
    keep_mask = np.asarray(open_im.filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) / 255.0
    alpha_s = np.clip(alpha_s * smoothstep(0.15, 0.70, keep_mask), 0.0, 1.0)

    return Image.fromarray(
        np.dstack([np.clip(s_rgb, 0, 255).astype(np.uint8), np.clip(alpha_s * 255.0, 0, 255).astype(np.uint8)]),
        mode="RGBA",
    )


def _cubic_bezier_pts(p0, p1, p2, p3, steps=14):
    """Sample a 2D cubic Bezier curve into a polyline."""
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        u = 1.0 - t
        pts.append((
            (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0],
            (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1],
        ))
    return pts


def draw_bezier_sakura_petal(length_px: int, angle_deg: float, opacity: float = 0.80, fill=(242, 244, 248)) -> Image.Image:
    """Render a supersampled notched monochrome sakura petal matching the profile SVG petal geometry."""
    ss = 4
    side = int(length_px * 1.6) * ss
    img = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = side * 0.5, side * 0.85
    r = length_px * ss
    right_curve = _cubic_bezier_pts(
        (cx, cy - 0.08 * r), (cx + 0.34 * r, cy - 0.34 * r), (cx + 0.40 * r, cy - 0.78 * r), (cx + 0.15 * r, cy - 0.98 * r)
    )
    notch = [(cx + 0.05 * r, cy - 0.94 * r), (cx, cy - 0.82 * r), (cx - 0.05 * r, cy - 0.94 * r)]
    left_curve = _cubic_bezier_pts(
        (cx - 0.15 * r, cy - 0.98 * r), (cx - 0.40 * r, cy - 0.78 * r), (cx - 0.34 * r, cy - 0.34 * r), (cx, cy - 0.08 * r)
    )
    draw.polygon(right_curve + notch + left_curve, fill=fill + (int(round(255 * opacity)),))
    draw.line([(cx, cy - 0.15 * r), (cx, cy - 0.55 * r)], fill=(139, 148, 158, int(round(95 * opacity))), width=max(1, ss // 2))
    rot = img.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    return rot.resize((max(1, rot.width // ss), max(1, rot.height // ss)), Image.Resampling.LANCZOS)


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


def build_echidna_banner(assets_dir, echidna_art_path=None, tree_art_path=None):
    """Build Banner 2 (Mid-Page — assets/banner-echidna.png, 1600x400) as a razor-sharp obsidian cutout composition."""
    W, H = 1600, 400
    ech_path = resolve_echidna_source(assets_dir, echidna_art_path)
    matte_path = resolve_echidna_matte(assets_dir)
    tree_path = resolve_tree_source(assets_dir, tree_art_path)

    ech_cutout = extract_echidna_cutout(ech_path, matte_path)
    target_h = 382
    scale = target_h / float(ech_cutout.height)
    ech_w = int(round(ech_cutout.width * scale))
    ech_scaled = ech_cutout.resize((ech_w, target_h), Image.Resampling.LANCZOS)
    ech_x = int(round(W * 0.64 - ech_w * 0.5))
    ech_y = H - target_h - 2

    # Pure sharp #0B0E14 obsidian base with subtle banding-free radial depth into #0D1117
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d_rad = np.sqrt(((xx - W * 0.64) / 760.0) ** 2 + ((yy - H * 0.52) / 310.0) ** 2)
    t_rad = np.exp(-d_rad * d_rad * 0.9)
    rng = np.random.default_rng(42)
    dither = rng.uniform(-0.35, 0.35, size=(H, W)).astype(np.float32)
    bg_arr = np.dstack([11.0 + 2.5 * t_rad + dither, 14.0 + 3.2 * t_rad + dither, 20.0 + 3.8 * t_rad + dither])
    base = Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    # Whisper-subtle cool rim glow behind her shoulders/hair so black cloak separates crisply from obsidian
    a_full = Image.new("L", (W, H), 0)
    a_full.paste(ech_scaled.getchannel("A"), (ech_x, ech_y))
    tight_glow = np.asarray(a_full.filter(ImageFilter.GaussianBlur(6.5)), dtype=np.float32) / 255.0
    wide_glow = np.asarray(a_full.filter(ImageFilter.GaussianBlur(24.0)), dtype=np.float32) / 255.0
    shoulder_boost = 0.35 + 0.65 * smoothstep(140.0, 230.0, yy)
    edge_fade = smoothstep(0.0, 24.0, yy) * smoothstep(float(H), float(H) - 10.0, yy)
    glow_strength = (0.30 * tight_glow + 0.14 * wide_glow) * shoulder_boost * edge_fade
    rim_col = np.array([34.0, 44.0, 62.0], dtype=np.float32)[None, None, :]
    lit_rgb = np.clip(np.asarray(base.convert("RGB"), dtype=np.float32) + glow_strength[..., None] * rim_col, 0, 255).astype(np.uint8)
    base = Image.fromarray(lit_rgb, mode="RGB").convert("RGBA")

    # Calm sharp monochrome sakura twig + blossoms masked cleanly from hero cherry tree photo
    spray_rgba = extract_crisp_sakura_spray(tree_path)
    sp_w = 485
    sp_h = int(round(spray_rgba.height * (sp_w / float(spray_rgba.width))))
    sp = spray_rgba.resize((sp_w, sp_h), Image.Resampling.LANCZOS)
    base.paste(sp, (-8, H - sp_h + 6), sp)

    for px, py, plen, pang, pop, pcol in (
        (492, 166, 26, -54, 0.84, (242, 244, 248)),
        (584, 246, 21, -72, 0.64, (208, 215, 222)),
        (668, 122, 19, -42, 0.50, (242, 244, 248)),
        (762, 218, 16, -64, 0.36, (180, 188, 200)),
    ):
        petal = draw_bezier_sakura_petal(plen, pang, opacity=pop, fill=pcol)
        base.paste(petal, (px, py), petal)

    # Minimal editorial hairline accent aligned with heatmap card header
    draw = ImageDraw.Draw(base)
    f_mono_title = pick_font(FONT_MONO, 21)
    f_mono_sub = pick_font(FONT_MONO, 16)
    lx, ly = 54, 44
    draw.rectangle((lx, ly + 2, lx + 4, ly + 24), fill=(242, 244, 248, 240))
    draw.text((lx + 16, ly + 3), "ECHIDNA  //  OBSIDIAN ARCHIVE", font=f_mono_title, fill=(230, 236, 244, 245))
    draw.line((lx + 16, ly + 35, lx + 408, ly + 35), fill=(36, 41, 51, 240), width=1)
    draw.text((lx + 16, ly + 45), "WITCH OF GREED  ·  MONOCHROME INTERLUDE", font=f_mono_sub, fill=(139, 148, 158, 230))

    # Anchor Echidna cleanly to the bottom border with a subtle 8px feather
    ech_arr = np.asarray(ech_scaled, dtype=np.float32)
    eh = ech_arr.shape[0]
    eyy = np.mgrid[0:eh, 0:ech_arr.shape[1]][0].astype(np.float32)
    ech_arr[..., 3] *= smoothstep(float(eh), float(eh) - 8.0, eyy)
    ech_anchored = Image.fromarray(np.clip(ech_arr, 0, 255).astype(np.uint8), mode="RGBA")

    char_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    char_layer.paste(ech_anchored, (ech_x, ech_y), ech_anchored)
    base = Image.alpha_composite(base, char_layer)

    out_img = apply_hairline_card_frame(base.convert("RGB"), inset=2, radius=22, border_w=2)
    out_path = os.path.join(assets_dir, "banner-echidna.png")
    out_img.save(out_path, format="PNG", optimize=True)
    print(f"Saved {out_path} ({os.path.getsize(out_path)} bytes, {W}x{H}, razor-sharp obsidian cutout Echidna)")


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
    badge_w = 104 if len(badge_text) > 12 else 96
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

    <text x="20" y="29" fill="{TITLE_COLOR}" font-size="13.8" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">{title}</text>
    <rect x="{badge_x}" y="15" width="{badge_w}" height="20" rx="5" fill="{TRACK_BG}" stroke="{badge_color}" stroke-opacity="0.42" stroke-width="1"/>
    <text x="{badge_cx:.1f}" y="28.5" text-anchor="middle" fill="{badge_color}" font-size="9.3" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">{badge_text}</text>

    <text x="20" y="54" fill="{BODY_COLOR}" font-size="11.0" font-family="Segoe UI, system-ui, sans-serif">{line1}</text>
    <text x="20" y="73" fill="{META_COLOR}" font-size="9.7" font-family="JetBrains Mono, Consolas, monospace">{line2}</text>

    <circle cx="24" cy="96" r="3.8" fill="{lang_dot}" fill-opacity="0.90"/>
    <text x="34" y="100" fill="{BODY_COLOR}" font-size="10.3" font-weight="600" font-family="Segoe UI, system-ui, sans-serif">{lang_label}</text>
    <text x="378" y="100" text-anchor="end" fill="{META_COLOR}" font-size="9.6" font-family="JetBrains Mono, Consolas, monospace">{right_meta}</text>

    {svg_sakura_blossom(405, 96, 8.0, rot_deg=sakura_rot, accent=ACCENT_BRIGHT, opacity=0.92)}
    {svg_sakura_petal(386, 105, 4.0, rot_deg=-30, opacity=0.55)}
    {svg_sakura_petal(418, 78, 3.6, rot_deg=42, opacity=0.45)}
  </g>
</svg>'''
    save_svg(os.path.join(assets_dir, filename), svg_text, [(1, 1, 429, 115)])


def build_benchmarks_card_svg(assets_dir):
    """Build the 6th card (430x116) displaying verified runtime & test benchmarks in monochrome."""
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

    <text x="20" y="29" fill="{TITLE_COLOR}" font-size="13.0" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">Verified Runtime &amp; Build Benchmarks</text>
    <rect x="334" y="15" width="76" height="20" rx="5" fill="{TRACK_BG}" stroke="{ACCENT_BRIGHT}" stroke-opacity="0.45" stroke-width="1"/>
    <circle cx="346" cy="25" r="2.3" fill="{ACCENT_PURE}"/>
    <text x="377" y="28.5" text-anchor="middle" fill="{TITLE_COLOR}" font-size="9.3" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">Verified</text>

    <text x="20" y="53" fill="{ACCENT_PURE}" font-size="10.0" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">ChGhost v2.4.2</text>
    <text x="136" y="53" fill="{BODY_COLOR}" font-size="10.0" font-family="JetBrains Mono, Consolas, monospace">377/377 xUnit pass (2s, .NET 10)</text>

    <text x="20" y="73" fill="{ACCENT_BRIGHT}" font-size="10.0" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">batt-tray v1.4.0</text>
    <text x="136" y="73" fill="{BODY_COLOR}" font-size="10.0" font-family="JetBrains Mono, Consolas, monospace">4.23 MB idle WS · 17 Rust + C++</text>

    <text x="20" y="93" fill="{ACCENT_MID}" font-size="10.0" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">AI &amp; Quant CI</text>
    <text x="136" y="93" fill="{BODY_COLOR}" font-size="10.0" font-family="JetBrains Mono, Consolas, monospace">Neuro 45 · campusmind 58 · Fin 30</text>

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

    projects = [
        ("ChGhost v2.4.2", "C# .NET 10 · 377/377 xUnit", repo_commits.get("ChGhost", 40), ACCENT_PURE),
        ("batt-tray v1.4.0", "Rust/C++ · 4.23 MB WS · CI pass", repo_commits.get("batt-tray", 28), ACCENT_BRIGHT),
        ("Neuro_Project", "XGBoost 98.06% CV · 45/45 tests", repo_commits.get("Neuro_Project", 19), BODY_COLOR),
        ("campusmind", "FastAPI · PG · 58 tests · CI pass", repo_commits.get("campusmind", 18), ACCENT_MID),
        ("financial_exchange", "C++ pybind11 · 30 tests · CI pass", repo_commits.get("financial_exchange", 9), "#6E7681"),
    ]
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
            f'<text x="20" y="{ry}" fill="{TITLE_COLOR}" font-size="11.2" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">{name}</text>'
            f'<text x="20" y="{ry + 11}" fill="{META_COLOR}" font-size="8.8" font-family="JetBrains Mono, Consolas, monospace">{stack}</text>'
            f'<rect x="{bar_x}" y="{ry - 7}" width="{bar_max_w}" height="8.5" rx="4.25" fill="{TRACK_BG}"/>'
            f'<rect x="{bar_x}" y="{ry - 7}" width="{bw:.1f}" height="8.5" rx="4.25" fill="{col}" fill-opacity="0.90"/>'
            f'<text x="420" y="{ry}" text-anchor="end" fill="{TITLE_COLOR}" font-size="10.8" font-weight="700" font-family="JetBrains Mono, Consolas, monospace">{cnt}c</text>'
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
    <text x="20" y="27" fill="{TITLE_COLOR}" font-size="13" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">REPOSITORY COMMIT TELEMETRY</text>
    <text x="420" y="27" text-anchor="end" fill="{META_COLOR}" font-size="9.8" font-family="JetBrains Mono, Consolas, monospace">Repo Snapshot</text>

    <rect x="20" y="38" width="94" height="24" rx="6" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="67" y="54" text-anchor="middle" fill="{BODY_COLOR}" font-size="10.2" font-weight="700" font-family="JetBrains Mono, Consolas, monospace"><tspan fill="{ACCENT_PURE}">{total_contribs}</tspan> Contribs</text>

    <rect x="122" y="38" width="94" height="24" rx="6" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="169" y="54" text-anchor="middle" fill="{BODY_COLOR}" font-size="10.2" font-weight="700" font-family="JetBrains Mono, Consolas, monospace"><tspan fill="{ACCENT_PURE}">{total_commits}</tspan> Commits</text>

    <rect x="224" y="38" width="94" height="24" rx="6" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="271" y="54" text-anchor="middle" fill="{BODY_COLOR}" font-size="10.2" font-weight="700" font-family="JetBrains Mono, Consolas, monospace"><tspan fill="{ACCENT_BRIGHT}">{repo_count}</tspan> Repos</text>

    <rect x="326" y="38" width="94" height="24" rx="6" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="373" y="54" text-anchor="middle" fill="{BODY_COLOR}" font-size="10.2" font-weight="700" font-family="JetBrains Mono, Consolas, monospace"><tspan fill="{ACCENT_BRIGHT}">{peak_day["contributionCount"]}/d</tspan> Peak</text>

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
    major.append(("JS / CSS / Config", other_b, "#323945"))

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
            f'<text x="{lx + 15}" y="{ly}" fill="{BODY_COLOR}" font-size="11" font-weight="600" font-family="Segoe UI, system-ui, sans-serif">{lname}</text>'
            f'<text x="{lx + 194}" y="{ly}" text-anchor="end" fill="{TITLE_COLOR}" font-size="11" font-family="JetBrains Mono, Consolas, monospace">{pct:.1f}%</text>'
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

    <text x="20" y="27" fill="{TITLE_COLOR}" font-size="13" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">LANGUAGE MIX &amp; VERIFICATION</text>
    <text x="420" y="27" text-anchor="end" fill="{META_COLOR}" font-size="9.8" font-family="JetBrains Mono, Consolas, monospace">{date_span}</text>

    <g clip-path="url(#ribClip)">
      {"".join(ribbon_rects)}
    </g>
    {"".join(legend_items)}

    {svg_sakura_blossom(406, 121, 7.0, rot_deg=20, accent=ACCENT_BRIGHT, opacity=0.90)}
    {svg_sakura_petal(384, 127, 3.8, rot_deg=-35, opacity=0.55)}

    <line x1="20" y1="142" x2="420" y2="142" stroke="{DIVIDER_LINE}" stroke-width="1"/>

    <rect x="20" y="154" width="126" height="62" rx="8" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="83" y="177" text-anchor="middle" fill="{ACCENT_PURE}" font-size="17" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">{total_contribs}</text>
    <text x="83" y="194" text-anchor="middle" fill="{TITLE_COLOR}" font-size="10" font-weight="600" font-family="Segoe UI, system-ui, sans-serif">Contributions</text>
    <text x="83" y="207" text-anchor="middle" fill="{META_COLOR}" font-size="8.5" font-family="JetBrains Mono, Consolas, monospace">{len(active_days)} active days</text>

    <rect x="157" y="154" width="126" height="62" rx="8" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="220" y="177" text-anchor="middle" fill="{ACCENT_BRIGHT}" font-size="17" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">{curr_streak}d / {longest_streak}d</text>
    <text x="220" y="194" text-anchor="middle" fill="{TITLE_COLOR}" font-size="10" font-weight="600" font-family="Segoe UI, system-ui, sans-serif">Streak (Cur / Max)</text>
    <text x="220" y="207" text-anchor="middle" fill="{META_COLOR}" font-size="8.5" font-family="JetBrains Mono, Consolas, monospace">{longest_range}</text>

    <rect x="294" y="154" width="126" height="62" rx="8" fill="{CHIP_BG}" stroke="{BORDER_COLOR}"/>
    <text x="357" y="177" text-anchor="middle" fill="{ACCENT_PURE}" font-size="17" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">4/4 Green</text>
    <text x="357" y="194" text-anchor="middle" fill="{TITLE_COLOR}" font-size="10" font-weight="600" font-family="Segoe UI, system-ui, sans-serif">Actions CI Workflows</text>
    <text x="357" y="207" text-anchor="middle" fill="{META_COLOR}" font-size="8.5" font-family="JetBrains Mono, Consolas, monospace">377/377 ChGhost xUnit</text>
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
        title="batt-tray v1.4.0",
        badge_text="CI: WIN + LINUX",
        badge_color=TITLE_COLOR,
        accent_bar=ACCENT_PURE,
        line1="Native Windows &amp; Linux tray battery monitor + CLI",
        line2="4.23 MB idle WS · --json/--watch/--device · 17 Rust + C++",
        lang_label="Rust / C++17",
        lang_dot=ACCENT_BRIGHT,
        right_meta="Attested · MIT",
        sakura_rot=14,
    )
    build_repo_card_svg(
        assets_dir,
        "card-chghost.svg",
        title="ChGhost v2.4.2",
        badge_text="377/377 XUNIT",
        badge_color=TITLE_COLOR,
        accent_bar=ACCENT_BRIGHT,
        line1="WPF (.NET 10) ONNX chess overlay + Stockfish UCI",
        line2="Guided scenarios · English hotkeys · RU overlay preserved",
        lang_label="C# / Python",
        lang_dot=ACCENT_PURE,
        right_meta="Desktop Trainer",
        sakura_rot=-20,
    )
    build_repo_card_svg(
        assets_dir,
        "card-campusmind.svg",
        title="campusmind",
        badge_text="CI: BACKEND + UI",
        badge_color=TITLE_COLOR,
        accent_bar=BODY_COLOR,
        line1="Async Telegram RAG + FastAPI / PostgreSQL / React",
        line2="Offline search_cli.py · 58 pytest · Vite prod build",
        lang_label="Python / React",
        lang_dot=ACCENT_BRIGHT,
        right_meta="tg-study-rag · MIT",
        sakura_rot=28,
    )
    build_repo_card_svg(
        assets_dir,
        "card-neuro.svg",
        title="Neuro_Project",
        badge_text="CI: PASSING",
        badge_color=TITLE_COLOR,
        accent_bar=ACCENT_PURE,
        line1="EEG mental-state pipeline + ?demo=1 Streamlit sandbox",
        line2="XGBoost 98.06% CV · 45/45 tests · quick_check.py",
        lang_label="Python / FastAPI",
        lang_dot=ACCENT_MID,
        right_meta="Research · MIT",
        sakura_rot=-12,
    )
    build_repo_card_svg(
        assets_dir,
        "card-financial.svg",
        title="financial_exchange",
        badge_text="CI: PASSING",
        badge_color=TITLE_COLOR,
        accent_bar=ACCENT_BRIGHT,
        line1="Hybrid C++17 (pybind11) MPT core + Python comparator",
        line2="Efficient Frontier · SciPy SLSQP · 30 pytest + C++ CI",
        lang_label="Python / C++17",
        lang_dot=ACCENT_MID,
        right_meta="Interactive CLI · MIT",
        sakura_rot=18,
    )
    build_benchmarks_card_svg(assets_dir)

    dom_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 132" width="880" height="132" fill="none">
  <defs>
    <linearGradient id="domBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{BG_TOP}"/>
      <stop offset="100%" stop-color="{BG_BOT}"/>
    </linearGradient>
    <clipPath id="dClip1"><rect x="2" y="4" width="280" height="124" rx="12"/></clipPath>
    <clipPath id="dClip2"><rect x="300" y="4" width="280" height="124" rx="12"/></clipPath>
    <clipPath id="dClip3"><rect x="598" y="4" width="280" height="124" rx="12"/></clipPath>
  </defs>

  <rect x="2" y="4" width="280" height="124" rx="12" fill="url(#domBg)" stroke="{BORDER_COLOR}" stroke-width="1.25"/>
  <g clip-path="url(#dClip1)">
    <rect x="2" y="20" width="2.5" height="92" rx="1.25" fill="{ACCENT_PURE}" fill-opacity="0.82"/>
    <g transform="translate(22, 22)" stroke="{ACCENT_BRIGHT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <polygon points="12 2 22 7 12 12 2 7 12 2"/>
      <polyline points="2 12 12 17 22 12"/>
      <polyline points="2 17 12 22 22 17"/>
    </g>
    <text x="56" y="39" fill="{TITLE_COLOR}" font-size="13.8" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">RAG Architectures</text>
    <text x="22" y="68" fill="{BODY_COLOR}" font-size="11.0" font-family="Segoe UI, system-ui, sans-serif">Chunking, metadata routing, context</text>
    <text x="22" y="86" fill="{BODY_COLOR}" font-size="11.0" font-family="Segoe UI, system-ui, sans-serif">assembly &amp; grounded citations across</text>
    <text x="22" y="106" fill="{META_COLOR}" font-size="10.0" font-family="JetBrains Mono, Consolas, monospace">FastAPI + async PostgreSQL pipelines</text>
    {svg_sakura_blossom(260, 26, 7.0, rot_deg=20, accent=ACCENT_BRIGHT, opacity=0.88)}
    {svg_sakura_petal(242, 20, 3.6, rot_deg=-30, opacity=0.52)}
  </g>

  <rect x="300" y="4" width="280" height="124" rx="12" fill="url(#domBg)" stroke="{BORDER_COLOR}" stroke-width="1.25"/>
  <g clip-path="url(#dClip2)">
    <rect x="300" y="20" width="2.5" height="92" rx="1.25" fill="{ACCENT_BRIGHT}" fill-opacity="0.82"/>
    <g transform="translate(320, 22)" stroke="{ACCENT_MID}" stroke-width="1.6">
      <circle cx="5" cy="5" r="2.6" fill="{ACCENT_PURE}" stroke="none"/>
      <circle cx="19" cy="5" r="2.6" fill="{ACCENT_MID}" stroke="none"/>
      <circle cx="12" cy="19" r="2.8" fill="{ACCENT_BRIGHT}" stroke="none"/>
      <line x1="7.5" y1="6.2" x2="16.5" y2="5.5"/>
      <line x1="6.3" y1="7.5" x2="10.8" y2="16.3"/>
      <line x1="17.7" y1="7.5" x2="13.2" y2="16.3"/>
    </g>
    <text x="354" y="39" fill="{TITLE_COLOR}" font-size="13.8" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">Vector Search</text>
    <text x="320" y="68" fill="{BODY_COLOR}" font-size="11.0" font-family="Segoe UI, system-ui, sans-serif">Dense embeddings, similarity indexing,</text>
    <text x="320" y="86" fill="{BODY_COLOR}" font-size="11.0" font-family="Segoe UI, system-ui, sans-serif">hybrid lexical + semantic filtering and</text>
    <text x="320" y="106" fill="{META_COLOR}" font-size="10.0" font-family="JetBrains Mono, Consolas, monospace">low-latency multi-tenant retrieval</text>
    {svg_sakura_blossom(558, 26, 7.0, rot_deg=-15, accent=ACCENT_BRIGHT, opacity=0.88)}
    {svg_sakura_petal(540, 20, 3.6, rot_deg=25, opacity=0.52)}
  </g>

  <rect x="598" y="4" width="280" height="124" rx="12" fill="url(#domBg)" stroke="{BORDER_COLOR}" stroke-width="1.25"/>
  <g clip-path="url(#dClip3)">
    <rect x="598" y="20" width="2.5" height="92" rx="1.25" fill="{ACCENT_MID}" fill-opacity="0.82"/>
    <g transform="translate(618, 22)">
      <path d="M12 1 L14.8 9.2 L23 12 L14.8 14.8 L12 23 L9.2 14.8 L1 12 L9.2 9.2 Z" fill="{ACCENT_BRIGHT}"/>
      <circle cx="20" cy="4" r="1.6" fill="{ACCENT_PURE}"/>
    </g>
    <text x="652" y="39" fill="{TITLE_COLOR}" font-size="13.8" font-weight="700" font-family="Segoe UI, system-ui, sans-serif">Prompt Engineering</text>
    <text x="618" y="68" fill="{BODY_COLOR}" font-size="11.0" font-family="Segoe UI, system-ui, sans-serif">Structured JSON constraints, system</text>
    <text x="618" y="86" fill="{BODY_COLOR}" font-size="11.0" font-family="Segoe UI, system-ui, sans-serif">guardrails, context budgets &amp; local</text>
    <text x="618" y="106" fill="{META_COLOR}" font-size="10.0" font-family="JetBrains Mono, Consolas, monospace">llama-server / LM Studio tuning</text>
    {svg_sakura_blossom(856, 26, 7.0, rot_deg=32, accent=ACCENT_BRIGHT, opacity=0.88)}
    {svg_sakura_petal(838, 20, 3.6, rot_deg=-40, opacity=0.52)}
  </g>
</svg>'''
    save_svg(os.path.join(assets_dir, "domains.svg"), dom_svg, [(2, 4, 282, 128), (300, 4, 580, 128), (598, 4, 878, 128)])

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
    parser.add_argument("--echidna-art", default=None, help="Authentic anime Echidna source frame path.")
    parser.add_argument("--naga-source", default=None, help="Optional Naga source artwork path.")
    parser.add_argument(
        "--naga-mode",
        choices=("mono", "color"),
        default="mono",
        help="Render bottom Naga banner in unified obsidian monochrome (default) or original neon color.",
    )
    parser.add_argument("--gql-json", default=DEFAULT_GQL_JSON, help="Path to GraphQL telemetry JSON snapshot.")
    parser.add_argument("--refresh-gql", action="store_true", help="Refresh GraphQL telemetry via gh CLI before building.")
    parser.add_argument("--banners-only", action="store_true", help="Rebuild only the three PNG banner images without touching SVGs.")
    parser.add_argument("--echidna-only", action="store_true", help="Rebuild only assets/banner-echidna.png without touching other banners or SVGs.")
    args = parser.parse_args()

    os.makedirs(args.assets_dir, exist_ok=True)
    if args.echidna_only:
        build_echidna_banner(args.assets_dir, echidna_art_path=args.echidna_art, tree_art_path=args.tree_art)
        return

    if args.refresh_gql and not args.banners_only:
        refresh_gql_snapshot(args.gql_json)

    build_hero_tree_banner(args.assets_dir, tree_art_path=args.tree_art)
    build_echidna_banner(args.assets_dir, echidna_art_path=args.echidna_art, tree_art_path=args.tree_art)
    build_naga_footer_banner(args.assets_dir, naga_mode=args.naga_mode, naga_source=args.naga_source, tree_art_path=args.tree_art)
    if not args.banners_only:
        build_divider_svg(args.assets_dir)
        build_telemetry_and_showcase(args.assets_dir, args.gql_json)


if __name__ == "__main__":
    main()
