import math
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 44100


def _read_wav_float(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if wf.getnchannels() == 1:
            return np.stack([arr, arr], axis=1)
        return arr.reshape(-1, 2)


def _write_wav_float(path: Path, arr: np.ndarray):
    arr = np.clip(arr, -0.99, 0.99)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((arr * 32767).astype(np.int16).tobytes())


def _load_audio_any(path: Path, tmp_dir: Path) -> np.ndarray:
    tmp_wav = tmp_dir / f"_conv_{path.stem}.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(path),
        "-ar", str(SR), "-ac", "2", str(tmp_wav),
    ], check=True)
    arr = _read_wav_float(tmp_wav)
    tmp_wav.unlink(missing_ok=True)
    return arr


def _synth_sfx_fallback(kind: str) -> np.ndarray:
    if kind == "pop":
        t = np.linspace(0, 0.11, int(SR * 0.11), endpoint=False)
        freq = 360 + 540 * np.exp(-t * 38)
        sig = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 30) * 0.30
    elif kind == "ding":
        t = np.linspace(0, 0.42, int(SR * 0.42), endpoint=False)
        sig = (np.sin(2 * np.pi * 1046.5 * t) + 0.45 * np.sin(2 * np.pi * 1568.0 * t)) * np.exp(-t * 8.5) * 0.18
    elif kind == "chaching":
        t = np.linspace(0, 0.48, int(SR * 0.48), endpoint=False)
        s1 = np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 16) * (t < 0.11)
        t2 = np.maximum(0, t - 0.085)
        s2 = (np.sin(2 * np.pi * 2093.0 * t2) + 0.4 * np.sin(2 * np.pi * 2637.0 * t2)) * np.exp(-t2 * 9.5) * (t >= 0.085)
        sig = (s1 + s2) * 0.18
    elif kind == "thud":
        t = np.linspace(0, 0.22, int(SR * 0.22), endpoint=False)
        freq = 135 * np.exp(-t * 18) + 42
        sig = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 14) * 0.32
    else:  # whoosh
        t = np.linspace(0, 0.20, int(SR * 0.20), endpoint=False)
        noise = np.random.default_rng(42).normal(0, 1, len(t))
        env = np.sin(np.pi * t / 0.20) ** 2
        sig = np.convolve(noise, np.ones(16) / 16, mode="same") * env * 0.22
    return np.stack([sig, sig], axis=1).astype(np.float32)


def _synth_bgm_fallback(total_sec: float, serious_ranges: list[tuple[float, float]]) -> np.ndarray:
    n = int(math.ceil(SR * total_sec))
    upbeat = [
        [293.66, 369.99, 440.00, 554.37],
        [246.94, 293.66, 369.99, 440.00],
        [196.00, 246.94, 293.66, 369.99],
        [220.00, 277.18, 329.63, 392.00],
    ]
    serious = [
        [220.00, 261.63, 329.63],
        [174.61, 220.00, 261.63],
        [146.83, 174.61, 220.00],
        [164.81, 196.00, 246.94],
    ]
    step = int(SR * 2.0)
    sig = np.zeros(n, dtype=np.float32)
    for start in range(0, n, step):
        end = min(n, start + step)
        cur = start / SR
        in_ser = any(a <= cur <= b for a, b in serious_ranges)
        bank = serious if in_ser else upbeat
        idx = (start // step) % len(bank)
        seg_t = np.arange(end - start, dtype=np.float32) / SR
        env = np.minimum(1.0, seg_t / 0.10) * np.exp(-seg_t * 0.65)
        c_sig = np.zeros(end - start, dtype=np.float32)
        for f in bank[idx]:
            c_sig += np.sin(2 * np.pi * f * seg_t) * 0.20
        c_sig += np.sin(2 * np.pi * (bank[idx][0] / 2.0) * seg_t) * 0.34 * np.exp(-seg_t * 1.1)
        sig[start:end] = c_sig * env

    sig *= 0.18
    return np.stack([sig, sig], axis=1)


def _find_sfx_file(sfx_dirs: list[Path], name: str) -> Path | None:
    for d in sfx_dirs:
        if not d.exists():
            continue
        for ext in (".wav", ".mp3", ".ogg"):
            p = d / f"{name}{ext}"
            if p.exists():
                return p
    return None


def compute_mouth_states(
    wav_path: Path,
    fps: int,
    n_frames: int,
    open_thresh: float = 0.18,
    close_thresh: float = 0.10,
    min_hold: int = 3,
) -> list[bool]:
    """Compute smooth lip-sync open/closed states using dual-threshold hysteresis
    and a minimum hold duration (prevents 30fps flickering)."""
    arr = _read_wav_float(wav_path).mean(axis=1)
    spf = max(1, SR // fps)
    rms_vals = []
    for i in range(n_frames):
        chunk = arr[i * spf:(i + 1) * spf]
        rms_vals.append(float(np.sqrt(np.mean(chunk ** 2))) if len(chunk) else 0.0)
    peak = max(rms_vals) if rms_vals else 1.0
    norm = [v / peak if peak > 1e-5 else 0.0 for v in rms_vals]

    states = []
    is_open = False
    hold = 0
    for val in norm:
        if hold > 0:
            hold -= 1
        else:
            if not is_open and val >= open_thresh:
                is_open = True
                hold = max(0, min_hold - 1)
            elif is_open and val <= close_thresh:
                is_open = False
                hold = max(0, min_hold - 1)
        states.append(is_open)
    return states


def build_master_audio(
    scenes: list[dict],
    tts_results: list[dict],
    build_dir: Path,
    project_dir: Path,
    bgm_file: str | None = None,
) -> Path:
    """Build frame-exact master audio:
    - Uses frame-quantized scene durations from tts_results so A/V drift is strictly 0.00s.
    - Supports real BGM/SFX with ffmpeg sidechaincompress ducking + loudnorm (-14 LUFS).
    - Pads/trims exact length with apad + -t to match video frame duration exactly.
    """
    build_dir.mkdir(parents=True, exist_ok=True)
    total_sec = sum(r["duration"] for r in tts_results)
    total_samples = int(round(total_sec * SR))

    voice_track = np.zeros((total_samples, 2), dtype=np.float32)
    sfx_track = np.zeros((total_samples, 2), dtype=np.float32)

    sfx_dirs = [
        project_dir / "assets" / "sfx",
        Path(__file__).resolve().parent / "sfx",
    ]
    sfx_cache: dict[str, np.ndarray] = {}
    serious_ranges: list[tuple[float, float]] = []

    acc_sec = 0.0
    for sc, res in zip(scenes, tts_results):
        cursor = int(round(acc_sec * SR))
        dur = res["duration"]
        if sc.get("mood") == "serious":
            serious_ranges.append((acc_sec, acc_sec + dur))

        vo = _read_wav_float(res["wav_path"])
        end_vo = min(total_samples, cursor + len(vo))
        if end_vo > cursor:
            voice_track[cursor:end_vo] += vo[:end_vo - cursor]

        sfx_name = sc.get("sfx")
        if sfx_name:
            if sfx_name not in sfx_cache:
                fp = _find_sfx_file(sfx_dirs, sfx_name)
                sfx_cache[sfx_name] = _load_audio_any(fp, build_dir) * 0.45 if fp else _synth_sfx_fallback(sfx_name)
            sx = sfx_cache[sfx_name]
            end_sx = min(total_samples, cursor + len(sx))
            if end_sx > cursor:
                sfx_track[cursor:end_sx] += sx[:end_sx - cursor]

        if sc.get("transition") and sc.get("transition") != "cut":
            if "whoosh" not in sfx_cache:
                fp = _find_sfx_file(sfx_dirs, "whoosh")
                sfx_cache["whoosh"] = _load_audio_any(fp, build_dir) * 0.35 if fp else _synth_sfx_fallback("whoosh")
            wx = sfx_cache["whoosh"]
            end_wx = min(total_samples, cursor + len(wx))
            if end_wx > cursor:
                sfx_track[cursor:end_wx] += wx[:end_wx - cursor] * 0.7

        acc_sec += dur

    voice_wav = build_dir / "_voice.wav"
    sfx_wav = build_dir / "_sfx.wav"
    bgm_wav = build_dir / "_bgm.wav"
    _write_wav_float(voice_wav, voice_track)
    _write_wav_float(sfx_wav, sfx_track)

    bgm_src = None
    if bgm_file:
        cand = (project_dir / bgm_file) if not Path(bgm_file).is_absolute() else Path(bgm_file)
        if cand.exists():
            bgm_src = cand
    if bgm_src is None:
        bgm_dir = project_dir / "assets" / "bgm"
        if bgm_dir.exists():
            for ext in ("*.mp3", "*.wav", "*.m4a"):
                found = list(bgm_dir.glob(ext))
                if found:
                    bgm_src = found[0]
                    break

    if bgm_src is not None:
        print(f"[AUDIO] Using real BGM: {bgm_src.name}")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(bgm_src),
            "-t", f"{total_sec:.6f}", "-ar", str(SR), "-ac", "2",
            "-af", "volume=0.22", str(bgm_wav),
        ], check=True)
    else:
        bgm_arr = _synth_bgm_fallback(total_sec + 0.5, serious_ranges)[:total_samples]
        _write_wav_float(bgm_wav, bgm_arr)

    out_audio = build_dir / "master_audio.wav"
    filter_complex = (
        "[0:a]asplit=2[vo_main][vo_sc];"
        "[1:a][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=320:makeup=1[bgm_duck];"
        "[vo_main][bgm_duck][2:a]amix=inputs=3:duration=first:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11,apad[out]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(voice_wav), "-i", str(bgm_wav), "-i", str(sfx_wav),
        "-filter_complex", filter_complex, "-map", "[out]",
        "-t", f"{total_sec:.6f}", "-ar", str(SR), "-ac", "2", str(out_audio),
    ], check=True)

    return out_audio
