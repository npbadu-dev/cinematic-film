#!/usr/bin/env python3
"""Default narrator: the locked Kokoro voice. Makes the MP3, the narration track and word timings.

  pip install -r requirements-voice.txt
  python3 kokoro_voice.py --project my-film                # short film (holds 1.5 s after the voice)
  python3 kokoro_voice.py --project my-film --tail 0       # one part of a long film
  python3 kokoro_voice.py --selftest                       # must match assets/voice/reference.mp3

Reads   script.json ("spoken", optional "gap_after" per line)
Writes  audio/narration.mp3 (deliver this), audio/narration.m4a, audio/timing.json

The voice settings below are approved by the user. Do not change them or add options for them.
Model files come from the kokoro-onnx GitHub release and are checked by SHA-256.
"""
import argparse, hashlib, json, pathlib, re, subprocess, sys, tempfile, urllib.request

VOICE, SPEED, LANG = "am_michael", 1.0, "en-us"
SENTENCE_PAUSE, CLAUSE_PAUSE = 0.12, 0.05
GAP, TAKE_GAP, END_GAP, MAX_GAP = 0.2, 0.25, 0.3, 0.4
LOUDNORM = "loudnorm=I=-16:TP=-1.5:LRA=11"

SKILL = pathlib.Path(__file__).resolve().parent.parent
CACHE = pathlib.Path.home() / ".cache" / "cinematic-kokoro"
RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = {"kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
         "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"}


def fetch():
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, want in FILES.items():
        p = CACHE / name
        if not p.exists():
            print("downloading", name)
            tmp = p.with_suffix(".part")
            urllib.request.urlretrieve(RELEASE + name, tmp)
            tmp.rename(p)
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        if h.hexdigest() != want:
            sys.exit(f"{p} does not match the approved model file; delete it and run again")
    timed = CACHE / "kokoro-v1.0-timed.onnx"
    if not timed.exists():
        # expose the model's own durations as an output; the audio is unchanged
        import onnx
        from onnx import TensorProto, helper
        m = onnx.load(str(CACHE / "kokoro-v1.0.onnx"))
        m.graph.node.append(helper.make_node("Identity", ["/encoder/Clip_output_0"], ["duration"]))
        m.graph.output.append(helper.make_tensor_value_info("duration", TensorProto.FLOAT, None))
        onnx.save(m, str(timed))
    return timed


def word_times(kokoro, text, timings, offset):
    """Share the spoken phonemes among the words by each word's own phoneme count."""
    words = [(m.group(), m.start()) for m in re.finditer(r"\S+", text) if re.search(r"\w", m.group())]
    ph = [t for t in timings if t.phoneme.strip() and t.phoneme not in ';:,.!?¡¿—…"«»“”()']
    if not words or not ph:
        return []
    size = [max(1, len(re.sub(r"[\s;:,.!?]", "", kokoro.tokenizer.phonemize(w, LANG)))) for w, _ in words]
    out, done = [], 0
    for (w, at), n in zip(words, size):
        a = min(len(ph) - 1, round(done / sum(size) * len(ph)))
        done += n
        b = max(a, min(len(ph) - 1, round(done / sum(size) * len(ph)) - 1))
        out.append({"w": w, "at": at, "start": round(offset + ph[a].start, 3), "end": round(offset + ph[b].end, 3)})
    return out


def synth(script):
    import numpy as np
    from kokoro_onnx import Kokoro
    kokoro = Kokoro(str(fetch()), str(CACHE / "voices-v1.0.bin"))
    if not kokoro.has_timings:
        sys.exit("the model reports no timings; check the package versions in requirements-voice.txt")
    lines = [(t["take"], l, i == len(t["lines"]) - 1) for t in script["takes"] for i, l in enumerate(t["lines"])]
    audio, segs, n, sr = [], [], 0, 24000
    for k, (take, line, take_end) in enumerate(lines):
        say = re.sub(r"\.\.\.|…", "", line["spoken"])     # ellipses make the voice stall
        a, sr, tm = kokoro.create_timed(say, voice=VOICE, speed=SPEED, lang=LANG,
                                        sentence_pause=SENTENCE_PAUSE, clause_pause=CLAUSE_PAUSE)
        gap = END_GAP if k == len(lines) - 1 else (TAKE_GAP if take_end else GAP)
        gap = min(MAX_GAP, line.get("gap_after", gap))
        start, d = n / sr, len(a) / sr
        segs.append({"id": line["id"], "scene": take, "caption": line["text"], "vo": say,
                     "start": round(start, 3), "end": round(start + d, 3), "duration": round(d, 3),
                     "words": word_times(kokoro, say, tm, start)})
        silence = np.zeros(int(sr * gap))
        audio += [a, silence]
        n += len(a) + len(silence)
    return np.concatenate(audio), sr, segs


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, args)], check=True)


def build(script, adir, tail):
    import soundfile as sf
    x, sr, segs = synth(script)
    adir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav = pathlib.Path(tmp) / "full.wav"
        sf.write(wav, x, sr)
        ff("-i", wav, "-af", LOUDNORM, "-ar", "48000", "-b:a", "192k", adir / "narration.mp3")
        ff("-i", wav, "-af", LOUDNORM, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", adir / "narration.m4a")
    voice = len(x) / sr
    (adir / "timing.json").write_text(json.dumps({"total_duration": round(voice + tail, 3), "lead_in": 0.0,
                                                  "tail_out": tail, "tempo": 1.0, "segments": segs}, indent=1))
    print(f"{VOICE} at {SPEED}x: {voice:.2f}s of narration, {len(segs)} lines -> {adir}")
    return voice


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project")
    ap.add_argument("--tail", type=float, default=1.5)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        script = json.loads((SKILL / "assets/voice/reference-script.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            got = build(script, pathlib.Path(tmp), 0.0)
        want = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                     str(SKILL / "assets/voice/reference.mp3")], capture_output=True, text=True).stdout)
        if abs(got - want) > 0.15:
            sys.exit(f"FAILED: {got:.2f}s, reference is {want:.2f}s. Do not deliver; tell the user.")
        print(f"OK: matches the reference length ({want:.2f}s)")
    elif a.project:
        proj = pathlib.Path(a.project)
        build(json.loads((proj / "script.json").read_text()), proj / "audio", a.tail)
    else:
        ap.error("give --project or --selftest")


if __name__ == "__main__":
    main()
