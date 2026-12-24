import bisect
import json
import math
import os
import subprocess
import sys
import time
import cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LAYOUT_JSON = "/tmp/song3_layout.json"
VIDEO_BG = "/tmp/song3_h264.mp4"
AUDIO_SRC = "/tmp/song3_audio.bin"
INTER = "/working_dir/c_d801f251b158acea/artifacts/file_generation/ttl=63d/intermediate"
OUT_MP4 = "/working_dir/c_d801f251b158acea/artifacts/file_generation/ttl=63d/output/zendo_ojisan_play.mp4"

W, H = 854, 480
SX, SY = W / 1280.0, H / 720.0
FPS = 24
PI = math.pi
JL = 560.0

# Colors (RGB 0..1)
def hex_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)

WH = hex_rgb("#ffffff")
DK = hex_rgb("#090d16")
CY = hex_rgb("#4db8ff")
ROSE = hex_rgb("#ff5d52")
MINT = hex_rgb("#4db8ff")
GOLD = hex_rgb("#ffd23f")
KEY_COLS = [hex_rgb("#4fe08f"), ROSE, MINT, hex_rgb("#b99aff")]
DIR_COLS = [ROSE, GOLD, hex_rgb("#4fe08f"), MINT]
LANES = ["d", "f", "j", "k"]
TITLES = {"T": "TRACE", "K": "KEYS", "D": "DRUM", "A": "ROULETTE", "M": "KEYS + SPACE", "B": "DRUM + SPACE"}

def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)

# Load AI-generated UI sprites as Cairo ImageSurfaces (premultiplied ARGB32)
_KEEP_BUFS = []
def pil_to_cairo(im: Image.Image) -> cairo.ImageSurface:
    im = im.convert("RGBA")
    arr = np.array(im, dtype=np.uint8)
    # Premultiply alpha & convert RGBA -> BGRA (little-endian ARGB32)
    a = arr[:, :, 3:4].astype(np.float32) / 255.0
    bgra = np.empty_like(arr)
    bgra[:, :, 0] = (arr[:, :, 2] * a[:, :, 0]).astype(np.uint8)
    bgra[:, :, 1] = (arr[:, :, 1] * a[:, :, 0]).astype(np.uint8)
    bgra[:, :, 2] = (arr[:, :, 0] * a[:, :, 0]).astype(np.uint8)
    bgra[:, :, 3] = arr[:, :, 3]
    bgra = np.ascontiguousarray(bgra)
    surf = cairo.ImageSurface.create_for_data(bgra, cairo.FORMAT_ARGB32, im.width, im.height)
    _KEEP_BUFS.append(bgra)
    return surf

UI_ROULETTE = pil_to_cairo(Image.open(f"{INTER}/ui_roulette.webp"))
UI_MASH = pil_to_cairo(Image.open(f"{INTER}/ui_mash.webp"))
UI_BURST = pil_to_cairo(Image.open(f"{INTER}/ui_burst.webp"))
UI_KEYS_FRAME = pil_to_cairo(Image.open(f"{INTER}/ui_keys_frame.webp"))
UI_ORB_F = pil_to_cairo(Image.open(f"{INTER}/ui_orb_f.webp"))
UI_ORB_J = pil_to_cairo(Image.open(f"{INTER}/ui_orb_j.webp"))
UI_NOTES = [
    pil_to_cairo(Image.open(f"{INTER}/ui_note_d.webp")),
    pil_to_cairo(Image.open(f"{INTER}/ui_note_f.webp")),
    pil_to_cairo(Image.open(f"{INTER}/ui_note_j.webp")),
    pil_to_cairo(Image.open(f"{INTER}/ui_note_k.webp")),
]
UI_NOTE_SPACE = pil_to_cairo(Image.open(f"{INTER}/ui_note_space.webp"))
UI_RETICLE = pil_to_cairo(Image.open(f"{INTER}/ui_reticle.webp"))
UI_JUST = pil_to_cairo(Image.open(f"{INTER}/ui_just.webp"))
STATIC_BUF_COUNT = len(_KEEP_BUFS)

def draw_sprite_rect(ctx, surf, x, y, w, h, alpha=1.0, rot=0.0, centered=False, additive=False):
    if alpha <= 0.01:
        return
    sw, sh = surf.get_width(), surf.get_height()
    ctx.save()
    if additive:
        ctx.set_operator(cairo.OPERATOR_ADD)
    if centered:
        ctx.translate(x, y)
        if rot != 0.0:
            ctx.rotate(rot)
        ctx.scale(w / sw, h / sh)
        ctx.set_source_surface(surf, -sw / 2.0, -sh / 2.0)
    else:
        ctx.translate(x, y)
        ctx.scale(w / sw, h / sh)
        ctx.set_source_surface(surf, 0, 0)
    if alpha < 0.99:
        ctx.paint_with_alpha(alpha)
    else:
        ctx.paint()
    ctx.restore()

# Font cache + text surface cache for ultra-fast crisp ShiftFace & Mincho text
FONT_CACHE = {}
TEXT_CACHE = {}
SHIFT_PATH = "/tmp/ShiftFace.ttf"
JP_PATH = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

def get_font(size_px, jp=False):
    key = (int(round(size_px)), jp)
    if key not in FONT_CACHE:
        FONT_CACHE[key] = ImageFont.truetype(JP_PATH if jp else SHIFT_PATH, max(8, key[0]))
    return FONT_CACHE[key]

def get_text_surf(text, size_1280, rgb, jp=False, shadow=False):
    sz = int(round(size_1280 * SY))
    col255 = (int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255))
    key = (text, sz, col255, jp, shadow)
    if key in TEXT_CACHE:
        return TEXT_CACHE[key]
    font = get_font(sz, jp)
    bbox = font.getbbox(text)
    tw = max(2, bbox[2] - bbox[0])
    th = max(2, bbox[3] - bbox[1])
    pad = 8 if shadow else 3
    im = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    if shadow:
        draw.text((pad - bbox[0], pad - bbox[1] + 2), text, font=font, fill=(0, 0, 0, 200))
    draw.text((pad - bbox[0], pad - bbox[1]), text, font=font, fill=(*col255, 255))
    surf = pil_to_cairo(im)
    if len(TEXT_CACHE) > 800:
        TEXT_CACHE.clear()
        del _KEEP_BUFS[STATIC_BUF_COUNT:]
    TEXT_CACHE[key] = (surf, im.width, im.height)
    return surf, im.width, im.height

def draw_text(ctx, x, y, text, size_1280, rgb, align="center", jp=False, shadow=False, alpha=1.0, scale=1.0):
    if not text or alpha <= 0.01:
        return
    surf, iw, ih = get_text_surf(str(text), size_1280, rgb, jp=jp, shadow=shadow)
    # Draw in pixel coordinates (undo SX/SY scaling so text stays razor sharp)
    px = x * SX
    py = y * SY
    ctx.save()
    ctx.identity_matrix()
    ctx.translate(px, py)
    if scale != 1.0:
        ctx.scale(scale, scale)
    if align == "center":
        ox = -iw / 2.0
    elif align == "right":
        ox = -iw
    else:
        ox = 0.0
    oy = -ih / 2.0
    ctx.set_source_surface(surf, ox, oy)
    if alpha < 0.99:
        ctx.paint_with_alpha(alpha)
    else:
        ctx.paint()
    ctx.restore()

# Cairo drawing helpers (1280x720 logical coordinates)
def path_rr(ctx, x, y, w, h, r):
    r = max(0.0, min(r, w / 2.0, h / 2.0))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -PI / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, PI / 2)
    ctx.arc(x + r, y + h - r, r, PI / 2, PI)
    ctx.arc(x + r, y + r, r, PI, 3 * PI / 2)
    ctx.close_path()

def fill_stroke_rr(ctx, x, y, w, h, r, fill=None, stroke=None, lw=1.2):
    path_rr(ctx, x, y, w, h, r)
    if fill is not None:
        if isinstance(fill, cairo.Pattern):
            ctx.set_source(fill)
        else:
            ctx.set_source_rgba(*fill)
        if stroke is not None:
            ctx.fill_preserve()
        else:
            ctx.fill()
    if stroke is not None:
        ctx.set_source_rgba(*stroke)
        ctx.set_line_width(lw)
        ctx.stroke()

def draw_arc(ctx, x, y, r, fill=None, stroke=None, lw=1.5, a0=0.0, a1=2 * PI):
    ctx.new_path()
    ctx.arc(x, y, max(0.5, r), a0, a1)
    if fill is not None:
        if isinstance(fill, cairo.Pattern):
            ctx.set_source(fill)
        else:
            ctx.set_source_rgba(*fill)
        if stroke is not None:
            ctx.fill_preserve()
        else:
            ctx.fill()
    if stroke is not None:
        ctx.set_source_rgba(*stroke)
        ctx.set_line_width(lw)
        ctx.stroke()

def draw_glass_rect(ctx, blur_surf, x, y, w, h, r, tint=0.58, edge=0.38):
    ctx.save()
    path_rr(ctx, x, y, w, h, r)
    ctx.clip()
    # Blurred video backdrop
    ctx.save()
    ctx.identity_matrix()
    ctx.set_source_surface(blur_surf, 0, 0)
    ctx.paint()
    ctx.restore()
    # Dark obsidian tint
    ctx.set_source_rgba(*DK, tint)
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    # Specular glass gradient
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0.0, 1, 1, 1, 0.14)
    g.add_color_stop_rgba(0.32, 1, 1, 1, 0.04)
    g.add_color_stop_rgba(0.75, 0.3, 0.72, 1.0, 0.04)
    g.add_color_stop_rgba(1.0, 0, 0, 0, 0.16)
    ctx.set_source(g)
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    ctx.restore()
    if edge > 0:
        path_rr(ctx, x, y, w, h, r)
        ctx.set_source_rgba(1, 1, 1, edge)
        ctx.set_line_width(1.4)
        ctx.stroke()

def draw_glass_disc(ctx, blur_surf, cx, cy, r, tint=0.56, edge=0.28):
    ctx.save()
    ctx.new_path()
    ctx.arc(cx, cy, r, 0, 2 * PI)
    ctx.clip()
    ctx.save()
    ctx.identity_matrix()
    ctx.set_source_surface(blur_surf, 0, 0)
    ctx.paint()
    ctx.restore()
    ctx.set_source_rgba(*DK, tint)
    ctx.rectangle(cx - r, cy - r, r * 2, r * 2)
    ctx.fill()
    ctx.restore()
    if edge > 0:
        draw_arc(ctx, cx, cy, r, None, (1, 1, 1, edge), 1.4)

def draw_brackets(ctx, x, y, w, h, ln, rgb, alpha=1.0, lw=2.0):
    ctx.save()
    ctx.set_source_rgba(*rgb, alpha)
    ctx.set_line_width(lw)
    for pts in [
        [(x, y + ln), (x, y), (x + ln, y)],
        [(x + w - ln, y), (x + w, y), (x + w, y + ln)],
        [(x, y + h - ln), (x, y + h), (x + ln, y + h)],
        [(x + w - ln, y + h), (x + w, y + h), (x + w, y + h - ln)],
    ]:
        ctx.move_to(*pts[0]); ctx.line_to(*pts[1]); ctx.line_to(*pts[2])
    ctx.stroke()
    ctx.restore()

def draw_neon_note(ctx, x, y, w, h, r, rgb, label, fs, is_space=False, alpha=1.0, lane_idx=-1):
    ctx.save()
    sp = UI_NOTE_SPACE if is_space else (UI_NOTES[lane_idx] if 0 <= lane_idx < 4 else None)
    if sp is not None:
        fill_stroke_rr(ctx, x - 3, y - 3, w + 6, h + 6, r + 2, (*rgb, 0.22 * alpha))
        draw_sprite_rect(ctx, sp, x - 5, y - 4, w + 10, h + 8, alpha=alpha)
        draw_text(ctx, x + w / 2, y + h / 2 + 1, label, fs, WH, shadow=True, alpha=alpha)
    else:
        fill_stroke_rr(ctx, x - 3, y - 3, w + 6, h + 6, r + 2, (*rgb, 0.25 * alpha))
        g = cairo.LinearGradient(x, y, x, y + h)
        g.add_color_stop_rgba(0, 1, 1, 1, alpha)
        g.add_color_stop_rgba(0.24, *rgb, alpha)
        g.add_color_stop_rgba(1, *rgb, alpha)
        fill_stroke_rr(ctx, x, y, w, h, r, g, (0.03, 0.05, 0.08, alpha), 1.6)
        draw_text(ctx, x + w / 2, y + h / 2 + 1, label, fs, DK, alpha=alpha)
    ctx.restore()

def draw_keycap(ctx, x, y, w, h, r, rgb, label, fs, p, alpha=1.0):
    ctx.save()
    dy = p * 3.0
    fill_stroke_rr(ctx, x, y + 4, w, h, r, (0.02, 0.03, 0.06, 0.6 * alpha))
    if p > 0.05:
        fill_stroke_rr(ctx, x - 4, y + dy - 4, w + 8, h + 8, r + 3, (*rgb, 0.32 * p * alpha))
    g = cairo.LinearGradient(x, y + dy, x, y + dy + h)
    if p > 0.05:
        g.add_color_stop_rgba(0, 1, 1, 1, (0.35 + 0.55 * p) * alpha)
        g.add_color_stop_rgba(0.35, *rgb, (0.45 + 0.5 * p) * alpha)
        g.add_color_stop_rgba(1, *rgb, (0.2 + 0.65 * p) * alpha)
    else:
        g.add_color_stop_rgba(0, 1, 1, 1, 0.12 * alpha)
        g.add_color_stop_rgba(1, 0.04, 0.06, 0.12, 0.62 * alpha)
    scol = (*WH, 0.95 * alpha) if p > 0.1 else (*rgb, 0.68 * alpha)
    fill_stroke_rr(ctx, x, y + dy, w, h, r, g, scol, 2.0 if p > 0.1 else 1.4)
    fill_stroke_rr(ctx, x + w * 0.22, y + dy + h - 6, w * 0.56, 3, 1.5, (*rgb, (0.55 + 0.45 * p) * alpha))
    draw_text(ctx, x + w / 2, y + dy + h / 2 - 1, label, fs, DK if p > 0.35 else WH, alpha=alpha)
    ctx.restore()

def draw_arrow(ctx, x, y, r, d, rgb, edge=None, lw=3.0, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate([PI, PI / 2, -PI / 2, 0.0][d])
    pts = [(1, 0), (0.04, -0.94), (0.04, -0.36), (-0.92, -0.36), (-0.92, 0.36), (0.04, 0.36), (0.04, 0.94)]
    ctx.new_path()
    ctx.move_to(pts[0][0] * r, pts[0][1] * r)
    for a, b in pts[1:]:
        ctx.line_to(a * r, b * r)
    ctx.close_path()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if edge is not None:
        ctx.set_source_rgba(*edge, alpha)
        ctx.set_line_width(lw)
        ctx.stroke_preserve()
    g = cairo.LinearGradient(-r, -r, r, r)
    g.add_color_stop_rgba(0, 1, 1, 1, alpha)
    g.add_color_stop_rgba(0.28, *rgb, alpha)
    g.add_color_stop_rgba(1, *rgb, alpha)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()

def draw_ripple(ctx, x, y, g, rgb, r0, r1, alpha=1.0):
    if g <= 0.005:
        return
    u = 1.0 - g * g
    # AI-generated prismatic hit burst sprite (additive blend!)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.translate(x, y)
    ctx.rotate(u * 0.55)
    sz = (r0 * 1.5 + (r1 - r0) * 1.75 * u) * 2.0
    s = sz / UI_BURST.get_width()
    ctx.scale(s, s)
    ctx.set_source_surface(UI_BURST, -UI_BURST.get_width() / 2.0, -UI_BURST.get_height() / 2.0)
    ctx.paint_with_alpha(min(1.0, g * 1.1) * alpha)
    ctx.restore()
    draw_arc(ctx, x, y, r0 + (r1 - r0) * u, None, (*rgb, g * 0.92 * alpha), 1.5 + 3.5 * g)

def flight(e, u):
    s = e["wave"] * math.sin(u * 2.0 * PI * e["turns"]) * min(1.0, u * 2.5)
    d = 470.0 * u
    return (e["tx"] + e["dx"] * d - e["dy"] * s, e["ty"] + e["dy"] * d + e["dx"] * s)

# Load layout
with open(LAYOUT_JSON, "r", encoding="utf-8") as f:
    DATA = json.load(f)

PARTS = DATA["parts"]
CUTS = DATA["cuts"]
BEATS = DATA["beats"]
CHART = DATA["chart"]
LEAD = DATA["lead"]
OUT_T = DATA["out"]
BEAT_SEC = DATA["beat"]
DURATION = DATA["len"]

for e in CHART:
    e["ok"] = False
    e["done"] = False
    e["holding"] = False
    e["broken"] = False
    e["n"] = 0
    e["tick"] = 0
    e["last"] = -1e9
    e["at"] = e["t"]

SPECIAL = [e for e in CHART if e["d"] > 0]
CHART_T = [e["t"] for e in CHART]

def key_of(e):
    if e["m"] == 1:
        return "space"
    if e["m"] == 4:
        return "f" if e["j"] == 1 else "j"
    return LANES[e["j"]]

def is_trace(e):
    k = max(0, bisect.bisect_right(CUTS, e["t"]) - 1)
    return PARTS[k][1] == "T" and e["m"] == 0

# Gameplay simulation state (AUTO HARD)
chain = 0
points = 0
gauge = 0.0
bump = 0.0
when = -1.0
last_j = ""
pressed = {}

def mult():
    return 4 if chain >= 30 else 2 if chain >= 10 else 1

def do_hit(e, t):
    global chain, points, gauge, bump, when, last_j
    e["ok"] = True
    e["at"] = t
    if e["d"] > 0:
        e["holding"] = True
    else:
        e["done"] = True
    chain += 1
    points += 100 * mult()
    gauge = min(1.0, gauge + 0.008)
    bump = 1.0
    when = t
    last_j = "JUST"

def do_mash(e, t, now_ms):
    global chain, points, bump
    e["n"] += 1
    e["last"] = now_ms
    chain += 1
    points += 50 * mult()
    bump = 0.7

# Open video capture & ffmpeg writer
cap = cv2.VideoCapture(VIDEO_BG)
vid_fps = cap.get(cv2.CAP_PROP_FPS) or 20.0

TOTAL_FRAMES = int(round(DURATION * FPS))
ffmpeg_cmd = [
    "ffmpeg", "-y", "-v", "warning",
    "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
    "-i", AUDIO_SRC,
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "libx264", "-preset", "fast",
    "-b:v", "330k", "-maxrate", "460k", "-bufsize", "920k",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "96k", "-ar", "48000",
    "-shortest", "-movflags", "+faststart",
    OUT_MP4
]
ff = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)

# Pre-allocate reusable BGRA buffer & Cairo surface
frame_bgra = np.zeros((H, W, 4), dtype=np.uint8)
blur_bgra = np.zeros((H, W, 4), dtype=np.uint8)

cur_vid_idx = -1
cur_vid_bgr = np.zeros((H, W, 3), dtype=np.uint8)
cur_blur_bgr = np.zeros((H, W, 3), dtype=np.uint8)

t_start = time.time()
adv_ptr = 0

for f in range(TOTAL_FRAMES):
    t = f / FPS
    now_ms = t * 1000.0
    dt = 1.0 / FPS
    bump *= math.exp(-dt * 14.0)

    # 1. Advance AUTO HARD simulation
    while adv_ptr < len(CHART) and CHART[adv_ptr]["t"] <= t + 0.0001:
        e = CHART[adv_ptr]
        adv_ptr += 1
        if e["done"] or e["m"] == 5:
            continue
        pressed[key_of(e)] = now_ms
        do_hit(e, e["t"])

    for e in SPECIAL:
        if e["t"] > t:
            break
        if e["m"] == 5:
            if e["done"]:
                continue
            while e["n"] * 0.1014 <= min(t - e["t"], e["d"] - 0.02):
                do_mash(e, t, now_ms)
            if t > e["t"] + e["d"]:
                e["done"] = True
                e["at"] = t
                if e["n"]:
                    e["ok"] = True
                    gauge = min(1.0, gauge + 0.02)
        elif e["holding"]:
            q = int(math.floor((min(t, e["t"] + e["d"]) - e["t"]) / 0.2027))
            if q > e["tick"]:
                points += 20 * (q - e["tick"]) * mult()
                e["tick"] = q
            if t >= e["t"] + e["d"]:
                e["holding"] = False
                e["done"] = True

    # 2. Fetch video frame corresponding to t
    target_vidx = int(t * vid_fps)
    while cur_vid_idx < target_vidx:
        ret, fr = cap.read()
        if not ret:
            break
        cur_vid_idx += 1
        if cur_vid_idx == target_vidx:
            resized = cv2.resize(fr, (W, H), interpolation=cv2.INTER_LINEAR)
            # Subtle brightness/contrast polish matching CSS video filter
            cur_vid_bgr = np.clip(resized.astype(np.float32) * 0.86, 0, 255).astype(np.uint8)
            small = cv2.resize(cur_vid_bgr, (160, 90), interpolation=cv2.INTER_AREA)
            small_b = cv2.GaussianBlur(small, (7, 7), 2.5)
            cur_blur_bgr = cv2.resize(small_b, (W, H), interpolation=cv2.INTER_LINEAR)

    frame_bgra[:, :, :3] = cur_vid_bgr
    frame_bgra[:, :, 3] = 255
    blur_bgra[:, :, :3] = cur_blur_bgr
    blur_bgra[:, :, 3] = 255

    surf = cairo.ImageSurface.create_for_data(frame_bgra, cairo.FORMAT_ARGB32, W, H)
    blur_surf = cairo.ImageSurface.create_for_data(blur_bgra, cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.scale(SX, SY)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)

    # 3. Render Neo-Chrome Arcade UI
    k = max(0, bisect.bisect_right(CUTS, t + LEAD) - 1)
    m = PARTS[k][1]
    nxt = PARTS[k + 1] if k + 1 < len(PARTS) else None
    show = (1.0 if k == 0 else smooth((t - CUTS[k] + LEAD) / 0.14)) * (1.0 - smooth((t - nxt[0] + OUT_T) / 0.14) if nxt else 1.0)
    for e in SPECIAL:
        if e["m"] == 5 and e["t"] - 0.3 < t < e["t"] + e["d"] + 0.1:
            show *= 1.0 - smooth((t - e["t"] + 0.3) / 0.16)

    bidx = max(0, bisect.bisect_right(BEATS, t) - 1)
    bspan = BEAT_SEC if bidx == len(BEATS) - 1 else (BEATS[bidx + 1] - BEATS[bidx])
    phase = ((t - BEATS[bidx]) / max(0.01, bspan) + 3.0) % 1.0
    beat_pulse = (1.0 - phase) ** 3

    lo = bisect.bisect_left(CHART_T, t - 0.25)
    hi = bisect.bisect_right(CHART_T, t + 0.95)
    ev = [e for e in CHART[lo:hi] if e["m"] != 5 and e["t"] >= CUTS[k] and (not nxt or e["t"] < nxt[0])]

    def is_hit(e): return e["t"] <= t + 0.0001
    def is_live(e): return not is_hit(e)
    def after_g(e): return max(0.0, 1.0 - (t - e["t"]) / 0.22) if is_hit(e) else 0.0
    def push_p(c): return max(0.0, 1.0 - (now_ms - pressed.get(c, -1e9)) / 120.0)

    # Top & bottom HUD gradients
    g_top = cairo.LinearGradient(0, 0, 0, 136)
    g_top.add_color_stop_rgba(0, 0.02, 0.03, 0.06, 0.68); g_top.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g_top); ctx.rectangle(0, 0, 1280, 136); ctx.fill()
    g_bot = cairo.LinearGradient(0, 590, 0, 720)
    g_bot.add_color_stop_rgba(0, 0, 0, 0, 0); g_bot.add_color_stop_rgba(1, 0.02, 0.03, 0.06, 0.72)
    ctx.set_source(g_bot); ctx.rectangle(0, 590, 1280, 130); ctx.fill()

    # ===== KEYS / KEYS+SPACE =====
    if (m == "K" or m == "M") and show > 0.02:
        def keyX(j): return 640.0 + (j - 1.5) * 119.0 + ((-56.0 if j < 2 else 56.0) if m == "M" else 0.0)
        l, r = keyX(0) - 64, keyX(3) + 64
        Wlane = r - l
        draw_glass_rect(ctx, blur_surf, l, -20, Wlane, 672, 18, 0.68 * show, 0.42 * show)
        rg = cairo.LinearGradient(0, 0, 0, 652)
        rg.add_color_stop_rgba(0, *CY, 0.55 * show); rg.add_color_stop_rgba(0.55, 1, 1, 1, 0.85 * show); rg.add_color_stop_rgba(1, *ROSE, 0.7 * show)
        ctx.set_source(rg); ctx.rectangle(l, 0, 3, 652); ctx.fill(); ctx.rectangle(r - 3, 0, 3, 652); ctx.fill()

        cols = [{"x": keyX(j), "c": KEY_COLS[j], "s": "DFJK"[j], "key": LANES[j], "j": j, "sp": False} for j in range(4)]
        if m == "M":
            cols.append({"x": 640.0, "c": WH, "s": "SPACE", "key": "space", "j": -1, "sp": True})
        xs = sorted(q["x"] for q in cols)
        ctx.set_source_rgba(1, 1, 1, 0.14 * show)
        for i in range(1, len(xs)):
            ctx.rectangle((xs[i] + xs[i - 1]) / 2.0, 0, 1, 648); ctx.fill()
        for q in range(4):
            y = JL - (q + 1 - phase) * 545.0 * BEAT_SEC
            if y > 0:
                ctx.set_source_rgba(1, 1, 1, (0.22 if q == 0 else 0.11) * show)
                ctx.rectangle(l + 4, y, Wlane - 8, 1.5 if q == 0 else 1.0); ctx.fill()
        # 2K Pro Chrome Highway Frame
        fw = Wlane / 0.72
        fh = 700.0
        draw_sprite_rect(ctx, UI_KEYS_FRAME, 640.0 - fw / 2.0, -18.0, fw, fh, alpha=0.95 * show)
        # Judgement rail glow accent
        jg = cairo.LinearGradient(l, JL, r, JL)
        jg.add_color_stop_rgba(0, *CY, 0.78 * show); jg.add_color_stop_rgba(0.5, 1, 1, 1, 0.92 * show); jg.add_color_stop_rgba(1, *ROSE, 0.78 * show)
        ctx.set_source(jg); ctx.rectangle(l + 2, JL - 1.5, Wlane - 4, 3); ctx.fill()

        for q in cols:
            mine = [e for e in ev if (e["m"] == 1 if q["sp"] else (e["m"] == 0 and e["j"] == q["j"]))]
            gval = max([0.0] + [after_g(e) for e in mine])
            pval = max(gval, push_p(q["key"]))
            nw = 106 if q["sp"] else 104
            # Hold notes
            for e in SPECIAL:
                if (e["m"] == 1 if q["sp"] else (e["m"] == 0 and e["j"] == q["j"])) and e["t"] - t < 1.05 and e["t"] + e["d"] > t and e["t"] >= CUTS[k]:
                    y1 = JL if e["t"] < t else JL - 545.0 * (e["t"] - t)
                    y0 = max(-10.0, JL - 545.0 * (e["t"] + e["d"] - t))
                    hh = max(6.0, y1 - y0)
                    fill_stroke_rr(ctx, q["x"] - nw / 2 + 4, y0, nw - 8, hh, 10, (*q["c"], (0.65 if e["holding"] else 0.34) * show), (*(WH if e["holding"] else q["c"]), 0.95 * show), 2.2 if e["holding"] else 1.5)
                    fill_stroke_rr(ctx, q["x"] - nw * 0.16, y0 + 4, nw * 0.32, max(2, hh - 8), 4, (1, 1, 1, (0.55 if e["holding"] else 0.24) * show))
                    draw_text(ctx, q["x"], max(y0 + 26, min(y1 - 30, JL - 34)), q["s"], 28, DK if e["holding"] else WH, alpha=show)
                    if e["holding"]:
                        pval = 1.0
                        draw_ripple(ctx, q["x"], JL, 0.52 if ((t * 4.9) % 1.0) < 0.5 else 0.28, WH, 30, 62, show)
            if pval > 0.02:
                lg = cairo.LinearGradient(0, JL - 280, 0, JL)
                lg.add_color_stop_rgba(0, *q["c"], 0); lg.add_color_stop_rgba(0.65, *q["c"], 0.16 * pval * show); lg.add_color_stop_rgba(1, *q["c"], 0.45 * pval * show)
                ctx.set_source(lg); ctx.rectangle(q["x"] - 58, JL - 280, 116, 280); ctx.fill()
            for e in mine:
                if is_live(e):
                    y = JL - 545.0 * (e["t"] - t)
                    if -24 <= y <= 640:
                        if e["m"] == 1:
                            draw_neon_note(ctx, q["x"] - nw / 2, y - 15, nw, 30, 8, WH, "SPACE", 20, True, show, -1)
                        else:
                            draw_neon_note(ctx, q["x"] - nw / 2, y - 18, nw, 36, 10, q["c"], q["s"], 28, False, show, q["j"])
            draw_keycap(ctx, q["x"] - nw / 2, JL + 15, nw, 56, 11, q["c"], q["s"], 23 if q["sp"] else 33, pval, show)
            draw_ripple(ctx, q["x"], JL, gval, q["c"], 18, 58, show)

    # ===== DRUM / DRUM+SPACE =====
    if (m == "D" or m == "B") and show > 0.02:
        dy = 346.0 if m == "B" else 366.0
        hx, sy, HH = 227.0, dy + 104.0, 66.0
        low = sy + 34.0 if m == "B" else dy + HH
        draw_glass_rect(ctx, blur_surf, -20, dy - HH, 1320, low - dy + HH, 0, 0.66 * show, 0.35 * show)
        rg = cairo.LinearGradient(0, 0, 1280, 0)
        rg.add_color_stop_rgba(0, *ROSE, show); rg.add_color_stop_rgba(0.2, 1, 1, 1, 0.8 * show); rg.add_color_stop_rgba(0.8, *CY, 0.68 * show); rg.add_color_stop_rgba(1, 1, 1, 1, 0.2 * show)
        ctx.set_source(rg); ctx.rectangle(0, dy - HH, 1280, 2.5); ctx.fill(); ctx.rectangle(0, low - 2.5, 1280, 2.5); ctx.fill()
        if m == "B":
            ctx.set_source_rgba(1, 1, 1, 0.22 * show); ctx.rectangle(0, dy + HH + 3, 1280, 1.5); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.16 * show)
        for q in range(5):
            bx = hx + (q + 1 - phase) * 1080.0 * BEAT_SEC
            if bx < 1280:
                ctx.rectangle(bx, dy - HH + 2, 1, low - dy + HH - 4); ctx.fill()
        hits_d = [e for e in ev if e["m"] == 4 and after_g(e) > 0]
        h_last = hits_d[-1] if hits_d else None
        gval = after_g(h_last) if h_last else 0.0
        dcol = ROSE if (h_last and h_last["j"] == 1) else MINT
        sg = max([0.0] + [after_g(e) for e in ev if e["m"] == 1])
        sp = max(sg, push_p("space"))
        draw_arc(ctx, hx, dy, 50, (*dcol, 0.48 * gval * show) if gval > 0 else (0.04, 0.06, 0.11, 0.72 * show), (1, 1, 1, 0.55 * show), 2.0)
        rsz_d = 126.0 + gval * 14.0
        draw_sprite_rect(ctx, UI_RETICLE, hx, dy, rsz_d, rsz_d, alpha=0.95 * show, rot=t * 1.4, centered=True)
        if m == "B":
            draw_keycap(ctx, hx - 52, sy - 20, 104, 40, 9, WH, "SPACE", 19, sp, show)
        kf = gval if (h_last and h_last["j"] == 1) else 0.0
        kj = gval if (h_last and h_last["j"] != 1) else 0.0
        draw_keycap(ctx, 56 - 27, dy - 27, 54, 54, 11, ROSE, "F", 30, kf, show)
        draw_keycap(ctx, 120 - 27, dy - 27, 54, 54, 11, MINT, "J", 30, kj, show)
        if m == "B":
            draw_text(ctx, 88, sy + 1, "SPACE", 18, hex_rgb("#d0e4f8"), alpha=show)
        for e in reversed(ev):
            if is_live(e):
                ex = hx + 1080.0 * (e["t"] - t)
                if 150 <= ex <= 1340:
                    if e["m"] == 4:
                        osp = UI_ORB_F if e["j"] == 1 else UI_ORB_J
                        draw_sprite_rect(ctx, osp, ex, dy, 96.0, 96.0, alpha=show, centered=True)
                        draw_text(ctx, ex, dy + 2, "F" if e["j"] == 1 else "J", 42, WH, shadow=True, alpha=show)
                    elif e["m"] == 1:
                        draw_neon_note(ctx, ex - 50, sy - 16, 100, 32, 8, WH, "SPACE", 20, True, show)
        draw_ripple(ctx, hx, dy, gval, dcol, 48, 92, show)
        if m == "B":
            draw_ripple(ctx, hx, sy, sg, WH, 28, 60, show)

    # ===== ROULETTE (AI Chrome Turntable Disc) =====
    if m == "A" and show > 0.02:
        cx, cy_r, R, top = 640.0, 350.0, 188.0, -PI / 2.0
        gval = max([0.0] + [after_g(e) for e in ev if e["m"] == 1])
        pval = max(gval, push_p("space"))
        draw_glass_disc(ctx, blur_surf, cx, cy_r, 252, 0.56 * show, 0.25 * show)
        ctx.save()
        ctx.translate(cx, cy_r); ctx.rotate(t * 2.0 * PI / 1.6)
        d = 504.0 + beat_pulse * 6.0
        s = d / UI_ROULETTE.get_width()
        ctx.scale(s, s)
        ctx.set_source_surface(UI_ROULETTE, -UI_ROULETTE.get_width() / 2.0, -UI_ROULETTE.get_height() / 2.0)
        ctx.paint_with_alpha(0.92 * show)
        ctx.restore()
        draw_arc(ctx, cx, cy_r, R, None, (1, 1, 1, 0.28 * show), 1.8)
        hubR = 82.0 + pval * 5.0
        hg = cairo.RadialGradient(cx, cy_r - 22, 6, cx, cy_r, hubR)
        if pval > 0.05:
            hg.add_color_stop_rgba(0, 1, 1, 1, show); hg.add_color_stop_rgba(1, 0.55, 0.83, 1, show)
        else:
            hg.add_color_stop_rgba(0, 0.13, 0.19, 0.27, 0.92 * show); hg.add_color_stop_rgba(1, 0.04, 0.06, 0.1, 0.92 * show)
        draw_arc(ctx, cx, cy_r, hubR, hg, (1, 1, 1, show) if pval > 0.05 else (0.54, 0.83, 1, 0.8 * show), 3.0 if pval > 0.05 else 2.0)
        draw_text(ctx, cx, cy_r + 2, "SPACE", 34, DK if pval > 0.4 else WH, alpha=show)
        bs = [e for e in ev if e["m"] == 1 and is_live(e) and e["t"] - t < 0.8]
        if bs:
            draw_arc(ctx, cx, cy_r, R, None, (*ROSE, 0.9 * show), 4.5, top - 2.0 * PI / 1.6 * max(0.0, bs[0]["t"] - t), top)
        draw_arc(ctx, cx, cy_r - R, 31, (1, 1, 1, 0.8 * gval * show) if gval > 0 else (0.04, 0.06, 0.11, 0.8 * show), (1, 1, 1, show), 2.8)
        draw_arc(ctx, cx, cy_r - R, 23, None, (*CY, 0.85 * show), 1.5)
        draw_ripple(ctx, cx, cy_r - R, gval, WH, 29, 76, show)
        for i in range(len(bs) - 1, -1, -1):
            d_t = bs[i]["t"] - t
            ang = top - 2.0 * PI / 1.6 * d_t
            nx, ny = cx + math.cos(ang) * R, cy_r + math.sin(ang) * R
            al = show * smooth((0.8 - d_t) / 0.07)
            draw_arc(ctx, nx, ny, 14 if i else 20, (0.9, 0.96, 1, al) if i else (*ROSE, al), (1, 1, 1, al), 1.5 if i else 2.8)
            if not i:
                draw_arc(ctx, nx, ny, 8, (1, 1, 1, 0.8 * al))

    # ===== TRACE =====
    if m == "T" and show > 0.02:
        ctx.set_source_rgba(0.02, 0.04, 0.07, 0.54 * show); ctx.rectangle(0, 0, 1280, 720); ctx.fill()
        todo = [e for e in ev if is_live(e) and e["t"] - t < 0.9][:4]
        fades = [1.0, 0.82, 0.52, 0.28]
        for i in range(len(todo) - 1, 0, -1):
            a, b = todo[i - 1], todo[i]
            ctx.set_source_rgba(*CY, 0.68 * show) if i == 1 else ctx.set_source_rgba(1, 1, 1, 0.22 * show)
            ctx.set_line_width(3.5 if i == 1 else 2.0)
            ctx.move_to(a["tx"], a["ty"]); ctx.line_to(b["tx"], b["ty"]); ctx.stroke()
        for i in range(len(todo) - 1, -1, -1):
            e = todo[i]; u = max(0.0, e["t"] - t) / 0.9; col = DIR_COLS[e["j"]]; rad = 42 if i else 52
            al = show * fades[i] * smooth((1.0 - u) * 7.0)
            draw_arc(ctx, e["tx"], e["ty"], rad, (0.04, 0.06, 0.09, 0.9 * al), (1, 1, 1, 0.28 * al), 2.5 if i else 4.0)
            rsz_t = (rad + 16.0) * 2.0
            draw_sprite_rect(ctx, UI_RETICLE, e["tx"], e["ty"], rsz_t, rsz_t, alpha=0.92 * al, rot=t * (1.2 if i else 2.2), centered=True)
            draw_arc(ctx, e["tx"], e["ty"], rad, None, (*col, al), 4.5 if i else 7.5, -PI / 2, -PI / 2 + 2 * PI * (1.0 - u))
            draw_arrow(ctx, e["tx"], e["ty"], 21 if i else 29, e["j"], col, (0.03, 0.05, 0.08), 2.0, al)
        for i in range(len(todo) - 1, -1, -1):
            e = todo[i]; u = max(0.0, e["t"] - t) / 0.9; col = DIR_COLS[e["j"]]
            al = show * (0.82 if i else 1.0) * fades[i] * smooth((1.0 - u) * 7.0)
            fx, fy = flight(e, u)
            if i == 0:
                x2, y2 = flight(e, u + 0.22)
                zg = cairo.LinearGradient(fx, fy, x2 + 0.01, y2)
                zg.add_color_stop_rgba(0, *col, 0.92 * al); zg.add_color_stop_rgba(0.5, 1, 1, 1, 0.45 * al); zg.add_color_stop_rgba(1, *col, 0)
                ctx.new_path(); ctx.move_to(fx, fy)
                for q in range(1, 17):
                    ctx.line_to(*flight(e, u + q * 0.013))
                ctx.set_source(zg); ctx.set_line_width(12.0); ctx.stroke()
            draw_arrow(ctx, fx, fy, 26 if i else 37, e["j"], col, WH, 3.0 if i else 5.5, al)
        for e in ev:
            if "tx" in e:
                draw_ripple(ctx, e["tx"], e["ty"], after_g(e), DIR_COLS[e["j"]], 42, 90, show)

    # ===== 連打 / MASH (AI Molten Reactor Ring) =====
    zone = next((e for e in SPECIAL if e["m"] == 5 and e["t"] - 0.18 < t < e["t"] + e["d"] + 0.1), None)
    cy_hud = 196.0 if (m == "D" or m == "B") else 318.0
    if zone is not None:
        n_m = zone["n"]
        fv = min(1.0, n_m / max(1, zone["goal"]))
        kick = max(0.0, 1.0 - (now_ms - zone["last"]) / 100.0)
        Rm = 206.0 - 6.0 * kick
        za = smooth((0.18 - (zone["t"] - t)) / 0.12) * (1.0 - smooth((t - zone["t"] - zone["d"]) / 0.1))
        if za > 0.02:
            draw_glass_disc(ctx, blur_surf, 640, 350, Rm - 14, 0.62 * za, 0.28 * za)
            ctx.save()
            ctx.translate(640, 350); ctx.rotate(t * (1.1 + fv * 2.2))
            sz = Rm * 2.42 + kick * 18.0
            s = sz / UI_MASH.get_width()
            ctx.scale(s, s)
            ctx.set_source_surface(UI_MASH, -UI_MASH.get_width() / 2.0, -UI_MASH.get_height() / 2.0)
            ctx.paint_with_alpha(za)
            ctx.restore()
            draw_arc(ctx, 640, 350, Rm - 26, None, (1, 1, 1, 0.16 * za), 7.0)
            if fv > 0:
                draw_arc(ctx, 640, 350, Rm - 26, None, (*(WH if fv >= 1 else ROSE), za), 7.0, -PI / 2, -PI / 2 + 2 * PI * fv)
            if kick > 0:
                draw_arc(ctx, 640, 350, Rm - 32, (*(WH if fv >= 1 else ROSE), 0.28 * kick * za))
            draw_text(ctx, 640, 346, str(n_m), 162 + 14 * kick, WH, shadow=True, alpha=za)
            draw_text(ctx, 640, 446, "MAX OVERDRIVE" if fv >= 1 else f"/ {zone['goal']}", 28, hex_rgb("#8ad4ff") if fv >= 1 else (1, 1, 1), alpha=za * 0.9)
            draw_text(ctx, 640, 238, "連打", 34, WH, jp=True, shadow=True, alpha=za)
            for i, s_lbl in enumerate(LANES):
                pk = kick if (zone["last"] > 0 and n_m % 4 == i) else 0.0
                draw_keycap(ctx, 508 + i * 88 - 36, 584, 72, 50, 10, KEY_COLS[i], s_lbl.upper(), 28, pk, za)

    # ===== HUD OVERLAY =====
    # Top timeline bar
    ctx.set_source_rgba(1, 1, 1, 0.13); ctx.rectangle(0, 0, 1280, 4); ctx.fill()
    prog = min(1.0, max(0.0, t / DURATION))
    pg = cairo.LinearGradient(0, 0, 1280, 0); pg.add_color_stop_rgba(0, *CY, 1); pg.add_color_stop_rgba(1, *ROSE, 1)
    ctx.set_source(pg); ctx.rectangle(0, 0, 1280 * prog, 4); ctx.fill()
    if prog > 0:
        draw_arc(ctx, 1280 * prog, 2, 4, (1, 1, 1, 1))

    # Top-left Title + Mode Badge
    draw_text(ctx, 44, 44, "全動おじさん", 30, WH, align="left", jp=True, shadow=True)
    fill_stroke_rr(ctx, 44, 68, 144, 24, 6, (0.04, 0.06, 0.1, 0.72), (*ROSE, 0.68), 1.2)
    draw_text(ctx, 44 + 72, 80, "AUTO · HARD", 15, hex_rgb("#ffb4ad"))

    # Top-right Score
    draw_text(ctx, 1236, 24, "SCORE", 14, hex_rgb("#8ad4ff"), align="right")
    draw_text(ctx, 1236, 56, f"{points:,}", 46, WH, align="right", shadow=True)
    sg_l = cairo.LinearGradient(1080, 82, 1236, 82)
    sg_l.add_color_stop_rgba(0, *CY, 0); sg_l.add_color_stop_rgba(1, *CY, 0.75)
    ctx.set_source(sg_l); ctx.rectangle(1080, 82, 156, 2); ctx.fill()

    # Left CHAIN
    if zone is None and chain > 1:
        mv = mult()
        mc = GOLD if mv >= 4 else CY if mv >= 2 else WH
        draw_text(ctx, 44, cy_hud, str(chain), 106 + 10 * bump, WH, align="left", shadow=True)
        draw_text(ctx, 46, cy_hud + 68, "CHAIN", 22, hex_rgb("#d0e4f8"), align="left", shadow=True)
        if mv > 1:
            fill_stroke_rr(ctx, 118, cy_hud + 56, 52, 24, 6, (*mc, 0.24), (*mc, 0.9), 1.3)
            draw_text(ctx, 144, cy_hud + 68, f"×{mv}", 18, mc)

    # Right Judgement Callout
    if zone is None and when >= 0 and t - when < 0.32 and last_j:
        el = t - when
        pop = 1.0 + 0.22 * math.exp(-el * 24.0)
        fo = 1.0 - smooth((el - 0.18) / 0.14)
        if last_j == "JUST":
            jw = 192.0
            jh = jw * UI_JUST.get_height() / UI_JUST.get_width()
            ctx.save()
            ctx.translate(1236.0, cy_hud)
            ctx.scale(pop, pop)
            draw_sprite_rect(ctx, UI_JUST, -jw, -jh / 2.0, jw, jh, alpha=fo)
            ctx.restore()
        else:
            draw_text(ctx, 1236, cy_hud, last_j, 48, WH, align="right", shadow=True, alpha=fo, scale=pop)

    # Bottom-right NEXT MODE Card
    mn = next((e for e in SPECIAL if e["m"] == 5 and t < e["t"] < t + 1.7), None)
    if mn:
        left_t = mn["t"] - t
    elif nxt:
        ni = bisect.bisect_left(CHART_T, nxt[0])
        nxt_e = next((e for e in CHART[ni:] if e["m"] != 5), None)
        left_t = (nxt_e["t"] - t) if nxt_e else 99.0
    else:
        left_t = 99.0

    if left_t < 2.4:
        na = smooth((2.4 - left_t) / 0.2)
        draw_glass_rect(ctx, blur_surf, 942, 588, 294, 72, 14, 0.58 * na, 0.4 * na)
        draw_brackets(ctx, 942, 588, 294, 72, 12, ROSE if mn else CY, na, 2.0)
        ctx.save(); path_rr(ctx, 942, 588, 294, 72, 14); ctx.clip()
        ctx.set_source_rgba(*(ROSE if mn else CY), na); ctx.rectangle(942, 656, 294 * (1.0 - left_t / 2.4), 4); ctx.fill()
        ctx.restore()
        draw_text(ctx, 962, 608, "NEXT MODE", 14, hex_rgb("#8ad4ff"), align="left", alpha=na)
        if mn:
            draw_text(ctx, 962, 636, "連打", 24, WH, align="left", jp=True, alpha=na)
        else:
            draw_text(ctx, 962, 636, TITLES[nxt[1]].replace(" + SPACE", ""), 22, WH, align="left", alpha=na)
            ni = bisect.bisect_left(CHART_T, nxt[0])
            first_e = next((e for e in CHART[ni:] if e["m"] != 5), None)
            if first_e:
                grp = sorted([e for e in CHART[ni:ni+8] if abs(e["t"] - first_e["t"]) < 1e-4 and e["m"] != 5], key=lambda u: (u["m"] == 1, u["j"]))
                hx_n = 1214.0
                for e in reversed(grp):
                    if e["m"] == 1:
                        fill_stroke_rr(ctx, hx_n - 76, 608, 76, 34, 7, (1, 1, 1, 0.92 * na), (0.04, 0.05, 0.09, na), 1.2)
                        draw_text(ctx, hx_n - 38, 626, "SPACE", 20, DK, alpha=na)
                        hx_n -= 86
                    elif is_trace(e):
                        draw_arrow(ctx, hx_n - 14, 625, 18, e["j"], DIR_COLS[e["j"]], WH, 3.0, na)
                        hx_n -= 48
                    else:
                        kk = (1 if e["j"] == 1 else 2) if e["m"] == 4 else e["j"]
                        draw_neon_note(ctx, hx_n - 36, 606, 38, 38, 8, KEY_COLS[kk], "DFJK"[kk], 24, False, na, kk)
                        hx_n -= 46

    # Bottom Clear Gauge
    draw_text(ctx, 44, 672, f"{int(gauge * 100)}%", 28, hex_rgb("#8ad4ff") if gauge >= 0.8 else WH, align="left", shadow=True)
    draw_text(ctx, 1024, 696, "CLEAR 80%", 13, hex_rgb("#ff9d96") if gauge >= 0.8 else (1, 1, 1), alpha=0.85 if gauge >= 0.8 else 0.55)
    ctx.set_source_rgba(1, 1, 1, 0.12); ctx.rectangle(0, 712, 1280, 8); ctx.fill()
    gg = cairo.LinearGradient(0, 0, 1280, 0)
    if gauge >= 0.8:
        gg.add_color_stop_rgba(0, *CY, 1); gg.add_color_stop_rgba(0.8, *ROSE, 1); gg.add_color_stop_rgba(1, *GOLD, 1)
    else:
        gg.add_color_stop_rgba(0, *CY, 1); gg.add_color_stop_rgba(1, 0.65, 0.88, 1, 1)
    ctx.set_source(gg); ctx.rectangle(0, 712, 1280 * gauge, 8); ctx.fill()
    if gauge > 0:
        ctx.set_source_rgba(1, 1, 1, 1); ctx.rectangle(1280 * gauge - 4, 711, 6, 10); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 1); ctx.rectangle(1023, 705, 2, 15); ctx.fill()

    surf.flush()
    ff.stdin.write(frame_bgra[:, :, :3].tobytes())
    if (f + 1) % 600 == 0:
        print(f"Rendered {f + 1}/{TOTAL_FRAMES} frames ({time.time() - t_start:.1f}s)", flush=True)

cap.release()
ff.stdin.close()
rc = ff.wait()
if rc != 0:
    print(f"ffmpeg failed with code {rc}", flush=True)
    sys.exit(rc)

sz = os.path.getsize(OUT_MP4)
print(f"SUCCESS! {OUT_MP4} -> {sz:,} bytes ({sz / 1024 / 1024:.2f} MB) in {time.time() - t_start:.1f}s", flush=True)
