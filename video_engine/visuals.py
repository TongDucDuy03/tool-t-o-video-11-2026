import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

# Dedicated layouts per platform:
# - 1:1  (Facebook):     1080x1080 with 1080x608 (16:9) main stage
# - 16:9 (YouTube):      1920x1080 full stage
# - 9:16 (Reels/Shorts): 1080x1920 with taller 1080x1080 (1:1) main stage so text/mascot are ~1.5x larger!
FORMAT_SPECS = {
    "1:1":  {"w": 1080, "h": 1080, "main_w": 1080, "main_h": 608},
    "16:9": {"w": 1920, "h": 1080, "main_w": 1920, "main_h": 1080},
    "9:16": {"w": 1080, "h": 1920, "main_w": 1080, "main_h": 1080},
}


def get_spec(fmt: str, preview: bool = False) -> dict:
    base = dict(FORMAT_SPECS[fmt])
    if preview:
        for k in ("w", "h", "main_w", "main_h"):
            base[k] = (base[k] // 2) & ~1
    base["main_y"] = (base["h"] - base["main_h"]) // 2
    base["scale"] = base["main_w"] / 720.0
    base["fmt"] = fmt
    return base


def has_heavy_overlay(sc: dict) -> bool:
    return any(sc.get(k) for k in ("def_box", "badges", "math_box", "chart", "tiers", "curve", "flow"))


def make_grid_bg(w: int, h: int) -> Image.Image:
    img = Image.new("RGB", (w, h), (26, 29, 36))
    draw = ImageDraw.Draw(img)
    step = max(24, int(round(36 * (w / 720.0))))
    for x in range(0, w, step):
        draw.line([(x, 0), (x, h)], fill=(40, 44, 54), width=1)
    for y in range(0, h, step):
        draw.line([(0, y), (w, y)], fill=(40, 44, 54), width=1)
    return img


def make_paper_bg(w: int, h: int) -> Image.Image:
    rng = np.random.default_rng(7)
    base = np.full((h, w), 228, dtype=np.float32)
    noise = rng.normal(0, 5.0, (h, w)).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt(((xx - w / 2) / (w / 1.7)) ** 2 + ((yy - h / 2) / (h / 1.4)) ** 2)
    vignette = np.clip(1.0 - 0.34 * (dist ** 2), 0.56, 1.0)
    arr = np.clip((base + noise) * vignette, 0, 255).astype(np.uint8)
    return Image.fromarray(np.stack([arr, arr, arr], axis=2), mode="RGB")


def draw_outlined_text(draw: ImageDraw.Draw, xy, text, font, fill=(255, 255, 255), stroke_fill=(0, 0, 0), stroke_width=5, anchor="mm"):
    sw = max(1, int(round(stroke_width)))
    draw.text((xy[0] + 2, xy[1] + 3), text, font=font, fill=(0, 0, 0), anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
    draw.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke_fill)


def draw_red_x(draw: ImageDraw.Draw, cx: int, cy: int, size: int = 8, width: int = 4):
    draw.line([(cx - size, cy - size), (cx + size, cy + size)], fill=(255, 235, 59), width=width)
    draw.line([(cx + size, cy - size), (cx - size, cy + size)], fill=(255, 235, 59), width=width)


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.getlength(test) <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def check_text_overflow(scenes: list[dict], spec: dict) -> list[str]:
    s = spec["scale"]
    font_head = ImageFont.truetype(FONT_BOLD, max(12, int(round(32 * s))))
    font_body = ImageFont.truetype(FONT_BOLD, max(10, int(round(19 * s))))
    warnings = []
    for sc in scenes:
        sid = sc["id"]
        if sc.get("def_box"):
            max_w = int(round(396 * s))
            lines = wrap_text(sc["def_box"]["body"], font_body, max_w)
            if len(lines) > 4:
                warnings.append(f"[WARN] Scene {sid:02d}: def_box body has {len(lines)} lines (recommended <= 4).")
        if sc.get("headline"):
            max_w = int(round((420 if sc.get("pose") else 680) * s))
            lines = wrap_text(sc["headline"], font_head, max_w)
            if len(lines) > 3:
                warnings.append(f"[WARN] Scene {sid:02d}: headline wraps to {len(lines)} lines (recommended <= 3).")
    return warnings


def _norm_token(tok: str) -> str:
    return tok.lower().strip(".,!?;:()\"'“”‘’—-")


def resolve_trigger_time(words: list[dict], keyword: str | None, fallback_t: float) -> tuple[float, bool]:
    """Exact whole-word match for keyword/phrase in WordBoundary list.
    Returns (timestamp_sec, matched_bool)."""
    if not keyword or not words:
        return fallback_t, (keyword is None)
    kw_tokens = [_norm_token(t) for t in keyword.split() if _norm_token(t)]
    if not kw_tokens:
        return fallback_t, True
    norm_words = [_norm_token(w["text"]) for w in words]
    klen = len(kw_tokens)
    for i in range(len(norm_words) - klen + 1):
        if all(norm_words[i + j] == kw_tokens[j] for j in range(klen)):
            return max(0.0, words[i]["start"] - 0.08), True
    return fallback_t, False


def validate_scene_triggers(scenes: list[dict], tts_results: list[dict]) -> list[str]:
    """Check all configured keyword triggers against actual WordBoundary tokens and warn on misses."""
    warnings = []
    for sc, res in zip(scenes, tts_results):
        words = res["words"]
        sid = sc["id"]
        checks = []
        if sc.get("subline_trigger"):
            checks.append(("subline_trigger", sc["subline_trigger"]))
        if sc.get("def_box") and sc["def_box"].get("trigger_word"):
            checks.append(("def_box.trigger_word", sc["def_box"]["trigger_word"]))
        for idx, kw in enumerate(sc.get("badge_triggers") or []):
            if kw:
                checks.append((f"badge_triggers[{idx}]", kw))
        if sc.get("math_box"):
            for idx, kw in enumerate(sc["math_box"].get("triggers") or []):
                if kw:
                    checks.append((f"math_box.triggers[{idx}]", kw))
        for field, kw in checks:
            _, ok = resolve_trigger_time(words, kw, 0.0)
            if not ok:
                warnings.append(f"[WARN] Scene {sid:02d}: {field}='{kw}' not found in spoken words (using fallback timing).")
    return warnings


def build_subtitle_chunks(words: list[dict], chunk_size: int = 4) -> list[dict]:
    if not words:
        return []
    chunks = []
    for i in range(0, len(words), chunk_size):
        grp = words[i:i + chunk_size]
        chunks.append({"start": grp[0]["start"], "end": grp[-1]["end"], "words": grp})
    return chunks


def draw_karaoke_subtitle(canvas: Image.Image, words_chunks: list[dict], t: float, spec: dict, font_sub_kara: ImageFont.FreeTypeFont):
    active = None
    for ch in words_chunks:
        if ch["start"] - 0.05 <= t <= ch["end"] + 0.15:
            active = ch
            break
    if active is None:
        return

    w, h = spec["w"], spec["h"]
    s = spec["scale"]
    fmt = spec["fmt"]
    if fmt == "1:1":
        cy = spec["main_y"] + spec["main_h"] + int(round(42 * s))
    elif fmt == "9:16":
        cy = spec["main_y"] + spec["main_h"] + int(round(78 * s))
    else:  # 16:9
        cy = h - int(round(44 * s))

    tokens = active["words"]
    space_w = font_sub_kara.getlength(" ")
    widths = [font_sub_kara.getlength(tok["text"]) for tok in tokens]
    total_w = sum(widths) + space_w * max(0, len(tokens) - 1)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    pad_x, pad_y = int(round(20 * s)), int(round(12 * s))
    pill_h = int(round(40 * s))
    odraw.rounded_rectangle(
        [w // 2 - total_w / 2 - pad_x, cy - pill_h // 2 - pad_y // 2,
         w // 2 + total_w / 2 + pad_x, cy + pill_h // 2 + pad_y // 2],
        radius=int(round(14 * s)),
        fill=(10, 12, 20, 190),
    )

    cur_x = w / 2.0 - total_w / 2.0
    sw = max(2, int(round(3 * s)))
    for tok, tw in zip(tokens, widths):
        is_now = tok["start"] - 0.04 <= t <= tok["end"] + 0.06
        col = (255, 235, 59) if is_now else (255, 255, 255)
        draw_outlined_text(odraw, (cur_x + tw / 2.0, cy), tok["text"], font_sub_kara, fill=col, stroke_width=sw)
        cur_x += tw + space_w

    canvas.alpha_composite(overlay)


def apply_camera_motion(src_rgb: Image.Image, main_w: int, main_h: int, prog: float, mode: str) -> Image.Image:
    sw, sh = src_rgb.size
    dx_max = max(1, sw - main_w)
    dy_max = max(1, sh - main_h)
    prog = min(1.0, max(0.0, prog))

    if mode == "pan_right":
        x0 = int(dx_max * prog)
        y0 = dy_max // 2
        return src_rgb.crop((x0, y0, x0 + main_w, y0 + main_h))
    if mode == "pan_left":
        x0 = int(dx_max * (1.0 - prog))
        y0 = dy_max // 2
        return src_rgb.crop((x0, y0, x0 + main_w, y0 + main_h))
    if mode == "pan_diag":
        x0 = int(dx_max * prog)
        y0 = int(dy_max * prog)
        return src_rgb.crop((x0, y0, x0 + main_w, y0 + main_h))
    scale = (1.0 + 0.08 * (1.0 - prog)) if mode == "zoom_out" else (1.0 + 0.08 * prog)
    cw = min(sw, max(main_w, int(round(main_w / scale * (sw / main_w)))))
    ch = min(sh, max(main_h, int(round(main_h / scale * (sh / main_h)))))
    x0 = (sw - cw) // 2
    y0 = (sh - ch) // 2
    return src_rgb.crop((x0, y0, x0 + cw, y0 + ch)).resize((main_w, main_h), Image.Resampling.BILINEAR)


def build_outer_canvas(cover_img: Image.Image, title_top: str, title_bottom: str, spec: dict) -> Image.Image:
    w, h = spec["w"], spec["h"]
    s = spec["scale"]
    if spec["fmt"] == "16:9":
        return Image.new("RGB", (w, h), (0, 0, 0))

    outer = cover_img.resize((w, h), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=int(round(22 * s))))
    outer = Image.alpha_composite(outer.convert("RGBA"), Image.new("RGBA", (w, h), (14, 18, 28, 105))).convert("RGB")
    draw = ImageDraw.Draw(outer)
    font_top = ImageFont.truetype(FONT_BOLD, max(16, int(round((50 if spec["fmt"] == "9:16" else 44) * s))))

    if spec["fmt"] == "1:1":
        top_y = int(round(76 * s))
        bot_y = h - int(round(50 * s))
    else:  # 9:16 (main stage is 1080x1080 centered at y=420..1500)
        top_y = int(round(160 * s))
        bot_y = h - int(round(110 * s))

    draw_outlined_text(draw, (w // 2, top_y), title_top, font_top, fill=(255, 235, 59), stroke_width=int(round(6 * s)))
    draw_outlined_text(draw, (w // 2, bot_y), title_bottom, font_top, fill=(255, 235, 59), stroke_width=int(round(6 * s)))
    return outer


def render_scene_frame(
    sc: dict,
    t: float,
    dur: float,
    bg_img: Image.Image,
    is_photo_bg: bool,
    pose_closed: Image.Image | None,
    pose_open: Image.Image | None,
    mouth_open: bool,
    words: list[dict],
    spec: dict,
    fonts: dict,
    subtitles_enabled: bool = True,
) -> Image.Image:
    """Render a single main stage frame (RGBA).
    NOTE: Background blur/darken is already pre-baked in _load_bg() for 3-5x faster rendering."""
    mw, mh = spec["main_w"], spec["main_h"]
    s = spec["scale"]
    # For 9:16 (1080x1080 square main stage), vertically center the 16:9 logical layout (405*s height)
    y_off = (mh - int(round(405 * s))) // 2

    if is_photo_bg:
        default_modes = ["zoom_in", "pan_right", "zoom_out", "pan_left", "pan_diag"]
        cam_mode = sc.get("camera") or default_modes[sc["id"] % len(default_modes)]
        main = apply_camera_motion(bg_img, mw, mh, t / max(dur, 0.1), cam_mode).convert("RGBA")
    else:
        main = bg_img.copy().convert("RGBA")

    mdraw = ImageDraw.Draw(main)

    def sx(v): return int(round(v * s))
    def sy(v): return y_off + int(round(v * s))

    # 2. Mascot (pop-in + bounce + optional hysteresis lip-sync)
    pose_im = (pose_open if (mouth_open and pose_open is not None) else pose_closed)
    if pose_im is not None:
        pop_s = (0.52 + 0.56 * math.sin((t / 0.20) * math.pi * 0.65)) if t < 0.20 else 1.0
        bob_y = int(round(math.sin(t * 10.5) * 5 * s))
        angle = math.sin(t * 5.0) * 2.2
        pw = max(10, int(round(pose_im.width * pop_s)))
        ph = max(10, int(round(pose_im.height * pop_s)))
        p_cur = pose_im.resize((pw, ph), Image.Resampling.BILINEAR).rotate(angle, resample=Image.Resampling.BILINEAR, expand=True)
        margin = sx(14)
        px = (mw - p_cur.width - margin) if sc.get("pose_side") == "right" else margin
        # Lift mascot slightly in 16:9 so bottom karaoke subtitle never overlaps the shirt
        sub_lift = sx(52) if (spec["fmt"] == "16:9" and subtitles_enabled) else 0
        py = mh - p_cur.height + sx(10) - sub_lift + bob_y
        main.alpha_composite(p_cur, (px, py))

    # 3. Generic data-driven overlays (zero topic-specific hardcoding!)
    if sc.get("tiers"):
        tr_cfg = sc["tiers"]
        draw_outlined_text(mdraw, (sx(485), sy(45)), tr_cfg["title"], fonts["sub"], fill=(255, 235, 59), stroke_width=sx(4))
        items = tr_cfg["items"]
        spacing = sx(145 if len(items) == 3 else 175)
        start_x = sx(340 if len(items) == 3 else 400)
        for idx, it in enumerate(items):
            cx = start_x + idx * spacing
            hl = bool(it.get("highlight"))
            top_y = sy(88 if hl else 108)
            bot_y = sy(355 if hl else 340)
            col = tuple(it["color"])
            out_col = (255, 235, 59) if hl else (200, 200, 200)
            mdraw.rounded_rectangle([cx - sx(64), top_y, cx + sx(64), bot_y], radius=sx(14), fill=col + (242,), outline=out_col, width=sx(4 if hl else 2))
            if it.get("badge"):
                mdraw.rounded_rectangle([cx - sx(50), top_y - sx(16), cx + sx(50), top_y + sx(12)], radius=sx(8), fill=(255, 235, 59, 255))
                draw_outlined_text(mdraw, (cx, top_y - sx(2)), it["badge"], fonts["small"], fill=(183, 28, 28), stroke_width=0)
            draw_outlined_text(mdraw, (cx, top_y + sx(48)), it["name"], fonts["small"], fill=(255, 255, 255), stroke_width=sx(2))
            draw_outlined_text(mdraw, (cx, top_y + sx(105)), it["price"], fonts["head"], fill=(255, 235, 59) if hl else (255, 255, 255), stroke_width=sx(3))
            draw_outlined_text(mdraw, (cx, top_y + sx(165)), it["desc"], fonts["small"], fill=(235, 235, 235), stroke_width=sx(2))

    elif sc.get("curve"):
        cv = sc["curve"]
        draw_outlined_text(mdraw, (sx(485), sy(42)), cv["title"], fonts["sub"], fill=(0, 229, 255), stroke_width=sx(4))
        ax0, ay0, ax1, ay1, zero_y = sx(300), sy(95), sx(680), sy(330), sy(285)
        mdraw.line([(ax0, ay0), (ax0, ay1)], fill=(200, 200, 200), width=sx(3))
        mdraw.line([(ax0, zero_y), (ax1, zero_y)], fill=(200, 200, 200), width=sx(3))
        draw_outlined_text(mdraw, (ax0 - sx(16), ay0 + sx(10)), "+", fonts["sub"], fill=(76, 175, 80), stroke_width=sx(2))
        draw_outlined_text(mdraw, (ax0 - sx(16), ay1 - sx(5)), "-", fonts["sub"], fill=(239, 83, 80), stroke_width=sx(2))

        pts = [(sx(p["x"]), sy(p["y"]), p["label"], bool(p.get("negative"))) for p in cv["points"]]
        prog = min(1.0, max(0.0, (t - 0.3) / 1.8))
        n_draw = max(1, int(round(prog * len(pts))))
        for i in range(n_draw - 1):
            mdraw.line([pts[i][:2], pts[i + 1][:2]], fill=(255, 235, 59), width=sx(6))
        for i in range(n_draw):
            px, py, lbl, neg = pts[i]
            col = (239, 83, 80) if neg else (76, 175, 80)
            r = sx(9)
            mdraw.ellipse([px - r, py - r, px + r, py + r], fill=col, outline=(255, 255, 255), width=sx(2))
            draw_outlined_text(mdraw, (px, py + sx(24) if neg else py - sx(24)), lbl, fonts["small"], fill=(255, 255, 255), stroke_width=sx(2))

    elif sc.get("badges"):
        triggers = sc.get("badge_triggers") or []
        for idx, badge in enumerate(sc["badges"]):
            kw = triggers[idx] if idx < len(triggers) else None
            appear_t, _ = resolve_trigger_time(words, kw, 0.5 + idx * 1.4)
            if t >= appear_t:
                by = sy(115 + idx * 74)
                bx0, bx1 = sx(290), sx(695)
                mdraw.rounded_rectangle([bx0, by - sx(26), bx1, by + sx(26)], radius=sx(12), fill=(198, 40, 40, 238), outline=(255, 255, 255), width=sx(2))
                draw_red_x(mdraw, bx0 + sx(26), by, size=sx(8), width=sx(4))
                draw_outlined_text(mdraw, ((bx0 + bx1) // 2 + sx(12), by), badge, fonts["sub"], fill=(255, 255, 255), stroke_width=sx(2))

    elif sc.get("math_box"):
        mb = sc["math_box"]
        triggers = mb.get("triggers") or []
        draw_outlined_text(mdraw, (sx(485), sy(55)), mb["title"], fonts["sub"], fill=(255, 235, 59), stroke_width=sx(4))
        for idx, row in enumerate(mb["rows"]):
            kw = triggers[idx] if idx < len(triggers) else None
            appear_t, _ = resolve_trigger_time(words, kw, 0.4 + idx * 1.6)
            if t >= appear_t:
                by = sy(135 + idx * 78)
                col = (46, 125, 50, 240) if idx == len(mb["rows"]) - 1 else (42, 49, 66, 235)
                mdraw.rounded_rectangle([sx(272), by - sx(28), sx(698), by + sx(28)], radius=sx(12), fill=col, outline=(255, 255, 255), width=sx(2))
                draw_outlined_text(mdraw, (sx(485), by), row, fonts["body"], fill=(255, 255, 255), stroke_width=sx(2))

    elif sc.get("chart"):
        ch = sc["chart"]
        unit = ch.get("unit", "%")
        draw_outlined_text(mdraw, (sx(485), sy(44)), ch["title"], fonts["sub"], fill=(0, 229, 255), stroke_width=sx(4))
        base_y, max_h = sy(338), sx(205)
        max_val = max(b["value"] for b in ch["bars"])
        prog = min(1.0, max(0.0, (t - 0.35) / 1.3))
        ease = 1 - (1 - prog) ** 3
        nb = len(ch["bars"])
        spacing = sx(175 if nb == 2 else 135)
        start_x = sx(400 if nb == 2 else 345)
        for idx, b in enumerate(ch["bars"]):
            cx = start_x + idx * spacing
            bh = max(sx(4), int((b["value"] / max_val) * max_h * ease))
            col = tuple(b["color"])
            mdraw.rounded_rectangle([cx - sx(42), base_y - bh, cx + sx(42), base_y], radius=sx(8), fill=col + (245,), outline=(255, 255, 255), width=sx(2))
            draw_outlined_text(mdraw, (cx, base_y - bh - sx(20)), f"{int(b['value'] * ease)}{unit}", fonts["sub"], fill=(255, 235, 59), stroke_width=sx(3))
            draw_outlined_text(mdraw, (cx, base_y + sx(24)), b["label"], fonts["small"], fill=(255, 255, 255), stroke_width=sx(2))

    elif sc.get("flow"):
        steps = sc["flow"]
        draw_outlined_text(mdraw, (sx(485), sy(46)), sc.get("flow_title", "THỨ TỰ QUY TRÌNH"), fonts["sub"], fill=(255, 235, 59), stroke_width=sx(4))
        for idx, st in enumerate(steps):
            if t >= 0.3 + idx * 1.1:
                by = sy(108 + idx * 72)
                col = (198, 40, 40, 240) if idx == len(steps) - 1 else (38, 50, 56, 235)
                mdraw.rounded_rectangle([sx(300), by - sx(22), sx(675), by + sx(22)], radius=sx(10), fill=col, outline=(255, 255, 255), width=sx(2))
                draw_outlined_text(mdraw, (sx(487), by), st, fonts["body"], fill=(255, 255, 255), stroke_width=sx(2))
                if idx < len(steps) - 1:
                    mdraw.polygon([(sx(487), by + sx(40)), (sx(477), by + sx(26)), (sx(497), by + sx(26))], fill=(255, 235, 59))

    elif sc.get("def_box"):
        db = sc["def_box"]
        appear_t, _ = resolve_trigger_time(words, db.get("trigger_word"), 0.15)
        if t >= appear_t:
            if sc.get("pose_side") == "right":
                bx0, by0, bx1, by1 = sx(22), sy(72), sx(452), sy(332)
            else:
                bx0, by0, bx1, by1 = sx(268), sy(72), sx(698), sy(332)
            mdraw.rounded_rectangle([bx0, by0, bx1, by1], radius=sx(16), fill=tuple(db["color"]) + (240,), outline=(255, 255, 255), width=sx(3))
            cx = (bx0 + bx1) // 2
            draw_outlined_text(mdraw, (cx, by0 + sx(40)), db["title"], fonts["sub"], fill=(255, 235, 59), stroke_width=sx(3))
            draw_outlined_text(mdraw, (cx, by0 + sx(74)), db["subtitle"], fonts["small"], fill=(224, 247, 250), stroke_width=sx(2))
            lines = wrap_text(db["body"], fonts["body"], (bx1 - bx0) - sx(34))
            for li, ln in enumerate(lines[:4]):
                draw_outlined_text(mdraw, (cx, by0 + sx(130 + li * 33)), ln, fonts["body"], fill=(255, 255, 255), stroke_width=sx(2))

    elif sc.get("headline"):
        if not sc.get("pose"):
            cx, cy = mw // 2, sy(58)
        elif sc.get("pose_side") == "right":
            cx, cy = sx(235), sy(145)
        else:
            cx, cy = sx(480), sy(145)
        h_lines = wrap_text(sc["headline"], fonts["head"], sx(420 if sc.get("pose") else 680))
        for hi, hl in enumerate(h_lines):
            draw_outlined_text(mdraw, (cx, cy + sx(hi * 42)), hl, fonts["head"], fill=(255, 235, 59), stroke_width=sx(5))
        if sc.get("subline"):
            sub_t, _ = resolve_trigger_time(words, sc.get("subline_trigger"), 0.45)
            if t >= sub_t:
                s_lines = wrap_text(sc["subline"], fonts["sub"], sx(420))
                base_sy = cy + sx(len(h_lines) * 42 + 22)
                for li, ln in enumerate(s_lines):
                    draw_outlined_text(mdraw, (cx, base_sy + sx(li * 36)), ln, fonts["sub"], fill=(255, 255, 255), stroke_width=sx(4))

    # 4. Smooth 0.2s intro transition
    tr = sc.get("transition", "cut")
    if tr != "cut" and t < 0.20:
        p = t / 0.20
        ease = 1 - (1 - p) ** 3
        trans_canvas = Image.new("RGBA", (mw, mh), (14, 18, 28, 255))
        if tr == "slide_left":
            trans_canvas.alpha_composite(main, (int(round(mw * (1.0 - ease))), 0))
            return trans_canvas
        if tr == "slide_up":
            trans_canvas.alpha_composite(main, (0, int(round(mh * (1.0 - ease)))))
            return trans_canvas
        if tr == "zoom":
            zs = 0.86 + 0.14 * ease
            zw, zh = max(10, int(round(mw * zs))), max(10, int(round(mh * zs)))
            zimg = main.resize((zw, zh), Image.Resampling.BILINEAR)
            trans_canvas.alpha_composite(zimg, ((mw - zw) // 2, (mh - zh) // 2))
            return trans_canvas

    return main
