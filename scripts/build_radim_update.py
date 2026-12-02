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


def resolve_echidna_source(assets_dir, explicit_path=None):
    """Find user-supplied Echidna artwork via CLI flag or assets/echidna-source.*."""
    if explicit_path:
        if not os.path.exists(explicit_path):
            raise FileNotFoundError(f"Echidna source not found: {explicit_path}")
        return explicit_path
    for ext in ("png", "jpg", "jpeg", "webp"):
        candidate = os.path.join(assets_dir, f"echidna-source.{ext}")
        if os.path.exists(candidate):
            return candidate
    matches = sorted(glob.glob(os.path.join(assets_dir, "echidna-source.*")))
    return matches[0] if matches else None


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


def grade_monochrome_obsidian(img: Image.Image, r_w=0.34, g_w=0.52, b_w=0.14, shadow_floor=0.12, contrast_gamma=0.92):
    """Grade RGB/RGBA artwork into high-contrast porcelain-white and obsidian monochrome."""
    has_alpha = img.mode == "RGBA"
    alpha_band = img.getchannel("A") if has_alpha else None
    rgb = img.convert("RGB")
    rgb = ImageEnhance.Sharpness(rgb).enhance(1.12)
    arr = np.asarray(rgb, dtype=np.float32) / 255.0

    lum = r_w * arr[..., 0] + g_w * arr[..., 1] + b_w * arr[..., 2]
    # Anchor shadows softly above pure black toward obsidian #0D1117, lift porcelain highlights
    norm = np.clip((lum - shadow_floor) / max(1e-5, 1.0 - shadow_floor), 0.0, 1.0)
    # Refined editorial S-curve
    s_curve = norm * norm * (3.0 - 2.0 * norm)
    toned = 0.68 * np.power(norm, contrast_gamma) + 0.32 * s_curve
    toned = np.clip(toned, 0.0, 1.0)

    out = np.empty((arr.shape[0], arr.shape[1], 3), dtype=np.float32)
    out[..., 0] = CANVAS_RGB[0] + toned * (245.0 - CANVAS_RGB[0])
    out[..., 1] = CANVAS_RGB[1] + toned * (247.0 - CANVAS_RGB[1])
    out[..., 2] = CANVAS_RGB[2] + toned * (251.0 - CANVAS_RGB[2])

    graded = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    if alpha_band is not None:
        graded.putalpha(alpha_band)
    return graded


def draw_pil_petal(draw, cx, cy, r, rot_deg, fill_rgba, shade_rgba=None):
    """Draw a smooth notched cherry-blossom petal polygon in Pillow coordinates."""
    ang_rad = math.radians(rot_deg)
    cos_a, sin_a = math.cos(ang_rad), math.sin(ang_rad)
    # Parametric notched petal contour in local space (tip upward)
    local_pts = [
        (0.0, -0.06 * r),
        (-0.26 * r, -0.32 * r),
        (-0.38 * r, -0.62 * r),
        (-0.29 * r, -0.88 * r),
        (-0.14 * r, -0.98 * r),
        (0.0, -0.82 * r),
        (0.14 * r, -0.98 * r),
        (0.29 * r, -0.88 * r),
        (0.38 * r, -0.62 * r),
        (0.26 * r, -0.32 * r),
    ]
    pts = [(cx + lx * cos_a - ly * sin_a, cy + lx * sin_a + ly * cos_a) for lx, ly in local_pts]
    draw.polygon(pts, fill=fill_rgba)
    if shade_rgba is not None:
        inner = [(cx + 0.45 * (lx * cos_a - ly * sin_a), cy + 0.45 * (lx * sin_a + ly * cos_a)) for lx, ly in local_pts]
        draw.polygon(inner, fill=shade_rgba)


def draw_pil_blossom(draw, cx, cy, r, rot_deg, alpha=235):
    """Draw a 5-petal porcelain-white cherry blossom with cool silver stamens."""
    petal_fill = (242, 244, 248, alpha)
    inner_shade = (176, 185, 198, int(alpha * 0.28))
    for k in range(5):
        draw_pil_petal(draw, cx, cy, r, rot_deg + k * 72.0, petal_fill, inner_shade)
    draw.ellipse((cx - r * 0.17, cy - r * 0.17, cx + r * 0.17, cy + r * 0.17), fill=(210, 217, 228, int(alpha * 0.65)))
    for k in range(7):
        a = math.radians(k * (360.0 / 7.0) + 12.0 + rot_deg)
        sx = cx + r * 0.27 * math.cos(a)
        sy = cy + r * 0.27 * math.sin(a)
        draw.line([(cx, cy), (sx, sy)], fill=(122, 130, 145, int(alpha * 0.8)), width=max(1, int(r * 0.045)))
        sr = max(1.0, r * 0.055)
        draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 255, 255, alpha))
    cr = max(1.2, r * 0.085)
    draw.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=(18, 22, 30, alpha))


def draw_pil_sparkle(draw, cx, cy, r_outer, r_inner, color, rotation_deg=0.0):
    """Draw a crisp 4-point editorial star/sparkle."""
    pts = []
    for i in range(8):
        ang = math.radians(i * 45.0 + rotation_deg)
        rad = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=color)


def create_obsidian_canvas(width, height, halo_center=None, halo_radii=(360.0, 240.0), dot_opacity=0.08):
    """Create a deep #0D1117 obsidian base with subtle editorial micro-dot grain and soft silver halo."""
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    canvas = np.zeros((height, width, 3), dtype=np.float32)
    canvas[..., 0] = CANVAS_RGB[0]
    canvas[..., 1] = CANVAS_RGB[1]
    canvas[..., 2] = CANVAS_RGB[2]

    # Subtle micro-dot grid that fades smoothly toward outer edges
    sp = 16.0
    gx = (xx % sp) - sp * 0.5
    gy = (yy % sp) - sp * 0.5
    dist = np.sqrt(gx * gx + gy * gy)
    edge_mask = (
        smoothstep(0.0, 90.0, xx)
        * smoothstep(width, width - 90.0, xx)
        * smoothstep(0.0, 50.0, yy)
        * smoothstep(height, height - 50.0, yy)
    )
    dot_alpha = np.clip((1.15 - dist) / 1.1, 0.0, 1.0) * dot_opacity * edge_mask
    canvas = canvas * (1.0 - dot_alpha[..., None]) + np.array([150.0, 162.0, 180.0])[None, None, :] * dot_alpha[..., None]

    if halo_center is not None:
        hx, hy = halo_center
        rx, ry = halo_radii
        d2 = ((xx - hx) / rx) ** 2 + ((yy - hy) / ry) ** 2
        halo = np.exp(-d2 * 1.45) * edge_mask
        canvas += halo[..., None] * np.array([22.0, 26.0, 34.0])[None, None, :]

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


def sample_catmull_rom(points, samples_per_seg=10):
    """Interpolate smooth organic curve points through control knots."""
    if len(points) < 2:
        return points
    ext = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(samples_per_seg):
            t = s / float(samples_per_seg)
            t2 = t * t
            t3 = t2 * t
            res = tuple(
                0.5
                * (
                    (2.0 * p1[k])
                    + (-p0[k] + p2[k]) * t
                    + (2.0 * p0[k] - 5.0 * p1[k] + 4.0 * p2[k] - p3[k]) * t2
                    + (-p0[k] + 3.0 * p1[k] - 3.0 * p2[k] + p3[k]) * t3
                )
                for k in range(len(p1))
            )
            out.append(res)
    out.append(points[-1])
    return out


def draw_sakura_hero_motif(base: Image.Image):
    """Render supersampled monochrome sumi-e sakura branch + crescent halo placeholder on right side."""
    w, h = base.size
    ss = 2
    overlay = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Crisp thin editorial crescent/orbital arcs (soft glow already supplied seamlessly by canvas halo)
    cx, cy = 1230 * ss, 232 * ss
    d.arc(
        (cx - 172 * ss, cy - 172 * ss, cx + 172 * ss, cy + 172 * ss),
        start=200,
        end=48,
        fill=(148, 160, 178, 56),
        width=max(2, int(1.3 * ss)),
    )
    d.arc(
        (cx - 154 * ss, cy - 154 * ss, cx + 154 * ss, cy + 154 * ss),
        start=224,
        end=26,
        fill=(108, 120, 138, 34),
        width=max(1, int(0.9 * ss)),
    )

    # Smooth Catmull-Rom calligraphic sumi-e branch entering from upper-right
    def poly_branch(ctrl_pts_w, fill_core=(8, 11, 16, 255), rim=(68, 78, 94, 215)):
        dense = sample_catmull_rom(ctrl_pts_w, samples_per_seg=10)
        upper, lower = [], []
        for idx, (px, py, bw) in enumerate(dense):
            if idx < len(dense) - 1:
                dx = dense[idx + 1][0] - px
                dy = dense[idx + 1][1] - py
            else:
                dx = px - dense[idx - 1][0]
                dy = py - dense[idx - 1][1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            upper.append((px * ss + nx * bw * 0.5 * ss, py * ss + ny * bw * 0.5 * ss))
            lower.append((px * ss - nx * bw * 0.5 * ss, py * ss - ny * bw * 0.5 * ss))
        d.polygon(upper + list(reversed(lower)), fill=fill_core)
        d.line(upper, fill=rim, width=max(2, int(1.4 * ss)), joint="curve")

    poly_branch(
        [(1604, 112, 27), (1490, 144, 20), (1376, 194, 14.5), (1256, 226, 11), (1134, 244, 8), (1018, 290, 5), (912, 326, 1.8)]
    )
    poly_branch([(1382, 190, 9.5), (1310, 140, 6.6), (1220, 108, 4.0), (1120, 96, 1.5)])
    poly_branch([(1268, 224, 8.0), (1214, 286, 5.2), (1144, 336, 3.0), (1074, 368, 1.2)])
    poly_branch([(1474, 148, 8.5), (1438, 232, 5.6), (1378, 306, 3.2), (1302, 364, 1.3)])

    # Crisp layered white cherry blossoms
    blossoms = [
        (1250, 226, 26, 12, 245),
        (1146, 244, 21, -24, 235),
        (1348, 198, 24, 34, 240),
        (1224, 112, 19, -15, 230),
        (1134, 98, 14, 28, 215),
        (1392, 294, 20, 18, 230),
        (1154, 330, 17, -32, 220),
        (1024, 290, 16, 40, 225),
        (1476, 148, 22, -10, 235),
        (1292, 156, 14, 48, 205),
        (1312, 356, 14, -22, 205),
        (930, 324, 12, 15, 200),
    ]
    for bx, by, br, brot, balpha in blossoms:
        draw_pil_blossom(d, bx * ss, by * ss, br * ss, brot, alpha=balpha)

    # Drifting white sakura petals crossing gracefully into the negative space
    petals = [
        (885, 240, 11.0, -34, 195),
        (838, 164, 9.5, 42, 170),
        (792, 354, 10.0, -18, 160),
        (745, 108, 8.0, 55, 140),
        (960, 184, 9.0, -45, 185),
        (1055, 172, 8.5, 24, 170),
        (1002, 396, 10.5, -28, 165),
        (1264, 398, 9.0, 36, 155),
        (1450, 360, 10.0, -52, 175),
        (1532, 260, 9.5, 20, 180),
        (696, 284, 7.5, 28, 120),
    ]
    for px, py, pr, prot, pa in petals:
        draw_pil_petal(d, px * ss, py * ss, pr * ss, prot, (242, 244, 248, pa))

    # Subtle 4-point silver-white sparkles
    for sx, sy, sr, sa in [(1068, 76, 7, 190), (1410, 88, 9, 210), (968, 412, 6, 160), (1516, 408, 7, 180)]:
        draw_pil_sparkle(d, sx * ss, sy * ss, sr * ss, sr * 0.25 * ss, (235, 240, 248, sa))

    downsampled = overlay.resize((w, h), Image.Resampling.LANCZOS)
    return Image.alpha_composite(base, downsampled)


def build_echidna_hero_banner(assets_dir, echidna_art_path=None):
    """Build Banner 1 (Top Hero — assets/banner-echidna.png, 1600x480) in strict Echidna monochrome."""
    W, H = 1600, 480
    source_path = resolve_echidna_source(assets_dir, echidna_art_path)
    base = create_obsidian_canvas(W, H, halo_center=(1210.0, 240.0), halo_radii=(360.0, 230.0), dot_opacity=0.075)

    if source_path:
        raw_art = Image.open(source_path)
        graded = grade_monochrome_obsidian(raw_art, r_w=0.33, g_w=0.53, b_w=0.14, shadow_floor=0.10, contrast_gamma=0.90)
        scale = H / graded.height
        new_w = max(1, int(round(graded.width * scale)))
        if new_w > 1100:
            # Keep face/subject centered on right canvas without invading left typography zone
            crop_x = max(0, (new_w - 1060) // 2)
            resized = graded.resize((new_w, H), Image.Resampling.LANCZOS).crop((crop_x, 0, crop_x + 1060, H))
        else:
            resized = graded.resize((new_w, H), Image.Resampling.LANCZOS)

        feathered = apply_feathered_mask(resized, left_fade=260.0, right_fade=36.0, top_fade=20.0, bottom_fade=20.0)
        paste_x = W - feathered.width
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        layer.paste(feathered, (paste_x, 0), feathered)
        base = Image.alpha_composite(base, layer)

        # Delicate white drifting petals across transition zone
        ss = 2
        petal_ov = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
        pd = ImageDraw.Draw(petal_ov)
        for px, py, pr, prot, pa in [
            (690, 96, 9.0, 32, 165),
            (742, 344, 10.5, -24, 180),
            (812, 186, 8.5, 48, 155),
            (650, 250, 7.5, -40, 125),
            (1510, 88, 9.5, 18, 175),
            (1480, 396, 9.0, -34, 160),
        ]:
            draw_pil_petal(pd, px * ss, py * ss, pr * ss, prot, (242, 244, 248, pa))
        base = Image.alpha_composite(base, petal_ov.resize((W, H), Image.Resampling.LANCZOS))
    else:
        base = draw_sakura_hero_motif(base)

    # Left typography & obsidian negative space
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
    draw.rounded_rectangle((x0, 60, x0 + eb_w, 89), radius=5, fill=(18, 22, 30, 242), outline=(43, 50, 64, 230), width=1)
    draw.rectangle((x0, 60, x0 + 4, 89), fill=(242, 244, 248, 255))
    draw.text((x0 + 14, 67), eyebrow, font=f_eyebrow, fill=(208, 215, 222, 255))

    # @fawk-qp handle pill
    h_text = "@fawk-qp"
    hbb = draw.textbbox((0, 0), h_text, font=f_handle)
    hx = x0 + eb_w + 10
    hw = (hbb[2] - hbb[0]) + 22
    draw.rounded_rectangle((hx, 60, hx + hw, 89), radius=5, fill=(18, 22, 30, 242), outline=(56, 65, 80, 230), width=1)
    draw.text((hx + 11, 66), h_text, font=f_handle, fill=(242, 244, 248, 255))

    # Crisp porcelain-white Radim title with subtle obsidian separation shadow
    title_y = 104
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.text((x0, title_y + 4), "Radim", font=f_title, fill=(5, 7, 10, 210))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=5))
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

    if not source_path:
        draw.text((x0, 412), "MONOCHROME EDITION  //  OBSIDIAN · SAKURA · NAGA", font=f_micro, fill=(96, 106, 122, 220))

    # Subtle outer vignette into #0D1117 so edges vanish seamlessly
    arr = np.asarray(base.convert("RGB"), dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    border_fade = (
        smoothstep(0.0, 18.0, xx)
        * smoothstep(float(W), float(W - 18), xx)
        * smoothstep(0.0, 14.0, yy)
        * smoothstep(float(H), float(H - 14), yy)
    )
    bg_arr = np.array(CANVAS_RGB, dtype=np.float32)[None, None, :]
    blended = bg_arr * (1.0 - border_fade[..., None]) + arr * border_fade[..., None]
    out_img = Image.fromarray(np.clip(blended, 0, 255).astype(np.uint8), mode="RGB")

    out_path = os.path.join(assets_dir, "banner-echidna.png")
    out_img.save(out_path, format="PNG", optimize=True)
    mode_lbl = "composited artwork" if source_path else "obsidian-sakura editorial placeholder"
    print(f"Saved {out_path} ({os.path.getsize(out_path)} bytes, {W}x{H}, {mode_lbl})")


def build_naga_footer_banner(assets_dir, naga_mode="mono", naga_source=None):
    """Build Banner 3 (Bottom Footer — assets/banner-naga.png, 1600x480) from existing Naga artwork."""
    W, H = 1600, 480
    src_path = resolve_naga_source(assets_dir, naga_source)
    raw = Image.open(src_path).convert("RGB")

    # Preserve 100% of Naga's hat & face; scale cleanly to full 480px height for seamless top/bottom blend
    inner_h = H
    scale = inner_h / raw.height
    scaled_w = int(round(raw.width * scale))
    resized = raw.resize((scaled_w, inner_h), Image.Resampling.LANCZOS)

    if naga_mode == "mono":
        # Custom monochrome luminance weighting so dark violet sky dissolves into #0D1117 while Naga & waves pop cleanly
        graded = grade_monochrome_obsidian(resized, r_w=0.38, g_w=0.48, b_w=0.14, shadow_floor=0.22, contrast_gamma=0.86)
    elif naga_mode == "color":
        enhanced = ImageEnhance.Contrast(ImageEnhance.Sharpness(resized).enhance(1.10)).enhance(1.04)
        graded = enhanced.convert("RGBA")
    else:
        raise ValueError(f"Unsupported --naga-mode: {naga_mode}")

    feathered = apply_feathered_mask(graded, left_fade=290.0, right_fade=290.0, top_fade=22.0, bottom_fade=34.0)

    base = create_obsidian_canvas(W, H, halo_center=(800.0, 240.0), halo_radii=(520.0, 220.0), dot_opacity=0.055)
    paste_x = (W - scaled_w) // 2
    paste_y = (H - inner_h) // 2
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(feathered, (paste_x, paste_y), feathered)
    base = Image.alpha_composite(base, layer)

    # Subtle drifting white sakura petals & monochrome 4-point sparkles in #0D1117 outer wings
    ss = 2
    ov = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for px, py, pr, prot, pa in [
        (110, 128, 9.5, -28, 175),
        (178, 296, 11.0, 36, 195),
        (246, 188, 8.5, -42, 155),
        (152, 392, 8.0, 18, 145),
        (1468, 122, 10.0, 24, 185),
        (1386, 286, 9.5, -36, 165),
        (1494, 376, 11.0, 44, 190),
        (1318, 176, 8.0, -18, 145),
    ]:
        draw_pil_petal(od, px * ss, py * ss, pr * ss, prot, (242, 244, 248, pa))

    for sx, sy, sr, sa in [(96, 214, 7, 170), (220, 86, 6, 155), (1410, 82, 7, 180), (1516, 232, 6, 165)]:
        draw_pil_sparkle(od, sx * ss, sy * ss, sr * ss, sr * 0.25 * ss, (242, 244, 248, sa))

    base = Image.alpha_composite(base, ov.resize((W, H), Image.Resampling.LANCZOS))

    out_path = os.path.join(assets_dir, "banner-naga.png")
    base.convert("RGB").save(out_path, format="PNG", optimize=True)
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


def build_sakura_tree_banner(assets_dir):
    """Build Banner 2 (Mid-Page Interlude — assets/banner-sakura-tree.svg, 900x184) in strict monochrome."""
    W, H = 900, 184

    main_bough = [
        (-12, 168, 28.0),
        (58, 134, 21.0),
        (134, 118, 16.5),
        (218, 102, 13.5),
        (308, 72, 10.5),
        (402, 86, 8.0),
        (492, 62, 5.4),
        (586, 48, 3.2),
        (666, 56, 1.6),
    ]
    upper_bough = [
        (194, 106, 9.0),
        (256, 58, 6.4),
        (332, 34, 4.2),
        (414, 26, 2.2),
        (476, 30, 1.1),
    ]
    mid_droop = [
        (372, 81, 6.8),
        (434, 118, 4.8),
        (506, 134, 3.0),
        (566, 128, 1.4),
    ]
    lower_spur = [
        (92, 128, 8.2),
        (168, 152, 5.6),
        (246, 156, 3.4),
        (312, 146, 1.6),
    ]
    far_twig = [
        (522, 58, 3.2),
        (578, 82, 2.2),
        (634, 96, 1.2),
    ]
    right_counter_twig = [
        (912, 36, 7.5),
        (848, 48, 4.8),
        (786, 42, 2.8),
        (728, 52, 1.3),
    ]

    # Back-layer subtle buds and blooms
    back_layer = [
        svg_sakura_blossom(236, 68, 9.5, rot_deg=-26, accent=ACCENT_MID, opacity=0.62),
        svg_sakura_blossom(352, 42, 8.8, rot_deg=34, accent=ACCENT_MID, opacity=0.58),
        svg_sakura_blossom(466, 72, 9.2, rot_deg=-14, accent=ACCENT_MID, opacity=0.64),
        svg_sakura_blossom(542, 126, 8.5, rot_deg=22, accent=ACCENT_MID, opacity=0.58),
        svg_sakura_blossom(184, 148, 8.5, rot_deg=-35, accent=ACCENT_MID, opacity=0.60),
        svg_sakura_bud(290, 44, 6.2, rot_deg=-36, opacity=0.72),
        svg_sakura_bud(424, 24, 5.8, rot_deg=54, opacity=0.74),
        svg_sakura_bud(612, 46, 5.6, rot_deg=68, opacity=0.76),
        svg_sakura_bud(662, 56, 5.2, rot_deg=82, opacity=0.78),
        svg_sakura_bud(312, 145, 5.5, rot_deg=76, opacity=0.74),
        svg_sakura_bud(742, 50, 5.4, rot_deg=-78, opacity=0.72),
    ]

    # Mid-layer blooms along forks
    mid_layer = [
        svg_sakura_blossom(138, 114, 12.2, rot_deg=18, accent=ACCENT_BRIGHT, opacity=0.86),
        svg_sakura_blossom(264, 62, 11.4, rot_deg=-22, accent=ACCENT_BRIGHT, opacity=0.86),
        svg_sakura_blossom(392, 84, 11.8, rot_deg=29, accent=ACCENT_BRIGHT, opacity=0.88),
        svg_sakura_blossom(486, 62, 11.0, rot_deg=-18, accent=ACCENT_BRIGHT, opacity=0.88),
        svg_sakura_blossom(446, 120, 10.2, rot_deg=42, accent=ACCENT_BRIGHT, opacity=0.84),
        svg_sakura_blossom(586, 50, 9.8, rot_deg=-28, accent=ACCENT_BRIGHT, opacity=0.85),
        svg_sakura_blossom(104, 130, 10.6, rot_deg=-12, accent=ACCENT_BRIGHT, opacity=0.84),
        svg_sakura_blossom(252, 152, 9.6, rot_deg=15, accent=ACCENT_BRIGHT, opacity=0.82),
        svg_sakura_blossom(818, 46, 11.0, rot_deg=-20, accent=ACCENT_BRIGHT, opacity=0.84),
        svg_sakura_blossom(772, 46, 8.6, rot_deg=32, accent=ACCENT_BRIGHT, opacity=0.78),
    ]

    # Hero foreground white blossoms
    hero_layer = [
        svg_sakura_blossom(314, 72, 15.2, rot_deg=12, accent=ACCENT_PURE, opacity=0.96),
        svg_sakura_blossom(214, 100, 14.2, rot_deg=-16, accent=ACCENT_PURE, opacity=0.95),
        svg_sakura_blossom(336, 36, 12.6, rot_deg=28, accent=ACCENT_PURE, opacity=0.93),
        svg_sakura_blossom(518, 60, 13.0, rot_deg=-30, accent=ACCENT_PURE, opacity=0.94),
        svg_sakura_blossom(162, 112, 13.4, rot_deg=40, accent=ACCENT_PURE, opacity=0.93),
        svg_sakura_blossom(504, 134, 11.4, rot_deg=8, accent=ACCENT_PURE, opacity=0.91),
        svg_sakura_blossom(858, 46, 13.0, rot_deg=16, accent=ACCENT_PURE, opacity=0.92),
    ]

    # Delicate drifting white petals floating across the wide negative space
    drifting = [
        (562, 96, 5.0, 32, 0.72),
        (618, 132, 4.6, -24, 0.68),
        (658, 86, 5.4, 48, 0.78),
        (694, 142, 4.2, -38, 0.62),
        (728, 104, 5.6, 18, 0.74),
        (764, 138, 4.0, -52, 0.56),
        (798, 92, 5.0, 36, 0.68),
        (834, 126, 4.8, -18, 0.62),
        (868, 94, 4.4, 54, 0.52),
        (644, 34, 4.0, -40, 0.54),
        (688, 28, 3.6, 26, 0.44),
        (368, 148, 4.6, 34, 0.64),
        (288, 118, 4.4, -30, 0.60),
        (434, 54, 4.2, 22, 0.58),
        (194, 44, 4.2, -22, 0.52),
        (114, 62, 3.8, 38, 0.46),
        (74, 162, 4.2, -44, 0.48),
        (746, 164, 3.8, 40, 0.36),
        (816, 158, 4.2, -26, 0.34),
    ]
    petals_svg = [svg_sakura_petal(px, py, pr, prot, pop) for px, py, pr, prot, pop in drifting]

    tree_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" fill="none">
  <defs>
    <clipPath id="sakuraTreeClip">
      <rect x="0" y="0" width="{W}" height="{H}" rx="8"/>
    </clipPath>
    <radialGradient id="inkMistLeft" cx="30%" cy="48%" r="42%">
      <stop offset="0%" stop-color="#1A202C" stop-opacity="0.58"/>
      <stop offset="55%" stop-color="#121721" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{CANVAS_BG}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="inkMistRight" cx="84%" cy="32%" r="28%">
      <stop offset="0%" stop-color="#191F2A" stop-opacity="0.44"/>
      <stop offset="100%" stop-color="{CANVAS_BG}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="horizonLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{CANVAS_BG}" stop-opacity="0"/>
      <stop offset="18%" stop-color="{BORDER_COLOR}" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="{ACCENT_MID}" stop-opacity="0.30"/>
      <stop offset="82%" stop-color="{BORDER_COLOR}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{CANVAS_BG}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="edgeFadeL" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{CANVAS_BG}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{CANVAS_BG}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="edgeFadeR" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{CANVAS_BG}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{CANVAS_BG}" stop-opacity="1"/>
    </linearGradient>
    <linearGradient id="edgeFadeT" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{CANVAS_BG}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{CANVAS_BG}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="edgeFadeB" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{CANVAS_BG}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{CANVAS_BG}" stop-opacity="1"/>
    </linearGradient>
  </defs>

  <rect x="0" y="0" width="{W}" height="{H}" fill="{CANVAS_BG}"/>
  <g clip-path="url(#sakuraTreeClip)">
    <rect x="0" y="0" width="{W}" height="{H}" fill="url(#inkMistLeft)"/>
    <rect x="0" y="0" width="{W}" height="{H}" fill="url(#inkMistRight)"/>
    <line x1="20" y1="168" x2="880" y2="168" stroke="url(#horizonLine)" stroke-width="1"/>

    {svg_tapered_bough(lower_spur)}
    {svg_tapered_bough(mid_droop)}
    {svg_tapered_bough(upper_bough)}
    {svg_tapered_bough(far_twig)}
    {svg_tapered_bough(right_counter_twig)}
    {svg_tapered_bough(main_bough)}

    {"".join(back_layer)}
    {"".join(mid_layer)}
    {"".join(hero_layer)}
    {"".join(petals_svg)}

    <rect x="0" y="0" width="46" height="{H}" fill="url(#edgeFadeL)"/>
    <rect x="{W - 46}" y="0" width="46" height="{H}" fill="url(#edgeFadeR)"/>
    <rect x="0" y="0" width="{W}" height="12" fill="url(#edgeFadeT)"/>
    <rect x="0" y="{H - 12}" width="{W}" height="12" fill="url(#edgeFadeB)"/>
  </g>
</svg>'''
    save_svg(os.path.join(assets_dir, "banner-sakura-tree.svg"), tree_svg)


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
        description="Deterministically build Radim (fawk-qp) monochrome Obsidian x Echidna x Sakura x Naga assets."
    )
    parser.add_argument("--assets-dir", default=DEFAULT_ASSETS_DIR, help="Output assets directory.")
    parser.add_argument("--echidna-art", default=None, help="Optional Echidna source artwork path.")
    parser.add_argument("--naga-source", default=None, help="Optional Naga source artwork path.")
    parser.add_argument(
        "--naga-mode",
        choices=("mono", "color"),
        default="mono",
        help="Render bottom Naga banner in high-contrast monochrome (default) or original neon color.",
    )
    parser.add_argument("--gql-json", default=DEFAULT_GQL_JSON, help="Path to GraphQL telemetry JSON snapshot.")
    parser.add_argument("--refresh-gql", action="store_true", help="Refresh GraphQL telemetry via gh CLI before building.")
    args = parser.parse_args()

    os.makedirs(args.assets_dir, exist_ok=True)
    if args.refresh_gql:
        refresh_gql_snapshot(args.gql_json)

    build_echidna_hero_banner(args.assets_dir, echidna_art_path=args.echidna_art)
    build_sakura_tree_banner(args.assets_dir)
    build_naga_footer_banner(args.assets_dir, naga_mode=args.naga_mode, naga_source=args.naga_source)
    build_divider_svg(args.assets_dir)
    build_telemetry_and_showcase(args.assets_dir, args.gql_json)


if __name__ == "__main__":
    main()
