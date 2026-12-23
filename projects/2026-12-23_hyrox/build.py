"""OSM · HYROX STANDARDS: a 4-episode series (Coach Osama 2026-12-23, Drive folder 1SWon8He_WJ13JcpBySLvdcF-sVZS9oZc).

One take per station, filmed on the HYROX track (iPhone HLG 10-bit, 60 fps). Station numbers are the official HYROX order:
    projects/2026-12-23_hx02push    STATION 02 · SLED PUSH            (IMG_6624)
    projects/2026-12-23_hx03pull    STATION 03 · SLED PULL            (IMG_6625)
    projects/2026-12-23_hx04burpee  STATION 04 · BURPEE BROAD JUMPS   (IMG_6623)  NO REP
    projects/2026-12-23_hx07lunges  STATION 07 · SANDBAG LUNGES       (IMG_6627)  NO REP

ONE series system for all four (same order, same graphics vocabulary, same sounds, same music theme):
  1. cold-open hook (2.5-6 s of his own explanation + a hook title)        -> rewind
  2. HYROX STATION sting (etiquette_rule piece: label / number / station / eye "OSM · HYROX STANDARDS")
  3. the standard: numbered step badges 01/02/03 on his words, ✓ / ✗ icon tiles, silent demos speed-ramped
  4. NO REP (only where it happens): freeze on the faulty rep + slow-motion replay, "NO REP" stamp on the word,
     then "NO REP = REP NOT COUNTED, DO IT AGAIN" and "≠ PENALTY" (a penalty is a separate sanction in the rules)
  5. the valid rep (✓ VALID REP), recap checklist on his closing line, OSM end card.
LOCKED COLOUR RULE: his colours are never changed (delivered via tools/hdr_master.py). Captions = his words
(analysis/words/*.json: large-v3 draft, corrected word by word; unclear words left out and listed in the README).

    .venv/bin/python -I projects/2026-12-23_hyrox/build.py [02 03 04 07]
"""
import json, math, statistics, subprocess, sys, urllib.parse
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, end_card, end_card_sfx, make_music, write_edit, END_DUR  # noqa: E402

FPS = 30
snap = lambda t: round(round(t * FPS) / FPS, 4)
js = lambda x: int(math.floor(x + 0.5))
TAKES = ["6623", "6624", "6625", "6627"]
SRC = {k: f"source/IMG_{k}.MOV" for k in TAKES}
WORDS = {k: json.loads((P / f"analysis/words/{k}.json").read_text())["segments"][0]["words"] for k in SRC}
FACE = {k: json.loads((P / f"analysis/face_{k}.json").read_text()) for k in SRC}   # (t, x, y, h) every 0.25 s, YuNet
STING_DUR = 1.8
EYE = "OSM · HYROX STANDARDS"
STINGS = {
    2: f"label=HYROX STATION&rule=02&title=SLED|PUSH&eye={EYE}&ar=الأداء الصح",
    3: f"label=HYROX STATION&rule=03&title=SLED|PULL&eye={EYE}&ar=الأداء الصح",
    4: f"label=HYROX STATION&rule=04&title=BURPEE|BROAD JUMPS&eye={EYE}&ar=الأداء الصح",
    7: f"label=HYROX STATION&rule=07&title=SANDBAG|LUNGES&eye={EYE}&ar=الأداء الصح",
}
EN = {}
NATIVE = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
          "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def aim(pk, src, a, b):
    """zoomed shots follow his face: focus = median face position over the shot (keeps his head in frame)"""
    z = pk.get("zoom", 1.0)
    zmax = max(z) if isinstance(z, list) else z
    if zmax <= 1.0 or ("fx" in pk and "fy" in pk):
        return
    pts = [(x, y) for t, x, y, h in FACE[src] if a - 0.25 <= t <= b + 0.25 and x is not None]
    if not pts:
        return
    pk.setdefault("fx", round(statistics.median(p[0] for p in pts), 3))
    pk.setdefault("fy", round(statistics.median(p[1] for p in pts), 3))


def render_stings():
    for k, q in STINGS.items():
        out = P / f"work/sting{k}.mp4"
        if not out.exists():
            subprocess.run(["node", str(ROOT / "tools/seek_render.js"), str(ROOT / "motion/pieces/etiquette_rule/piece.html"), str(out),
                            "--dur", str(STING_DUR), "--fps", "30", "--sub", "4", "--crf", "12",
                            "--query", urllib.parse.quote(q, safe="=&|")], check=True)


class Reel:
    def __init__(self, slug):
        self.slug, self.clips, self.voice, self.words, self.ov, self.cues, self.frames = slug, [], [], [], [], [], 0

    @property
    def t(self):
        return self.frames / FPS

    def _add(self, clip, n):
        start = self.t
        self.clips.append(clip)
        self.frames += n
        return start

    def pic(self, src, a, b, speed=1.0, zoom=1.0, fy=0.5, fx=0.5, tin=None, settle=None, grade=None, freeze=None):
        """picture only (no dialogue). freeze=seconds: hold the frame at a for that long."""
        a, b = snap(a), snap(b)
        c = {"src": src, "in": a, "out": b, "zoom": zoom, "focusY": fy, "focusX": fx, "volume": 0}
        if grade:
            c["grade"] = grade
        if tin:
            c["tin"] = tin
        if settle:
            c["settle"] = settle
        if freeze:
            c.update({"out": round(a + freeze, 4), "freeze": True})
            n = js(c["out"] * FPS) - js(a * FPS)
        elif speed != 1:
            c["speed"] = speed
            n = js((b - a) / speed * FPS)
        else:
            n = js(b * FPS) - js(a * FPS)
        return self._add(c, n)

    def demo(self, src, a, b, speed=1.0, **pk):
        """a silent demonstration stretch (no dialogue; music + SFX carry it), optionally speed-ramped"""
        aim(pk, src, a, b)
        return self.pic(src, a, b, speed=speed, **pk)

    def talk(self, src, a, b, shots=None, **kw):
        """his words a..b of take `src` (voice continuous); picture = the take itself, or `shots`: a list of
        (until_source_time, pic_kwargs) cutting the picture inside the span (pic_kwargs with 'src' = cutaway)."""
        a, b = snap(a), snap(b)
        t0 = self.t
        self.voice.append((t0, src, a, b))
        for w in WORDS[src]:
            mid = (w["start"] + w["end"]) / 2
            if a <= mid < b:
                self.words.append({"w": w["w"], "start": round(w["start"] - a + t0, 3), "end": round(w["end"] - a + t0, 3)})
        shots = shots or [(b, kw)]
        s0 = a
        for until, pk in shots:
            until = snap(min(until, b))
            if until - s0 < 1 / FPS:
                continue
            pk = dict(pk)
            csrc = pk.pop("src", src)
            cin = pk.pop("cin", None)  # cutaway source in-point
            hold = pk.pop("hold", None)
            sp = pk.get("speed", 1.0)
            if hold is not None:
                pk.pop("speed", None)
                aim(pk, csrc, hold, hold + 0.1)
                self.pic(csrc, hold, hold, freeze=snap(until - s0), **pk)
            elif csrc == src and cin is None and sp == 1:
                aim(pk, src, s0, until)
                self.pic(src, s0, until, **pk)
            else:
                ci = snap(cin if cin is not None else s0)
                aim(pk, csrc, ci, ci + (until - s0) * sp)
                self.pic(csrc, ci, round(ci + snap(until - s0) * sp, 4), **pk)
            s0 = until
        return t0

    def sting(self, rule):
        t0 = self._add({"src": f"sting{rule}", "in": 0, "out": STING_DUR, "grade": "null", "volume": 0}, js(STING_DUR * FPS))
        # sound: riser into the number, slam on it, tape slashes, whoosh into the wipe
        self.cues += [cue(t0, "whip", -14), cue(t0 + 0.06, "air", -18), cue(t0 + 0.24, "slam", -11), cue(t0 + 0.24, "thump", -12),
                      cue(t0 + 0.5, "whoosh_out", -19), cue(t0 + 0.62, "blip", -20), cue(t0 + 0.72, "key", -22),
                      cue(t0 + STING_DUR, "whoosh_in", -13)]
        return t0

    # ---------------- overlays + sounds (every graphic has its own sound) ----------------
    def title(self, a, dur, lines, top, size=110, eyebrow=None, motion="smooth", backdrop=False, sfx=True, accent_last=False):
        o = {"type": "kineticTitle", "at": snap(a), "dur": snap(dur), "top": top, "motion": motion, "depth": True,
             "lines": [{"text": t, "size": size, **({"accent": True} if accent_last and i == len(lines) - 1 else {})} for i, t in enumerate(lines)]}
        if eyebrow:
            o["eyebrow"] = eyebrow
        if backdrop:
            o["backdrop"] = True
        self.ov.append(o)
        if sfx:
            if motion == "slam":
                self.cues += [cue(a, "slam", -12), cue(a, "thump", -14)]
            else:
                self.cues += [cue(a, "whoosh_out", -19), cue(a + 0.12, "accent", -20)]
            self.cues.append(cue(a + dur - 0.1, "air", -24))

    def icons(self, a, dur, items, top, size=200):
        self.ov.append({"type": "iconPop", "at": snap(a), "dur": snap(dur), "items": items, "top": top, "size": size})
        for i, it in enumerate(items):
            st = a + (2 + i * 5) / FPS
            self.cues += [cue(st + 0.15, "blip", -19), cue(st + 0.6, "click", -21)]
            if it.get("mark"):
                self.cues.append(cue(st + 0.75, "key" if it["mark"] in ("check", "up") else "click", -18))

    def badge(self, a, dur, mark, label, sub=None, top=0.16, side="left"):
        o = {"type": "stepBadge", "at": snap(a), "dur": snap(dur), "mark": mark, "label": label, "top": top, "side": side, "plate": True}
        if sub:
            o["sub"] = sub
        self.ov.append(o)
        self.cues += [cue(a, "mech", -18), cue(a + dur - 0.1, "whoosh_out", -24)]

    def track(self, a, dur, text, keys, sub=None, side="right"):
        o = {"type": "trackedLabel", "at": snap(a), "dur": snap(dur), "text": text, "keys": keys, "side": side}
        if sub:
            o["sub"] = sub
        self.ov.append(o)
        self.cues += [cue(a, "blip", -17), cue(a + 0.33, "click", -20)]

    def checklist(self, a, dur, items, top=0.56):
        self.ov.append({"type": "checklist", "at": snap(a), "dur": snap(dur), "top": top,
                        "items": [{"at": snap(x - a), "text": s} for x, s in items]})
        for x, _ in items:
            self.cues += [cue(x, "key", -17), cue(x + 0.05, "click", -20)]

    def foul(self, src, at_src, dur, zoom, fy, fx, eyebrow):
        """Version A: referee freeze-frame on the offence."""
        t0 = self.pic(src, at_src, at_src, zoom=zoom, fy=fy, fx=fx, freeze=dur, tin={"type": "zoom", "frames": 4})
        self.cues += [cue(t0, "shutter", -13), cue(t0 + 0.02, "whistle", -15), cue(t0 + 0.02, "impact", -15)]
        self.shake(t0 + 0.02, 0.6)
        self.title(t0 + 0.08, dur - 0.08, ["FOUL!"], top=0.6, size=210, eyebrow=eyebrow, motion="slam", sfx=False)
        self.cues += [cue(t0 + 0.08, "slam", -11)]
        return t0

    def shake(self, at, amp):
        self.shakes = getattr(self, "shakes", []) + [{"at": round(at, 3), "amp": amp}]

    def pulse(self, at, amp=0.04):
        self.pulses = getattr(self, "pulses", []) + [{"at": round(at, 3), "amp": amp}]
        self.cues.append(cue(at, "thump", -18))

    # ---------------- output ----------------
    def build(self, keywords, music_sections, rule, sub):
        proj = ROOT / f"projects/{self.slug}"
        (proj / "work").mkdir(parents=True, exist_ok=True)
        (proj / ".gitignore").write_text("source/\nwork/\nrenders/\n")
        T = self.t
        # voice: each span cut from its take with 8 ms fades, placed at its output time
        vo = proj / "work/voice.wav"
        ins, fc = [], []
        files = sorted({s for _, s, _, _ in self.voice})
        for f in files:
            ins += ["-i", str(P / SRC[f])]
        for i, (t0, s, a, b) in enumerate(self.voice):
            k = files.index(s)
            fc.append(f"[{k}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                      f"afade=t=in:d=0.008,afade=t=out:st={b - a - 0.008:.4f}:d=0.008,adelay={int(round(t0 * 1000))}:all=1[v{i}]")
        fc.append("".join(f"[v{i}]" for i in range(len(self.voice))) + f"amix=inputs={len(self.voice)}:normalize=0,apad=whole_dur={T + END_DUR:.3f}[a]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[a]", "-ar", "48000", "-ac", "2", str(vo)], check=True)
        words = [dict(w, w=EN.get(w["w"], w["w"])) for w in self.words]
        (proj / "work/words.json").write_text(json.dumps({"segments": [{"words": words}]}, ensure_ascii=False))
        ec = end_card(T)
        ec.update(image="brand/end/osm-end-photo.jpg", sub=sub)
        cues = self.cues + end_card_sfx(T)
        music = make_music(proj, {"bpm": 120, "key": "E", "mode": "minor", "style": "drive", "seed": 77, "duration": T + END_DUR,
                                  "sections": music_sections + [{"type": "outro", "until": T + END_DUR}]}, gain_db=-16)
        media = {k: f"../2026-12-23_hyrox/{v}" for k, v in SRC.items()}
        for r in STINGS:
            media[f"sting{r}"] = f"../2026-12-23_hyrox/work/sting{r}.mp4"
        edit = {
            "title": self.slug, "fps": FPS, "width": 1080, "height": 1920, "media": media,
            "plates": {"grade": NATIVE}, "clips": self.clips, "overlays": self.ov + [ec],
            "captions": {"wordsFile": "work/words.json", "outputTime": True, "style": "plate", "plateColor": "#56A0FB",
                         "keywordColor": "#FFFFFF", "karaoke": True, "maxWords": 3, "maxChars": 22, "keywords": keywords,
                         "zones": [{"at": 0, "dur": round(T + 0.01, 3), "top": 0.815}]},
            "voiceTrack": "work/voice.wav",
            "sfx": {"cues": sorted([c for c in cues if 0 <= c["at"] < T + END_DUR], key=lambda c: c["at"])},
            "music": music, "tail": END_DUR,
            "dialogueFx": "highpass=f=80,afftdn=nf=-30,acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.5",
            "dialogueLufs": -16.0,
        }
        if getattr(self, "shakes", None):
            edit["shakes"] = self.shakes
        if getattr(self, "pulses", None):
            edit["pulses"] = self.pulses
        write_edit(proj, edit)
        print(self.slug, f"T={T:.2f}s clips={len(self.clips)} cues={len(edit['sfx']['cues'])}")
        return T


# =====================================================================================================================
# series building blocks (identical in every episode)
# =====================================================================================================================
G = 0.62    # graphics band: under his body in these wide shots, above the caption bar (0.815)


def hook(R, lines, eyebrow):
    R.title(R.t + 0.10, 2.3, lines, top=G, size=100, motion="smooth", eyebrow=eyebrow, accent_last=True)
    R.cues += [cue(R.t, "impact", -17), cue(R.t, "swell", -22)]


def to_sting(R, n):
    R.cues.append(cue(R.t, "rewind", -15, dur=0.5))
    R.sting(n)


def step(R, at, n, label, dur=2.2, sub=None):
    R.badge(at, dur, f"{n:02d}", label, sub=sub, top=0.68, side="left")


def no_rep(R, at, dur=1.25):
    """the judge's call, on the word: big stamp + whistle + shake"""
    R.title(at, dur, ["NO REP"], top=G, size=190, eyebrow="JUDGE'S CALL", motion="slam", sfx=False)
    R.cues += [cue(at, "whistle", -15), cue(at, "slam", -11), cue(at, "impact", -15)]
    R.shake(at, 0.5)


def no_rep_rule(R, at, d=1.9):
    """what NO REP means, and that it is not a penalty (two badges in sequence)"""
    R.badge(at, d, "✗", "NO REP", sub="REP NOT COUNTED · DO IT AGAIN", top=0.68, side="left")
    R.badge(at + d + 0.1, d, "≠", "NOT A PENALTY", sub="PENALTIES ARE A SEPARATE RULE", top=0.68, side="left")


def valid(R, at, dur=1.2):
    R.title(at, dur, ["VALID REP ✓"], top=G, size=150, motion="slam", accent_last=True)


def recap(R, at, dur, rows):
    R.checklist(at, dur, rows, top=0.55)


def done(R, keywords, n, cold):
    sec = [{"type": "intro", "until": cold}, {"type": "build", "until": cold + STING_DUR, "stop": True},
           {"type": "drop", "until": R.t - 6.0}, {"type": "groove", "until": R.t}]
    return R.build(keywords, sec, n, "OSM · HYROX STANDARDS")


# =====================================================================================================================
# STATION 02 — SLED PUSH (6624)
# =====================================================================================================================
def ep02():
    R = Reel("2026-12-23_hx02push")
    hook(R, ["STOP TAKING", "BIG STEPS"], "SLED PUSH")
    R.talk("6624", 8.41, 11.10, shots=[(11.10, dict(zoom=[1.10, 1.25]))])
    cold = R.t
    to_sting(R, 2)
    L = R.talk("6624", 0.0, 8.41, shots=[
        (3.93, dict(zoom=1.0)),
        (5.29, dict(zoom=1.22, tin={"type": "zoom", "frames": 4})),                       # "أول حاجة أنا ببدأ"
        (8.41, dict(zoom=1.40, settle=1.04)),                                               # hands: "بالشكل ده كده بالظبط"
    ])
    step(R, L + 4.53, 1, "HAND POSITION", dur=3.7)
    L = R.talk("6624", 8.41, 19.40, shots=[
        (11.69, dict(zoom=1.0, tin={"type": "whip", "dir": "left"})),
        (15.01, dict(zoom=1.25)),                                                           # "بتستنزف ... وتضيّع مجهودك"
        (19.40, dict(zoom=1.0, tin={"type": "zoom", "frames": 4})),                       # "فأنا خطواتي بتبقى صغيرة"
    ])
    R.cues.append(cue(L, "whip", -15))
    step(R, L + 0.05, 2, "STEPS", dur=1.5)
    R.icons(L + 1.22, 2.0, [{"icon": "Footprints", "label": "BIG STEPS", "mark": "x"}], top=G)
    R.icons(L + 3.82, 2.6, [{"icon": "BatteryLow", "label": "WASTED ENERGY"}], top=G)
    R.icons(L + 7.22, 3.2, [{"icon": "Footprints", "label": "SMALL, FAST STEPS", "mark": "check"}], top=G)
    L = R.demo("6624", 19.40, 22.70, speed=1.5, zoom=1.0, tin={"type": "zoom", "frames": 4})
    R.cues += [cue(L, "whoosh_in", -16), cue(L + 0.4, "stack", -18)]
    L = R.talk("6624", 22.70, 24.40, shots=[(24.40, dict(zoom=1.25, settle=1.04))])        # "ده كده الأداء الصح"
    R.title(L + 0.30, 1.40, ["CORRECT ✓"], top=G, size=150, motion="slam", accent_last=True)
    L = R.talk("6624", 30.15, 34.10, shots=[(34.10, dict(zoom=[1.0, 1.12], tin={"type": "whip", "dir": "right"}))])
    R.cues.append(cue(L, "whip", -15))
    recap(R, L + 0.6, 3.3, [(L + 0.8, "HAND POSITION"), (L + 1.6, "SMALL, FAST STEPS"), (L + 2.4, "SAVE YOUR ENERGY")])
    return done(R, ["الـSled Push", "إيدي", "خطوات", "كبيرة،", "صغيرة", "مجهودك"], 2, cold)


# =====================================================================================================================
# STATION 03 — SLED PULL (6625)
# =====================================================================================================================
def ep03():
    R = Reel("2026-12-23_hx03pull")
    hook(R, ["THE #1", "SLED PULL TIP"], "SLED PULL")
    R.talk("6625", 12.94, 16.84, shots=[(16.84, dict(zoom=[1.05, 1.22]))])
    cold = R.t
    to_sting(R, 3)
    R.talk("6625", 1.26, 5.60, shots=[(5.60, dict(zoom=[1.10, 1.20]))])                     # (his false start before 1.26 is cut)
    L = R.demo("6625", 5.60, 11.20, speed=2.0, zoom=1.0, tin={"type": "whip", "dir": "left"})  # he walks to the rope
    R.cues += [cue(L, "whip", -15), cue(L + 1.2, "air", -20)]
    L = R.talk("6625", 11.20, 27.30, shots=[
        (13.86, dict(zoom=1.25, tin={"type": "zoom", "frames": 4})),                     # "أهم حاجة عند الـSled Pull"
        (16.84, dict(zoom=1.0)),                                                            # rope away from you
        (21.76, dict(zoom=1.18, tin={"type": "whip", "dir": "right"})),                  # pull with a half squat
        (23.62, dict(zoom=1.0)),                                                            # two steps back
        (27.30, dict(zoom=1.20, tin={"type": "zoom", "frames": 4})),                     # push the rope away, go again
    ])
    step(R, L + 0.36, 1, "ROPE AWAY FROM YOU", dur=2.6, sub="SO IT NEVER GETS IN YOUR WAY")
    step(R, L + 5.64, 2, "PULL", dur=4.9, sub="HALF SQUAT, THEN DRIVE BACK")
    R.icons(L + 8.60, 1.9, [{"icon": "ArrowDown", "label": "HALF SQUAT"}], top=G)
    R.icons(L + 10.56, 1.9, [{"icon": "Footprints", "label": "2 STEPS BACK"}], top=G)
    step(R, L + 12.42, 3, "PUSH THE ROPE AWAY", dur=2.2)
    R.icons(L + 14.68, 1.4, [{"icon": "Repeat", "label": "AND AGAIN"}], top=G)
    L = R.demo("6625", 27.30, 32.40, speed=1.5, zoom=1.0, tin={"type": "zoom", "frames": 4})
    R.cues += [cue(L, "whoosh_in", -16)]
    R.title(L + 0.4, 2.6, ["THE FULL MOVEMENT"], top=G, size=140, motion="smooth")
    L = R.talk("6625", 32.40, 35.90, shots=[(35.90, dict(zoom=[1.0, 1.12], tin={"type": "whip", "dir": "left"}))])
    R.cues.append(cue(L, "whip", -15))
    recap(R, L + 0.4, 3.1, [(L + 0.6, "ROPE AWAY FROM YOU"), (L + 1.4, "HALF SQUAT + PULL"), (L + 2.2, "2 STEPS BACK")])
    return done(R, ["الـSled Pull", "الـSled Pull،", "الحبل", "بعيد", "Squat،", "خطوتين"], 3, cold)


# =====================================================================================================================
# STATION 04 — BURPEE BROAD JUMPS (6623): NO REP
# =====================================================================================================================
def ep04():
    R = Reel("2026-12-23_hx04burpee")
    hook(R, ["WILL THIS", "REP COUNT?"], "BURPEE BROAD JUMPS")
    t = R.talk("6623", 15.38, 19.50, shots=[
        (18.33, dict(zoom=[1.0, 1.10])),                                                    # the faulty rep: hands land far in front
        (19.50, dict(hold=18.33, zoom=1.10)),                                               # freeze on it
    ])
    no_rep(R, t + (18.33 - 15.38) + 0.03, dur=1.12)
    cold = R.t
    to_sting(R, 4)
    L = R.talk("6623", 0.0, 13.00, shots=[
        (2.76, dict(zoom=[1.10, 1.22])),
        (6.94, dict(zoom=1.0, tin={"type": "zoom", "frames": 4})),                         # white line, start from the floor
        (13.00, dict(zoom=1.0)),                                                            # up and jump forward (demo)
    ])
    R.icons(L + 3.90, 1.30, [{"icon": "MoveRight", "label": "WHITE START LINE"}], top=G)
    step(R, L + 4.44, 1, "START FROM THE FLOOR", dur=2.4)
    step(R, L + 10.30, 2, "JUMP FORWARD", dur=2.5)
    L = R.talk("6623", 13.00, 21.98, shots=[
        (15.38, dict(zoom=1.25, tin={"type": "whip", "dir": "left"})),                   # "الغلط اللي انت بتعمله هنا"
        (18.33, dict(zoom=1.0)),                                                            # the faulty rep
        (19.45, dict(hold=18.33, zoom=1.12, tin={"type": "zoom", "frames": 3})),          # freeze: hands far in front
        (21.98, dict(cin=17.0, speed=0.55, zoom=1.12)),                                    # slow-motion replay while "No Rep"
    ])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.10, 2.2, "✗", "THE MISTAKE", top=0.68, side="left")
    R.icons(L + 3.54, 1.50, [{"icon": "Hand", "label": "HANDS LAND IN FRONT", "mark": "x"}], top=G)
    R.cues += [cue(L + 5.33, "shutter", -13)]
    R.cues += [cue(L + 6.45, "rewind", -19, dur=0.4)]
    no_rep(R, L + 8.50, dur=1.00)
    L = R.talk("6623", 21.98, 27.30, shots=[
        (23.18, dict(zoom=1.25, tin={"type": "zoom", "frames": 4})),
        (27.30, dict(zoom=1.0)),                                                            # "إيدي بتنزل مكان رجلي"
    ])
    no_rep_rule(R, L + 0.55)
    R.icons(L + 4.50, 0.85, [{"icon": "Hand", "label": "HANDS AT YOUR FEET", "mark": "check"}], top=G)
    L = R.demo("6623", 27.30, 30.90, speed=1.0, zoom=1.0)                                   # the correct rep, real time
    valid(R, L + 0.45, 1.3)
    R.cues += [cue(L + 0.45, "key", -14)]
    L = R.talk("6623", 30.90, 32.60, shots=[(32.60, dict(zoom=1.0))])
    L = R.demo("6623", 32.60, 37.50, speed=1.6, zoom=1.0, tin={"type": "zoom", "frames": 4})
    R.cues += [cue(L, "whoosh_in", -16), cue(L + 0.5, "stack", -19)]
    L = R.talk("6623", 37.50, 40.90, shots=[(40.90, dict(zoom=[1.0, 1.15], tin={"type": "whip", "dir": "right"}))])
    R.cues.append(cue(L, "whip", -15))
    recap(R, L + 0.4, 3.0, [(L + 0.6, "START FROM THE FLOOR"), (L + 1.4, "JUMP FORWARD"), (L + 2.2, "HANDS AT YOUR FEET")])
    T = done(R, ["الـBroad Jump.", "الـBroad Jump", "Line", "غلط", "No Rep.", "رجلي،", "إيدي"], 4, cold)
    # his landings clip the phone mic: a 15 kHz low-pass stops AAC overshoot on those squared-off peaks (inaudible)
    e = ROOT / "projects/2026-12-23_hx04burpee/edit.json"
    ed = json.loads(e.read_text())
    ed["dialogueFx"] = "alimiter=limit=0.7:level=false:attack=1:release=40,lowpass=f=15000," + ed["dialogueFx"]
    e.write_text(json.dumps(ed, ensure_ascii=False, indent=1))
    return T


# =====================================================================================================================
# STATION 07 — SANDBAG LUNGES (6627): NO REP
# =====================================================================================================================
def ep07():
    R = Reel("2026-12-23_hx07lunges")
    hook(R, ["THE #1", "LUNGE MISTAKE"], "SANDBAG LUNGES")
    t = R.talk("6627", 11.18, 16.96, shots=[
        (14.20, dict(zoom=[1.0, 1.10])),
        (15.30, dict(hold=14.20, zoom=1.12)),                                               # not standing up fully: freeze
        (16.96, dict(zoom=1.10)),
    ])
    no_rep(R, t + (13.82 - 11.18), dur=1.40)                                                # on "العدّة دي مش محسوبة"
    cold = R.t
    to_sting(R, 7)
    L = R.talk("6627", 0.0, 8.98, shots=[
        (4.24, dict(zoom=[1.10, 1.22])),
        (6.82, dict(zoom=1.0, tin={"type": "zoom", "frames": 4})),
        (8.98, dict(zoom=1.0)),                                                             # knee to the ground
    ])
    step(R, L + 7.06, 1, "KNEE TOUCHES THE GROUND", dur=1.9)
    L = R.talk("6627", 8.98, 11.18, shots=[(11.18, dict(zoom=1.0))])
    step(R, L + 0.88, 2, "STAND UP FULLY", dur=1.3, sub="FULL HIP + KNEE EXTENSION")
    L = R.talk("6627", 11.18, 16.96, shots=[
        (14.20, dict(zoom=1.20, tin={"type": "whip", "dir": "left"})),                   # "لو أنت طلعت كده"
        (15.30, dict(hold=14.20, zoom=1.20)),                                               # freeze: not fully up
        (16.96, dict(cin=13.0, speed=0.75, zoom=1.20)),                                    # slow replay of the half rep
    ])
    R.cues.append(cue(L, "whip", -15))
    R.icons(L + 0.90, 1.00, [{"icon": "ArrowUp", "label": "NOT FULLY UP", "mark": "x"}], top=0.66)
    R.cues += [cue(L + 3.02, "shutter", -13)]
    no_rep(R, L + 2.64, dur=1.40)
    no_rep_rule(R, L + 4.18, d=1.55)
    L = R.talk("6627", 16.96, 18.95, shots=[(18.95, dict(zoom=1.0, tin={"type": "zoom", "frames": 4}))])
    L = R.demo("6627", 18.95, 23.30, speed=1.5, zoom=1.0)
    valid(R, L + 0.30, 1.4)
    R.cues += [cue(L, "whoosh_in", -16), cue(L + 0.30, "key", -14)]
    L = R.talk("6627", 23.30, 26.90, shots=[(26.90, dict(zoom=[1.0, 1.15], tin={"type": "whip", "dir": "right"}))])
    R.cues.append(cue(L, "whip", -15))
    recap(R, L + 0.4, 3.1, [(L + 0.6, "KNEE TOUCHES THE GROUND"), (L + 1.4, "STAND UP FULLY"), (L + 2.2, "OR IT'S A NO REP")])
    return done(R, ["الـLunges", "ركبتي", "الأرض.", "كامل", "محسوبة", "تعيد"], 7, cold)


if __name__ == "__main__":
    render_stings()
    for w in sys.argv[1:] or ["02", "03", "04", "07"]:
        {"02": ep02, "03": ep03, "04": ep04, "07": ep07}[w]()
