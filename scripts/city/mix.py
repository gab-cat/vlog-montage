"""City cut, step 3: mix the soundtrack. The song plays from its mediaStart (or its "segments", joined with a short
crossfade), ducks under every talk shot, and each talk shot's own sound is cleaned, levelled and mixed in.
  python3 -I mix.py <work>
Per talk shot, edit.json can set duckDb (how far the music drops, default music.duck_db), duckEnd (film time the music
starts coming back, 0.25 s ramp) and talkEnd (film time the voice stops, when the picture runs on without it).
Writes montage/assets/audio/mix.wav (48 kHz stereo), normalised to -14 LUFS, true peak -1.5 dBTP."""
import json, pathlib, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # python -I leaves the script folder out
import findpython  # comes before numpy
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args:
    sys.exit(__doc__)
HERE = pathlib.Path(args[0]).resolve()  # the work folder: edit.json, footage/, montage/
edit = json.loads((HERE / "edit.json").read_text())
SR = 48000
m = edit["music"]
shots = edit["shots"]
body = shots[-1]["start"] + shots[-1]["duration"]
total = body + float(edit["end"]["hold"])
out_dir = HERE / "montage/assets/audio"
out_dir.mkdir(parents=True, exist_ok=True)
tmp = pathlib.Path(tempfile.mkdtemp())


def decode(path, start, dur, af=None):
    a = ["-af", af] if af else []
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(path), "-vn",
                        "-ac", "2", "-ar", str(SR), *a, "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).copy()


n = int(round(total * SR))
if m.get("segments"):
    # Song parts back to back, joined with a short equal-power crossfade centred on each splice.
    X = float(m.get("xfade", 0.03)); h = X / 2
    parts, film_t = [], 0.0
    for i, (a, b) in enumerate(m["segments"]):
        first, last = i == 0, i == len(m["segments"]) - 1
        dur = (b - a) if b is not None else (total - film_t) + 0.5
        seg = decode(HERE / m["src"], a - (0 if first else h), dur + (0 if first else h) + (0 if last else h))
        parts.append(seg); film_t += (b - a) if b is not None else 0
    music = parts[0]
    k = int(round(X * SR)); w = np.linspace(0, np.pi / 2, k)[:, None]
    for seg in parts[1:]:
        music = np.concatenate([music[:-k], music[-k:] * np.cos(w) + seg[:k] * np.sin(w), seg[k:]])
    music = music[:n]
else:
    music = decode(HERE / m["src"], m["mediaStart"], total + 0.5)[:n]
music = np.pad(music, ((0, n - len(music)), (0, 0)))
t = np.arange(n) / SR

# Gain envelope in dB: base gain, ducks under talk, fade out at the end.
env = np.full(n, float(m.get("gain_db", -6.0)))
duck = float(m.get("duck_db", -15.0))
DOWN = 0.30
for s in shots:
    if not s.get("talk"):
        continue
    a, b = s["start"], s["start"] + s["duration"]
    if s.get("duckEnd"):  # let the music back in early, e.g. for a chorus lead-in
        b, UP = float(s["duckEnd"]) + 0.25, 0.25
    else:
        UP = 0.18
    d = np.zeros(n)
    dk = float(s["duckDb"]) if s.get("duckDb") is not None else duck
    d[(t >= a) & (t < b - UP)] = dk
    ramp_in = (t >= a - DOWN) & (t < a)
    d[ramp_in] = dk * (t[ramp_in] - (a - DOWN)) / DOWN
    ramp_out = (t >= b - UP) & (t < b)
    d[ramp_out] = dk * (1 - (t[ramp_out] - (b - UP)) / UP)
    env += d
fo = float(m.get("fadeOut", 2.5))
lin = 10 ** (env / 20)
tail = t > total - fo
lin[tail] *= np.clip((total - t[tail]) / fo, 0, 1) ** 1.5
mix = music * lin[:, None]

# Talk: the clip's own sound, cleaned and levelled, with short fades so the cut never clicks.
for s in shots:
    if not s.get("talk"):
        continue
    sp = float(s.get("speed") or 1)  # a slowed or sped-up shot's voice keeps up with its picture
    voice = decode(HERE / "footage" / s["src"], s["in"], s["duration"] * sp, (f"atempo={sp}," if sp != 1 else "") +
                   "highpass=f=90,lowpass=f=12000,acompressor=threshold=-24dB:ratio=3:attack=8:release=120,"
                   "loudnorm=I=-15:TP=-2:LRA=6")
    k = min(len(voice), int(round(s["duration"] * SR)))
    fo_t = 0.04
    if s.get("talkEnd"):  # the voice stops before the picture does, so the music can come up alone
        k, fo_t = min(k, int(round((float(s["talkEnd"]) - s["start"]) * SR))), 0.10
    voice = voice[:k]
    f, g = min(int(0.04 * SR), k // 2), min(int(fo_t * SR), k // 2)
    voice[:f] *= np.linspace(0, 1, f)[:, None]
    voice[-g:] *= np.linspace(1, 0, g)[:, None]
    i0 = int(round(s["start"] * SR))
    mix[i0:i0 + k] += voice

raw = tmp / "raw.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(raw)],
               input=mix.astype(np.float32).tobytes(), check=True)
# Two-pass loudnorm to -14 LUFS.
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
      f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
out = out_dir / "mix.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", str(out)],
               check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
summary = r[r.rindex("Summary:"):]
I = [l for l in summary.splitlines() if l.strip().startswith("I:")][0].split()[1]
P = [l for l in summary.splitlines() if l.strip().startswith("Peak:")][0].split()[1]
print(f"{out.relative_to(HERE)}  {total:.2f} s  {I} LUFS  peak {P} dBTP")
