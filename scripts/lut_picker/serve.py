#!/usr/bin/env python3
"""LUT picker: a local page where Gab clicks through the LUT library on a real clip.

  python3 -I serve.py <clip.mp4> [--camera <camera LUT id>|none] [--port 8765] [--out <choice.json>]

Open http://127.0.0.1:<port>/ in the browser pane (preview_start with a .claude/launch.json entry).
The clip must be H.264 8-bit (make a 10 s cut with ffmpeg first; it stays in log).
"Use this look" writes --out (default: lut-choice.json next to the clip's folder) with the camera LUT,
the look, the strength, the upright.py --lut arguments and the edit.json grade.
"""
import http.server, json, pathlib, re, struct, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # python -I leaves the script folder out
import findpython  # comes before numpy
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
LIB = (HERE.parent.parent / "assets/luts").resolve()

CAMERAS = [
    ("camera/dji-osmo-pocket-4/dlog-to-rec709-v2", "DJI Pocket 4 D-Log, V2"),
    ("camera/dji-osmo-pocket-4/dlog-to-rec709-v1", "DJI Pocket 4 D-Log, V1"),
    ("camera/dji-osmo-pocket-4/dlog-to-rec709-vivid-v2", "DJI Pocket 4 D-Log vivid, V2"),
    ("camera/dji-osmo-pocket-4/dlog-to-rec709-vivid-v1", "DJI Pocket 4 D-Log vivid, V1"),
    ("camera/dji-osmo-pocket-3/dlogm-to-rec709", "DJI Pocket 3 D-Log M"),
    ("camera/apple-log2/apple-log2-to-rec709", "iPhone Apple Log 2"),
    ("none", "None, the footage is already normal"),
]
# folder, label, note, input ("rec709" looks follow the camera LUT; "log" looks replace it), title-case names
GROUPS = [
    ("looks/film", "Film stocks", "Film simulations from RawTherapee.", "rec709", True),
    ("looks/slay", "slay", "Five looks from slay.", "rec709", False),
    ("looks/dji", "DJI looks", "DJI's own seasonal looks.", "rec709", False),
    ("looks/gab", "Your LUTs", "Made for log footage, so they replace the camera LUT. Best at full strength.", "log", False),
    ("looks/color-grade-ai", "Color grade AI", "Corrections and looks from color-grade-ai.", "rec709", False),
]
SMALL = {"nc", "vc", "uc", "hc", "vs"}
NAMES = {
    "fuji-fp-100c": "Fuji FP-100C", "kodak-tri-x-400": "Kodak Tri-X 400", "ilford-hp-5-plus-400": "Ilford HP5 Plus 400",
    "fuji-superia-x-tra-800": "Fuji Superia X-TRA 800", "fuji-superia-200-xpro": "Fuji Superia 200 X-Pro",
    "lomography-x-pro-slide-200": "Lomography X-Pro Slide 200", "kodak-elite-color-200": "Kodak Elite Color 200",
}


def pretty(stem, title):
    if stem in NAMES:
        return NAMES[stem]
    words = stem.split("-")
    out = []
    for i, w in enumerate(words):
        if re.fullmatch(r"\d+[a-z]", w):
            w = w.upper()  # 400h -> 400H
        elif title or i == 0:
            w = w.upper() if (title and w in SMALL) else w.capitalize()
        out.append(w)
    return " ".join(out)


def catalogue():
    groups = []
    for folder, label, note, kind, title in GROUPS:
        d = LIB / folder
        looks = [{"id": f"{folder}/{c.stem}", "name": pretty(c.stem, title)} for c in sorted(d.glob("*.cube"))]
        if looks:
            groups.append({"id": folder, "label": label, "note": note, "input": kind, "looks": looks})
    cams = [{"id": i, "label": l} for i, l in CAMERAS if i == "none" or (LIB / f"{i}.cube").exists()]
    return cams, groups


def lut_file(lut_id):
    if not re.fullmatch(r"[a-z0-9][a-z0-9/_.-]*", lut_id) or ".." in lut_id:
        return None
    p = (LIB / f"{lut_id}.cube").resolve()
    return p if LIB in p.parents and p.is_file() else None


_cache = {}


def lut_bytes(p):
    if p not in _cache:
        size, nums = None, []
        for line in p.read_text(errors="ignore").splitlines():
            t = line.split()
            if not t:
                continue
            if t[0] == "LUT_3D_SIZE":
                size = int(t[1])
            elif len(t) == 3 and t[0][0] in "-.0123456789":
                nums.append(line)
        data = np.array(" ".join(nums).split(), dtype=np.float32)
        if not size or data.size != size ** 3 * 3:
            raise ValueError(f"{p.name} is not a 3D .cube LUT")
        _cache[p] = struct.pack("<I", size) + data.astype("<f4").tobytes()
    return _cache[p]


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__)
    clip = pathlib.Path(a[0]).resolve()
    opt = lambda f, d: a[a.index(f) + 1] if f in a else d
    port = int(opt("--port", 8765))
    camera = opt("--camera", CAMERAS[0][0])
    out = pathlib.Path(opt("--out", clip.parent.parent / "lut-choice.json")).resolve()
    cams, groups = catalogue()
    looks = {l["id"]: (g, l) for g in groups for l in g["looks"]}

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, code, body, ctype="application/json", extra=None):
            if isinstance(body, (dict, list)):
                body = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path, _, query = self.path.partition("?")
            if path == "/":
                return self.send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
            if path == "/api/catalogue":
                saved = json.loads(out.read_text()) if out.exists() else None
                return self.send(200, {"clip": clip.name, "cameras": cams, "camera": camera,
                                       "groups": groups, "saved": saved})
            if path == "/api/lut":
                m = re.fullmatch(r"id=([A-Za-z0-9/_.%-]+)", query)
                p = lut_file(m.group(1).replace("%2F", "/")) if m else None
                if not p:
                    return self.send(404, {"error": "no such LUT"})
                try:
                    return self.send(200, lut_bytes(p), "application/octet-stream")
                except ValueError as e:
                    return self.send(422, {"error": str(e)})
            if path == "/clip.mp4":
                return self.clip()
            self.send(404, {"error": "not found"})

        def clip(self):
            size = clip.stat().st_size
            start, end, code = 0, size - 1, 200
            m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
            if m and (m.group(1) or m.group(2)):
                if m.group(1):
                    start = int(m.group(1))
                    end = min(int(m.group(2)), size - 1) if m.group(2) else size - 1
                else:
                    start = max(0, size - int(m.group(2)))
                code = 206
            with open(clip, "rb") as fh:
                fh.seek(start)
                body = fh.read(end - start + 1)
            extra = {"Accept-Ranges": "bytes"}
            if code == 206:
                extra["Content-Range"] = f"bytes {start}-{end}/{size}"
            self.send(code, body, "video/mp4", extra)

        def do_POST(self):
            if self.path != "/api/choice":
                return self.send(404, {"error": "not found"})
            try:
                req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
                cam, look = req.get("camera") or "none", req.get("look") or ""
                strength = round(min(1.0, max(0.0, float(req.get("strength", 0.7)))), 2)
            except (ValueError, TypeError):
                return self.send(400, {"error": "bad request"})
            if cam != "none" and not lut_file(cam):
                return self.send(400, {"error": "unknown camera LUT"})
            if look and look not in looks:
                return self.send(400, {"error": "unknown look"})
            log_look = bool(look) and looks[look][0]["input"] == "log"
            chain = ([] if (cam == "none" or log_look) else [cam])
            if look:
                chain.append(look if strength == 1 else f"{look}@{strength:g}")
            choice = {
                "saved": time.strftime("%Y-%m-%d %H:%M:%S"),
                "clip": clip.name,
                "camera": cam,
                "look": look,
                "look_name": looks[look][1]["name"] if look else "",
                "strength": strength,
                "upright_lut_args": "--lut " + " ".join(chain) if chain else "",
                "edit_grade": "finish" if look else "olive-film",
            }
            out.write_text(json.dumps(choice, indent=2) + "\n")
            self.send(200, {"ok": True, "choice": choice})

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), H)
    print(f"LUT picker on http://127.0.0.1:{port}/  clip={clip.name}  saves to {out}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
