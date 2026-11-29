import asyncio
import multiprocessing
import os
import subprocess
import time
from pathlib import Path

import yaml
from PIL import Image, ImageFilter, ImageFont

from .audio import build_master_audio, compute_mouth_states
from .tts import synthesize_scenes
from .visuals import (
    FONT_BOLD,
    build_outer_canvas,
    build_subtitle_chunks,
    check_text_overflow,
    draw_karaoke_subtitle,
    get_spec,
    has_heavy_overlay,
    make_grid_bg,
    make_paper_bg,
    render_scene_frame,
    validate_scene_triggers,
)


def _load_pose_pair(poses_dir: Path, pose_name: str | None, scale: float):
    if not pose_name:
        return None, None
    p_closed = poses_dir / pose_name
    if not p_closed.exists():
        return None, None

    def _fit(p: Path) -> Image.Image:
        im = Image.open(p).convert("RGBA")
        th = int(round(270 * scale))
        tw = int(round(im.width * (th / im.height)))
        return im.resize((tw, th), Image.Resampling.LANCZOS)

    closed_im = _fit(p_closed)
    p_open = poses_dir / f"{p_closed.stem}_open{p_closed.suffix}"
    open_im = _fit(p_open) if p_open.exists() else None
    return closed_im, open_im


def _cover_crop_resize(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Aspect-preserving center-crop + resize (essential for 9:16 1:1 square main stage)."""
    src_ratio = im.width / im.height
    tgt_ratio = target_w / target_h
    if src_ratio > tgt_ratio:
        new_w = int(round(im.height * tgt_ratio))
        x0 = (im.width - new_w) // 2
        im = im.crop((x0, 0, x0 + new_w, im.height))
    elif src_ratio < tgt_ratio:
        new_h = int(round(im.width / tgt_ratio))
        y0 = (im.height - new_h) // 2
        im = im.crop((0, y0, im.width, y0 + new_h))
    return im.resize((target_w, target_h), Image.Resampling.LANCZOS)


def _load_bg(scenes_dir: Path, bg_key: str, mw: int, mh: int, darken_blur: bool = False) -> tuple[Image.Image, bool]:
    if bg_key == "grid":
        return make_grid_bg(mw, mh), False
    if bg_key == "paper":
        return make_paper_bg(mw, mh), False

    is_blur = bg_key.endswith("_blur")
    base_name = bg_key[:-5] if is_blur else bg_key
    src_path = None
    for ext in (".jpg", ".png"):
        cand = scenes_dir / f"{base_name}{ext}"
        if cand.exists():
            src_path = cand
            break
    if src_path is None:
        imgs = list(scenes_dir.glob("*.jpg")) + list(scenes_dir.glob("*.png"))
        if not imgs:
            return make_grid_bg(mw, mh), False
        src_path = imgs[0]

    im = Image.open(src_path).convert("RGB")
    if is_blur:
        im = _cover_crop_resize(im, mw, mh).filter(ImageFilter.GaussianBlur(radius=max(2, int(round(6 * (mw / 720.0))))))
        return im, False

    sw, sh = int(round(mw * 1.12)), int(round(mh * 1.12))
    im = _cover_crop_resize(im, sw, sh)
    # Pre-bake blur & darken ONCE per scene instead of every frame (3-5x faster!)
    if darken_blur:
        im = im.filter(ImageFilter.GaussianBlur(radius=max(1, int(round(3 * (mw / 720.0))))))
        im = Image.alpha_composite(im.convert("RGBA"), Image.new("RGBA", (sw, sh), (10, 14, 24, 125))).convert("RGB")
    return im, True


def _render_scene_worker(job: dict) -> str:
    sc = job["scene"]
    res = job["tts"]
    spec = job["spec"]
    fps = job["fps"]
    seg_path = Path(job["seg_path"])
    scenes_dir = Path(job["scenes_dir"])
    poses_dir = Path(job["poses_dir"])
    outer_path = Path(job["outer_path"])

    w, h = spec["w"], spec["h"]
    mw, mh, my = spec["main_w"], spec["main_h"], spec["main_y"]
    s = spec["scale"]

    outer_base = Image.open(outer_path).convert("RGB")
    bg_img, is_photo = _load_bg(scenes_dir, sc["bg"], mw, mh, darken_blur=has_heavy_overlay(sc))
    pose_closed, pose_open = _load_pose_pair(poses_dir, sc.get("pose"), s)

    fonts = {
        "head": ImageFont.truetype(FONT_BOLD, max(12, int(round(32 * s)))),
        "sub": ImageFont.truetype(FONT_BOLD, max(10, int(round(23 * s)))),
        "body": ImageFont.truetype(FONT_BOLD, max(9, int(round(19 * s)))),
        "small": ImageFont.truetype(FONT_BOLD, max(8, int(round(16 * s)))),
        "kara": ImageFont.truetype(FONT_BOLD, max(11, int(round((28 if spec["fmt"] == "9:16" else 24) * s)))),
    }

    words = res["words"]
    sub_enabled = bool(job["subtitles"])
    sub_chunks = build_subtitle_chunks(words, chunk_size=4) if sub_enabled else []
    n_frames = res["n_frames"]
    dur = res["duration"]
    mouth_states = compute_mouth_states(Path(res["wav_path"]), fps, n_frames) if pose_open is not None else []

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        str(seg_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    for f in range(n_frames):
        t = f / fps
        mouth_open = mouth_states[f] if f < len(mouth_states) else False
        main = render_scene_frame(
            sc=sc, t=t, dur=dur,
            bg_img=bg_img, is_photo_bg=is_photo,
            pose_closed=pose_closed, pose_open=pose_open, mouth_open=mouth_open,
            words=words, spec=spec, fonts=fonts, subtitles_enabled=sub_enabled,
        )
        frame = outer_base.copy()
        frame.paste(main.convert("RGB"), (0, my))
        if sub_chunks:
            frame_rgba = frame.convert("RGBA")
            draw_karaoke_subtitle(frame_rgba, sub_chunks, t, spec, fonts["kara"])
            frame = frame_rgba.convert("RGB")
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on scene {sc['id']} (code {proc.returncode})")
    return str(seg_path)


def _render_one_format(
    cfg: dict,
    scenes: list[dict],
    tts_results: list[dict],
    master_audio: Path,
    project_dir: Path,
    build_dir: Path,
    fmt: str,
    fps: int,
    preview: bool,
    only_scene: int | None,
    workers: int,
) -> Path:
    spec = get_spec(fmt, preview=preview)
    for warn in check_text_overflow(scenes, spec):
        print(warn)

    scenes_dir = project_dir / "assets" / "scenes"
    poses_dir = project_dir / "assets" / "poses"
    fmt_tag = fmt.replace(":", "x") + ("_preview" if preview else "")
    seg_dir = build_dir / f"segs_{fmt_tag}"
    seg_dir.mkdir(parents=True, exist_ok=True)

    cover_name = cfg.get("cover_scene", scenes[0]["bg"])
    cover_img, _ = _load_bg(scenes_dir, cover_name, spec["main_w"], spec["main_h"])
    outer = build_outer_canvas(cover_img, cfg.get("title_top", "Giải thích về"), cfg.get("title_bottom", ""), spec)
    outer_path = seg_dir / "_outer.png"
    outer.save(outer_path)

    jobs = []
    for sc, res in zip(scenes, tts_results):
        seg_path = seg_dir / f"seg_{sc['id']:02d}.mp4"
        jobs.append({
            "scene": sc,
            "tts": {
                "id": res["id"],
                "wav_path": str(res["wav_path"]),
                "duration": res["duration"],
                "n_frames": res["n_frames"],
                "words": res["words"],
            },
            "spec": spec,
            "fps": fps,
            "seg_path": str(seg_path),
            "scenes_dir": str(scenes_dir),
            "poses_dir": str(poses_dir),
            "outer_path": str(outer_path),
            "subtitles": bool(cfg.get("subtitles", True)),
        })

    total_frames = sum(r["n_frames"] for r in tts_results)
    total_sec = total_frames / fps
    print(f"[RENDER] Format {fmt} ({spec['w']}x{spec['h']} @ {fps}fps) — {len(jobs)} scene(s), {total_frames} frames ({total_sec:.2f}s) using {workers} worker(s)...")
    t0 = time.time()
    if workers > 1 and len(jobs) > 1:
        with multiprocessing.Pool(processes=workers) as pool:
            seg_paths = pool.map(_render_scene_worker, jobs)
    else:
        seg_paths = [_render_scene_worker(j) for j in jobs]

    concat_file = seg_dir / "concat.txt"
    concat_file.write_text("\n".join(f"file '{Path(p).as_posix()}'" for p in seg_paths), encoding="utf-8")

    stem = cfg.get("output_name", project_dir.name)
    out_name = f"{stem}_scene{only_scene:02d}_{fmt_tag}.mp4" if only_scene is not None else f"{stem}_{fmt_tag}.mp4"
    out_path = project_dir / out_name

    # Exact duration -t (NO -shortest!) so zero tail frames are ever dropped
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-i", str(master_audio),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{total_sec:.6f}", str(out_path),
    ], check=True)
    print(f"[DONE] {out_path} ({time.time() - t0:.1f}s)")
    return out_path


def run_project(
    project_dir: Path,
    fmt: str = "1:1",
    preview: bool = False,
    only_scene: int | None = None,
    workers: int | None = None,
):
    yaml_path = project_dir / "kich_ban.yaml"
    if not yaml_path.exists():
        raise FileNotFoundError(f"Missing {yaml_path}")

    cfg = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    scenes = cfg["scenes"]
    if only_scene is not None:
        scenes = [sc for sc in scenes if sc["id"] == only_scene]
        if not scenes:
            raise ValueError(f"Scene ID {only_scene} not found in {yaml_path}")

    fps = 15 if preview else int(cfg.get("fps", 30))
    build_dir = project_dir / "build_v2"
    cache_dir = project_dir / "tts_cache"
    voice = cfg.get("voice", "vi-VN-NamMinhNeural")
    rate = cfg.get("rate", "+15%")

    t_start = time.time()
    tts_results = asyncio.run(synthesize_scenes(scenes, cache_dir, voice=voice, rate=rate))

    # Quantize EVERY scene duration to an exact frame multiple BEFORE building master audio (0.00s A/V drift!)
    for r in tts_results:
        n_frames = max(1, int(round(r["duration"] * fps)))
        r["n_frames"] = n_frames
        r["duration"] = n_frames / fps

    for warn in validate_scene_triggers(scenes, tts_results):
        print(warn)

    cached_cnt = sum(1 for r in tts_results if r["cached"])
    fallback_cnt = sum(1 for r in tts_results if r.get("fallback"))
    total_dur = sum(r["duration"] for r in tts_results)
    print(f"[TTS] Ready: {len(tts_results)} scene(s) ({cached_cnt} cached, {fallback_cnt} gTTS-fallback), exact {total_dur:.2f}s ({total_dur/60:.2f} min)")

    master_audio = build_master_audio(
        scenes=scenes,
        tts_results=tts_results,
        build_dir=build_dir,
        project_dir=project_dir,
        bgm_file=cfg.get("bgm_file"),
    )

    n_workers = workers or max(1, (os.cpu_count() or 2) // 2)
    formats = ["1:1", "16:9", "9:16"] if fmt == "all" else [fmt]
    outputs = []
    for f in formats:
        outputs.append(_render_one_format(
            cfg=cfg, scenes=scenes, tts_results=tts_results,
            master_audio=master_audio, project_dir=project_dir, build_dir=build_dir,
            fmt=f, fps=fps, preview=preview, only_scene=only_scene, workers=n_workers,
        ))
    print(f"[ALL DONE] Total elapsed: {time.time() - t_start:.1f}s")
    return outputs
