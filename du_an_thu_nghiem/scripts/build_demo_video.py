import json
import math
import os
import subprocess
import wave
from gtts import gTTS
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = r"c:\Users\IEC\Documents\Video\du_an_thu_nghiem"
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
POSES_DIR = os.path.join(ASSETS_DIR, "poses")
BUILD_DIR = os.path.join(BASE_DIR, "build")
os.makedirs(BUILD_DIR, exist_ok=True)

OUT_VIDEO = os.path.join(BASE_DIR, "demo_de_che_tra_da_via_he.mp4")

W, H = 720, 720
MAIN_W, MAIN_H = 720, 405
MAIN_Y = (H - MAIN_H) // 2  # 157
FPS = 30
SR = 44100

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

# 8 phân cảnh demo (~55-65 giây), bám sát kịch bản
SCENES = [
    {
        "id": 1,
        "text": "Đây là cô Lan bán trà đá đầu ngõ. Không bằng M B A, không gọi vốn Shark Tank, cũng chẳng chạy quảng cáo một đồng nào.",
        "bg": "tea_stall",
        "pose": None,
        "headline": "CÔ LAN BÁN TRÀ ĐÁ",
        "sub_badges": ["❌ MBA", "❌ SHARK TANK", "❌ CHẠY ADS"],
        "sfx": "pop",
    },
    {
        "id": 2,
        "text": "Ấy thế mà thu nhập mỗi tháng của cô có khi ngang ngửa trưởng phòng. Nghe tưởng đùa, nhưng cốc trà đá năm nghìn đồng lại chứa đựng cả tá học thuyết kinh tế tỷ đô!",
        "bg": "paper",
        "pose": "pose_2_coffee.png",
        "pose_side": "left",
        "headline": "CỐC TRÀ ĐÁ 5.000Đ",
        "subline": "BÀI HỌC KINH TẾ TỶ ĐÔ!",
        "sfx": "chaching",
    },
    {
        "id": 3,
        "text": "Đầu tiên, hãy bóc tách giá vốn. Một lạng trà khô pha được vài chục cốc, cộng thêm nước và đá viên, chi phí nguyên liệu cho mỗi cốc chỉ rơi vào khoảng một nghìn đồng.",
        "bg": "grid",
        "pose": "pose_1_explain.png",
        "pose_side": "left",
        "math_box": ["TRÀ + NƯỚC + ĐÁ ≈ 1.000Đ", "GIÁ BÁN RA = 5.000Đ", "LÃI GỘP = 4.000Đ / CỐC (80%)"],
        "sfx": "pop",
    },
    {
        "id": 4,
        "text": "Trong tài chính, tỷ lệ lãi tám mươi phần trăm này gọi là Biên lợi nhuận gộp. Bạn biết không? Một quán phở hay tiệm bán lẻ lãi gộp chỉ hai mươi đến ba mươi lăm phần trăm, còn trà đá thì sánh ngang... công ty phần mềm!",
        "bg": "grid",
        "pose": "pose_3_shock.png",
        "pose_side": "left",
        "chart": [
            ("Bán lẻ", 20, (100, 181, 246)),
            ("Quán phở", 35, (255, 183, 77)),
            ("Trà đá / SaaS", 80, (76, 175, 80)),
        ],
        "sfx": "ding",
    },
    {
        "id": 5,
        "text": "Chưa dừng ở đó, cô Lan đâu có sống chỉ nhờ năm nghìn tiền trà! Ngồi xuống ghế nhựa là kiểu gì hội bạn cũng gọi thêm đĩa hướng dương, gói kẹo lạc, hay chai nước ngọt.",
        "bg": "tea_stall_blur",
        "pose": "pose_5_mic.png",
        "pose_side": "left",
        "def_box": {
            "color": (94, 53, 177),
            "title": "SẢN PHẨM MỒI & BÁN CHÉO",
            "subtitle": "(HOOK PRODUCT & CROSS-SELLING)",
            "body": "Trà đá 5K kéo khách ngồi xuống → Hướng dương & đồ ăn vặt nhân 3 giá trị đơn hàng!",
        },
        "sfx": "whoosh",
    },
    {
        "id": 6,
        "text": "Rạp chiếu phim hay các sàn thương mại điện tử cũng dùng đúng bài này: vé phim hay mã freeship chỉ là mồi câu, còn bắp nước và giỏ hàng mua kèm mới là nơi in tiền thật sự.",
        "bg": "paper",
        "pose": "pose_4_laptop.png",
        "pose_side": "left",
        "headline": "TĂNG GIÁ TRỊ ĐƠN HÀNG",
        "subline": "KHÔNG TỐN THÊM CHI PHÍ MARKETING",
        "sfx": "chaching",
    },
    {
        "id": 7,
        "text": "Và điểm ăn tiền nhất là vốn khởi nghiệp chưa tới hai triệu đồng: mười cái ghế nhựa và một phích trà. Chi phí cố định gần như bằng không, trời mưa ế khách thì cất ghế đi về, chẳng sợ lỗ tiền mặt bằng!",
        "bg": "grid",
        "pose": "pose_6_shrug.png",
        "pose_side": "left",
        "def_box": {
            "color": (21, 101, 192),
            "title": "KHỞI NGHIỆP TINH GỌN",
            "subtitle": "(LEAN COST STRUCTURE)",
            "body": "Vốn ban đầu < 2 triệu • Hòa vốn chỉ sau 3 ngày • Rủi ro vận hành gần bằng 0.",
        },
        "sfx": "ding",
    },
    {
        "id": 8,
        "text": "Kinh tế học không nằm trên những trang giáo trình dày cộp. Nó nằm ngay dưới chiếc ghế nhựa vỉa hè. Còn bạn, bạn muốn tụi mình giải mã mô hình kinh doanh đời thường nào tiếp theo? Comment bên dưới nhé!",
        "bg": "tea_stall",
        "pose": "pose_1_explain.png",
        "pose_side": "right",
        "headline": "KINH TẾ NẰM Ở ĐỜI THƯỜNG",
        "subline": "COMMENT CHỦ ĐỀ BẠN MUỐN GIẢI MÃ!",
        "sfx": "ding",
    },
]


def get_duration(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "quiet", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ]).decode().strip()
    return float(out)


def generate_tts():
    durations = []
    for sc in SCENES:
        mp3_path = os.path.join(BUILD_DIR, f"vo_{sc['id']}.mp3")
        wav_path = os.path.join(BUILD_DIR, f"vo_{sc['id']}.wav")
        tts = gTTS(text=sc["text"], lang="vi", slow=False)
        tts.save(mp3_path)
        # Speed up slightly (1.16x) for snappy explainer pacing + trim edge silences
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", mp3_path,
            "-af", "atempo=1.16,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_silence=0.08:start_threshold=-45dB,areverse",
            "-ar", str(SR), "-ac", "2", wav_path
        ], check=True)
        dur = get_duration(wav_path) + 0.25
        durations.append(dur)
        print(f"Scene {sc['id']}: {dur:.2f}s")
    return durations


def synth_sfx(kind: str) -> np.ndarray:
    """Synthesize clean cartoon SFX (stereo float32)."""
    if kind == "pop":
        t = np.linspace(0, 0.12, int(SR * 0.12), endpoint=False)
        freq = 320 + 520 * np.exp(-t * 35)
        sig = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 28) * 0.35
    elif kind == "ding":
        t = np.linspace(0, 0.45, int(SR * 0.45), endpoint=False)
        sig = (np.sin(2 * np.pi * 1046.5 * t) + 0.5 * np.sin(2 * np.pi * 1568.0 * t)) * np.exp(-t * 8) * 0.22
    elif kind == "chaching":
        t = np.linspace(0, 0.5, int(SR * 0.5), endpoint=False)
        s1 = np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 15) * (t < 0.12)
        t2 = np.maximum(0, t - 0.09)
        s2 = (np.sin(2 * np.pi * 2093.0 * t2) + 0.4 * np.sin(2 * np.pi * 2637.0 * t2)) * np.exp(-t2 * 9) * (t >= 0.09)
        sig = (s1 + s2) * 0.22
    else:  # whoosh
        t = np.linspace(0, 0.22, int(SR * 0.22), endpoint=False)
        noise = np.random.default_rng(42).normal(0, 1, len(t))
        env = np.sin(np.pi * t / 0.22) ** 2
        # simple lowpass via moving average
        kernel = np.ones(18) / 18
        sig = np.convolve(noise, kernel, mode="same") * env * 0.28
    return np.stack([sig, sig], axis=1).astype(np.float32)


def synth_bgm(total_sec: float) -> np.ndarray:
    """Generate a gentle, non-intrusive lo-fi chill background chord pad."""
    n = int(SR * total_sec)
    t = np.arange(n, dtype=np.float32) / SR
    # 4-bar chord progression (C major7 -> A minor7 -> F major7 -> G7), 2s per chord
    chords = [
        [261.63, 329.63, 392.00, 493.88],
        [220.00, 261.63, 329.63, 392.00],
        [174.61, 220.00, 261.63, 329.63],
        [196.00, 246.94, 293.66, 349.23],
    ]
    chord_dur = 2.0
    sig = np.zeros(n, dtype=np.float32)
    step = int(SR * chord_dur)
    for start in range(0, n, step):
        end = min(n, start + step)
        idx = (start // step) % len(chords)
        seg_t = np.arange(end - start, dtype=np.float32) / SR
        env = np.minimum(1.0, seg_t / 0.12) * np.exp(-seg_t * 0.7)
        c_sig = np.zeros(end - start, dtype=np.float32)
        for f in chords[idx]:
            c_sig += np.sin(2 * np.pi * f * seg_t) * 0.22
        # Soft bass pulse
        bass_f = chords[idx][0] / 2.0
        c_sig += np.sin(2 * np.pi * bass_f * seg_t) * 0.35 * np.exp(-seg_t * 1.2)
        sig[start:end] = c_sig * env

    # Subtle rhythmic hi-hat pulse every 0.5s
    beat_samples = int(SR * 0.5)
    rng = np.random.default_rng(123)
    for b in range(0, n, beat_samples):
        hl = min(int(SR * 0.03), n - b)
        ht = np.arange(hl, dtype=np.float32) / SR
        sig[b:b + hl] += rng.normal(0, 0.04, hl).astype(np.float32) * np.exp(-ht * 90)

    sig *= 0.09  # low BGM volume so voiceover stays crisp
    return np.stack([sig, sig], axis=1)


def read_wav_float(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        raw = wf.readframes(wf.getnframes())
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        return arr.reshape(-1, 2)


def build_master_audio(durations: list[float]) -> str:
    total_sec = sum(durations)
    total_samples = int(math.ceil(total_sec * SR))
    mix = synth_bgm(total_sec + 0.5)[:total_samples]

    cursor = 0
    for sc, dur in zip(SCENES, durations):
        vo_path = os.path.join(BUILD_DIR, f"vo_{sc['id']}.wav")
        vo = read_wav_float(vo_path)
        end_vo = min(total_samples, cursor + len(vo))
        mix[cursor:end_vo] += vo[:end_vo - cursor] * 0.95

        sfx = synth_sfx(sc["sfx"])
        end_sfx = min(total_samples, cursor + len(sfx))
        mix[cursor:end_sfx] += sfx[:end_sfx - cursor]

        cursor += int(round(dur * SR))

    mix = np.clip(mix, -0.98, 0.98)
    out_wav = os.path.join(BUILD_DIR, "master_audio.wav")
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out_wav


# --- Visual Helpers ---
def make_grid_bg() -> Image.Image:
    img = Image.new("RGB", (MAIN_W, MAIN_H), (28, 30, 36))
    draw = ImageDraw.Draw(img)
    for x in range(0, MAIN_W, 36):
        draw.line([(x, 0), (x, MAIN_H)], fill=(42, 46, 54), width=1)
    for y in range(0, MAIN_H, 36):
        draw.line([(0, y), (MAIN_W, y)], fill=(42, 46, 54), width=1)
    return img


def make_paper_bg() -> Image.Image:
    rng = np.random.default_rng(7)
    base = np.full((MAIN_H, MAIN_W), 226, dtype=np.float32)
    noise = rng.normal(0, 5.5, (MAIN_H, MAIN_W)).astype(np.float32)
    yy, xx = np.mgrid[0:MAIN_H, 0:MAIN_W]
    dist = np.sqrt(((xx - MAIN_W / 2) / (MAIN_W / 1.7)) ** 2 + ((yy - MAIN_H / 2) / (MAIN_H / 1.4)) ** 2)
    vignette = np.clip(1.0 - 0.35 * (dist ** 2), 0.55, 1.0)
    arr = np.clip((base + noise) * vignette, 0, 255).astype(np.uint8)
    return Image.fromarray(np.stack([arr, arr, arr], axis=2), mode="RGB")


def draw_outlined_text(draw: ImageDraw.Draw, xy, text, font, fill=(255, 255, 255), stroke_fill=(0, 0, 0), stroke_width=5, anchor="mm"):
    draw.text((xy[0] + 2, xy[1] + 3), text, font=font, fill=(0, 0, 0), anchor=anchor, stroke_width=stroke_width, stroke_fill=(0, 0, 0))
    draw.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke_width, stroke_fill=stroke_fill)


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


def render_video(durations: list[float], audio_path: str):
    # Preload assets
    tea_stall = Image.open(os.path.join(ASSETS_DIR, "boi_canh_quan_tra_da.png")).convert("RGB")
    tea_stall_fit = tea_stall.resize((MAIN_W, MAIN_H), Image.Resampling.LANCZOS)
    tea_stall_blur = tea_stall_fit.filter(ImageFilter.GaussianBlur(radius=6))
    grid_bg = make_grid_bg()
    paper_bg = make_paper_bg()

    poses = {}
    for fn in os.listdir(POSES_DIR):
        if fn.endswith(".png"):
            im = Image.open(os.path.join(POSES_DIR, fn)).convert("RGBA")
            # Resize pose height to ~275px keeping aspect ratio
            th = 275
            tw = int(im.width * (th / im.height))
            poses[fn] = im.resize((tw, th), Image.Resampling.LANCZOS)

    font_top = ImageFont.truetype(FONT_BOLD, 46)
    font_head = ImageFont.truetype(FONT_BOLD, 34)
    font_sub = ImageFont.truetype(FONT_BOLD, 24)
    font_body = ImageFont.truetype(FONT_BOLD, 20)
    font_small = ImageFont.truetype(FONT_BOLD, 18)

    # Pre-build outer blurred canvas from tea_stall for top/bottom bars
    outer_base = tea_stall.resize((W, H), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=22))
    # Slightly darken top/bottom bars for contrast
    dark_overlay = Image.new("RGBA", (W, H), (15, 18, 28, 90))
    outer_base = Image.alpha_composite(outer_base.convert("RGBA"), dark_overlay).convert("RGB")

    # Pre-draw static top & bottom title text onto outer_base
    odraw = ImageDraw.Draw(outer_base)
    draw_outlined_text(odraw, (W // 2, 78), "Giải thích về", font_top, fill=(255, 235, 59), stroke_width=6)
    draw_outlined_text(odraw, (W // 2, H - 78), "Đế chế trà đá vỉa hè", font_top, fill=(255, 235, 59), stroke_width=6)

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", audio_path,
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", OUT_VIDEO,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    for sc, dur in zip(SCENES, durations):
        n_frames = int(round(dur * FPS))
        for f in range(n_frames):
            t = f / FPS
            # 1. Select main 16:9 background
            if sc["bg"] == "tea_stall":
                # Subtle Ken Burns slow zoom (1.0 -> 1.06)
                scale = 1.0 + 0.06 * (t / max(dur, 0.1))
                zw, zh = int(MAIN_W * scale), int(MAIN_H * scale)
                zimg = tea_stall_fit.resize((zw, zh), Image.Resampling.BILINEAR)
                x0, y0 = (zw - MAIN_W) // 2, (zh - MAIN_H) // 2
                main = zimg.crop((x0, y0, x0 + MAIN_W, y0 + MAIN_H)).convert("RGBA")
            elif sc["bg"] == "tea_stall_blur":
                main = tea_stall_blur.copy().convert("RGBA")
            elif sc["bg"] == "grid":
                main = grid_bg.copy().convert("RGBA")
            else:
                main = paper_bg.copy().convert("RGBA")

            mdraw = ImageDraw.Draw(main)

            # 2. Mascot with pop-in & talking bounce
            if sc.get("pose"):
                p_im = poses[sc["pose"]]
                # Pop-in during first 0.22s
                if t < 0.22:
                    prog = t / 0.22
                    pop_s = 0.5 + 0.58 * math.sin(prog * math.pi * 0.65)
                else:
                    pop_s = 1.0
                # Gentle talking bob & wiggle
                bob_y = int(math.sin(t * 9.0) * 5)
                angle = math.sin(t * 4.5) * 2.2
                pw = max(10, int(p_im.width * pop_s))
                ph = max(10, int(p_im.height * pop_s))
                p_cur = p_im.resize((pw, ph), Image.Resampling.BILINEAR).rotate(angle, resample=Image.Resampling.BILINEAR, expand=True)
                if sc.get("pose_side") == "right":
                    px = MAIN_W - p_cur.width - 20
                else:
                    px = 20
                py = MAIN_H - p_cur.height + 12 + bob_y
                main.alpha_composite(p_cur, (px, py))

            # 3. Scene-specific graphics & kinetic text
            if sc.get("sub_badges"):
                # Scene 1: headline + 3 staggered red badges
                draw_outlined_text(mdraw, (MAIN_W // 2, 58), sc["headline"], font_head, fill=(255, 255, 255), stroke_width=5)
                for idx, badge in enumerate(sc["sub_badges"]):
                    appear_t = 1.6 + idx * 1.1
                    if t >= appear_t:
                        bx = 135 + idx * 225
                        by = 345
                        mdraw.rounded_rectangle([bx - 98, by - 26, bx + 98, by + 26], radius=12, fill=(211, 47, 47, 235), outline=(255, 255, 255), width=3)
                        draw_outlined_text(mdraw, (bx, by), badge, font_small, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("math_box"):
                # Scene 3: staggered cost equation on the right side
                draw_outlined_text(mdraw, (470, 58), "BÀI TOÁN GIÁ VỐN", font_head, fill=(255, 235, 59), stroke_width=5)
                for idx, line in enumerate(sc["math_box"]):
                    if t >= 0.4 + idx * 2.0:
                        by = 145 + idx * 78
                        color = (76, 175, 80, 230) if idx == 2 else (45, 52, 68, 235)
                        mdraw.rounded_rectangle([275, by - 28, 690, by + 28], radius=14, fill=color, outline=(255, 255, 255), width=2)
                        draw_outlined_text(mdraw, (482, by), line, font_body, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("chart"):
                # Scene 4: animated bar chart comparing gross profit margin
                draw_outlined_text(mdraw, (485, 48), "BIÊN LỢI NHUẬN GỘP (%)", font_sub, fill=(0, 229, 255), stroke_width=4)
                base_y = 335
                max_bar_h = 210
                prog = min(1.0, max(0.0, (t - 0.5) / 1.4))
                ease = 1 - (1 - prog) ** 3
                for idx, (label, val, col) in enumerate(sc["chart"]):
                    cx = 345 + idx * 140
                    bh = int((val / 100.0) * max_bar_h * ease)
                    mdraw.rounded_rectangle([cx - 42, base_y - bh, cx + 42, base_y], radius=8, fill=col + (245,), outline=(255, 255, 255), width=2)
                    draw_outlined_text(mdraw, (cx, base_y - bh - 20), f"{int(val * ease)}%", font_sub, fill=(255, 235, 59), stroke_width=3)
                    draw_outlined_text(mdraw, (cx, base_y + 24), label, font_small, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("def_box"):
                db = sc["def_box"]
                bx0, by0, bx1, by1 = 270, 75, 695, 330
                mdraw.rounded_rectangle([bx0, by0, bx1, by1], radius=18, fill=db["color"] + (235,), outline=(255, 255, 255), width=3)
                cx = (bx0 + bx1) // 2
                draw_outlined_text(mdraw, (cx, by0 + 42), db["title"], font_sub, fill=(255, 235, 59), stroke_width=3)
                draw_outlined_text(mdraw, (cx, by0 + 78), db["subtitle"], font_small, fill=(224, 247, 250), stroke_width=2)
                lines = wrap_text(db["body"], font_body, (bx1 - bx0) - 36)
                for li, ln in enumerate(lines):
                    draw_outlined_text(mdraw, (cx, by0 + 135 + li * 34), ln, font_body, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("headline"):
                cx = 475 if sc.get("pose_side") == "left" else 240
                draw_outlined_text(mdraw, (cx, 150), sc["headline"], font_head, fill=(255, 235, 59), stroke_width=5)
                if sc.get("subline") and t >= 0.7:
                    lines = wrap_text(sc["subline"], font_sub, 420)
                    for li, ln in enumerate(lines):
                        draw_outlined_text(mdraw, (cx, 225 + li * 38), ln, font_sub, fill=(255, 255, 255), stroke_width=4)

            # 4. Composite onto 720x720 outer canvas
            frame = outer_base.copy()
            frame.paste(main.convert("RGB"), (0, MAIN_Y))
            proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed with code {proc.returncode}")
    print(f"DONE! Video saved to: {OUT_VIDEO}")


def main():
    durations = generate_tts()
    audio_path = build_master_audio(durations)
    render_video(durations, audio_path)


if __name__ == "__main__":
    main()
