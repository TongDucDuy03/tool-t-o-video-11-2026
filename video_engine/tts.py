import asyncio
import hashlib
import json
import subprocess
import wave
from pathlib import Path

import edge_tts
import numpy as np

SR = 44100
TTS_CACHE_VERSION = "v2"  # Bump this whenever EQ/compressor/trim pipeline changes


def get_duration(path: str | Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "quiet", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ]).decode().strip()
    return float(out)


def _clean_text(text: str) -> str:
    return text.replace("—", ",").replace("...", ",").replace("  ", " ").strip()


def _cache_key(text: str, voice: str, rate: str) -> str:
    raw = f"{TTS_CACHE_VERSION}|{voice}|{rate}|{_clean_text(text)}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def _detect_leading_silence_sec(wav_path: Path, threshold_db: float = -42.0) -> float:
    """Measure exact leading silence trimmed so word timestamps stay 100% synced."""
    with wave.open(str(wav_path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if wf.getnchannels() == 2:
            arr = arr.reshape(-1, 2).mean(axis=1)
    thresh = 10 ** (threshold_db / 20.0)
    idx = np.where(np.abs(arr) > thresh)[0]
    if len(idx) == 0:
        return 0.0
    return max(0.0, (idx[0] / SR) - 0.02)


async def _synth_edge_once(text: str, voice: str, rate: str, mp3_path: Path) -> list[dict]:
    words = []
    audio_buf = bytearray()
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary")
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio_buf.extend(chunk["data"])
        elif chunk["type"] == "WordBoundary":
            start = chunk["offset"] / 1e7
            end = (chunk["offset"] + chunk["duration"]) / 1e7
            words.append({"text": chunk["text"], "start": round(start, 3), "end": round(end, 3)})
    if len(audio_buf) < 1000:
        raise RuntimeError("Empty audio received from edge-tts")
    mp3_path.write_bytes(audio_buf)
    return words


def _fallback_gtts(text: str, mp3_path: Path) -> list[dict]:
    from gtts import gTTS
    gTTS(text=text, lang="vi", slow=False).save(str(mp3_path))
    dur = get_duration(mp3_path)
    tokens = text.split()
    if not tokens:
        return []
    step = dur / len(tokens)
    return [
        {"text": tok, "start": round(i * step, 3), "end": round((i + 1) * step, 3)}
        for i, tok in enumerate(tokens)
    ]


async def synthesize_scenes(
    scenes: list[dict],
    cache_dir: Path,
    voice: str = "vi-VN-NamMinhNeural",
    rate: str = "+15%",
    scene_gap: float = 0.22,
) -> list[dict]:
    """Synthesize TTS for all scenes with versioned SHA256 content-based caching.
    - Only trims leading & trailing silence (preserves natural mid-sentence pauses).
    - Marks fallback gTTS entries with fallback=True and auto-retries edge-tts on next run.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    results = []

    for sc in scenes:
        text = _clean_text(sc["text"])
        key = _cache_key(text, voice, rate)
        mp3_raw = cache_dir / f"{key}.mp3"
        wav_raw = cache_dir / f"{key}_raw.wav"
        wav_out = cache_dir / f"{key}.wav"
        meta_out = cache_dir / f"{key}.json"

        # Use cache ONLY if it exists AND was not a temporary gTTS fallback
        if wav_out.exists() and meta_out.exists():
            meta = json.loads(meta_out.read_text(encoding="utf-8"))
            if not meta.get("fallback", False):
                results.append({
                    "id": sc["id"],
                    "wav_path": wav_out,
                    "duration": meta["duration"],
                    "speech_duration": meta["speech_duration"],
                    "words": meta["words"],
                    "cached": True,
                    "fallback": False,
                })
                continue
            print(f"[TTS] Scene {sc['id']:02d}: cached entry was gTTS fallback — retrying edge-tts...")

        words = None
        used_fallback = False
        for attempt in range(3):
            try:
                words = await _synth_edge_once(text, voice, rate, mp3_raw)
                await asyncio.sleep(0.25)
                break
            except Exception as e:
                if attempt == 2:
                    print(f"[TTS] Warning: edge-tts failed on scene {sc['id']} ({e}); falling back to gTTS (will retry next run).")
                    words = _fallback_gtts(text, mp3_raw)
                    used_fallback = True
                else:
                    await asyncio.sleep(1.2 * (attempt + 1))

        raw_filter = "atempo=1.15" if used_fallback else "anull"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(mp3_raw),
            "-af", raw_filter, "-ar", str(SR), "-ac", "2", str(wav_raw),
        ], check=True)
        lead_trim = _detect_leading_silence_sec(wav_raw)

        # Trim ONLY leading & trailing silence (keep natural mid-sentence pauses)
        af = (
            f"atrim=start={lead_trim:.3f},asetpts=PTS-STARTPTS,"
            "areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-42dB,areverse,"
            "equalizer=f=130:width_type=h:width=90:g=2.0,"
            "equalizer=f=3200:width_type=h:width=1300:g=2.5,"
            "acompressor=threshold=-18dB:ratio=2.8:attack=10:release=120:makeup=2.0"
        )
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(wav_raw),
            "-af", af, "-ar", str(SR), "-ac", "2", str(wav_out),
        ], check=True)
        wav_raw.unlink(missing_ok=True)

        speech_dur = get_duration(wav_out)
        scale = (1.0 / 1.15) if used_fallback else 1.0
        synced_words = []
        for w in (words or []):
            s = max(0.0, round(w["start"] * scale - lead_trim, 3))
            e = max(s + 0.05, min(speech_dur, round(w["end"] * scale - lead_trim, 3)))
            synced_words.append({"text": w["text"], "start": s, "end": e})

        total_dur = round(speech_dur + scene_gap, 3)
        meta = {
            "version": TTS_CACHE_VERSION,
            "text": text,
            "voice": voice,
            "rate": rate,
            "fallback": used_fallback,
            "speech_duration": round(speech_dur, 3),
            "duration": total_dur,
            "words": synced_words,
        }
        meta_out.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[TTS] Scene {sc['id']:02d}: {total_dur:.2f}s ({len(synced_words)} words){' [gTTS-fallback]' if used_fallback else ''}")

        results.append({
            "id": sc["id"],
            "wav_path": wav_out,
            "duration": total_dur,
            "speech_duration": meta["speech_duration"],
            "words": synced_words,
            "cached": False,
            "fallback": used_fallback,
        })

    return results
