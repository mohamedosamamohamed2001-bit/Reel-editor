"""OSM "Upper session, 6 days out" training reel (Coach Osama 2027-01-02, Drive folder 1di3Kf-CfJBm2uACwpMKe-nd5i7D7hcTa,
13 iPhone HLG 120 fps clips). projects/2027-01-02_upper.

His brief: premium high-end fitness edit, smart cuts, speed-ups over set-up only (NO slow motion on reps, his rule 2027-01-02),
OSM graphics; NO MUSIC at all; original audio kept (his narration names every exercise); SFX allowed; footage colours
never changed (delivery = tools/hdr_master.py). Captions = his words (ref/*.txt aligned to whisper word times, flagged
lines listed in README). Same Reel system as 2027-01-02_drive_edit. Motion: etiquette_rule sting + session_recap card.
6844's iFIT promo-code line and c6866 are not used (see README).

    .venv/bin/python -I projects/2027-01-02_workout/build.py
"""
import json, math, subprocess, sys, urllib.parse
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, end_card, end_card_sfx, write_edit, END_DUR  # noqa: E402

FPS = 30
snap = lambda t: round(round(t * FPS) / FPS, 4)
js = lambda x: int(math.floor(x + 0.5))
SRC = {k: f"source/{k}.mov" for k in ["6842", "6844", "6848", "6849", "6850", "6852", "6854", "6859", "6864", "a6866", "b6866"]}
SRC["6874"] = "work/6874_aac.mov"   # stream copy without the Apple spatial-audio track (decoders here can't read it); picture untouched
WORDS = {k: json.loads((P / f"analysis/aligned/{k}.json").read_text())["segments"][0]["words"] if (P / f"analysis/aligned/{k}.json").exists() else [] for k in SRC}
STING_DUR = 1.8
STINGS = {1: "label=DAYS OUT&rule=6&title=UPPER|SESSION&eye=COMPETITION PREP&ar=تمرين اليوم"}
PIECES = {"recap": 3.2}
EN = {}
# WORKING / QA copy only (his HLG -> SDR for the preview render); the delivered file is tools/hdr_master.py (HLG untouched)
NATIVE = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
          "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def render_assets():
    out = P / "work/sting1.mp4"
    if not out.exists():
        subprocess.run(["node", str(ROOT / "tools/seek_render.js"), str(ROOT / "motion/pieces/etiquette_rule/piece.html"), str(out),
                        "--dur", str(STING_DUR), "--fps", "30", "--sub", "4", "--crf", "12",
                        "--query", urllib.parse.quote(STINGS[1], safe="=&|")], check=True)
    out = P / "work/piece_recap.mp4"
    if not out.exists():
        subprocess.run(["node", str(ROOT / "tools/seek_render.js"), str(ROOT / "motion/pieces/session_recap/piece.html"), str(out),
                        "--dur", "3.2", "--fps", "30", "--sub", "4", "--crf", "12"], check=True)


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
            c.update({"out": snap(a + freeze), "freeze": True})
            n = js(c["out"] * FPS) - js(a * FPS)
        elif speed != 1:
            c["speed"] = speed
            n = js((b - a) / speed * FPS)
        else:
            n = js(b * FPS) - js(a * FPS)
        return self._add(c, n)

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
            if csrc == src and cin is None:
                self.pic(src, s0, until, **pk)
            else:
                ci = snap(cin if cin is not None else s0)
                self.pic(csrc, ci, snap(ci + (until - s0)), **pk)
            s0 = until
        return t0

    def piece(self, name, dur=None, tin=None):
        """a full-frame explainer scene (SDR graphics; hdr_master converts 'sting*' clips INTO HLG)."""
        d = dur or PIECES[name]
        c = {"src": f"sting_{name}", "in": 0, "out": snap(d), "grade": "null", "volume": 0}
        if tin:
            c["tin"] = tin
        t0 = self._add(c, js(snap(d) * FPS))
        self.cues += [cue(t0, "whoosh_in", -15), cue(t0 + 0.02, "air", -22)]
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
    def build(self, keywords, sub):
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
        media = {k: f"../2027-01-02_workout/{v}" for k, v in SRC.items()}
        for r in STINGS:
            media[f"sting{r}"] = f"../2027-01-02_workout/work/sting{r}.mp4"
        for s in PIECES:
            media[f"sting_{s}"] = f"../2027-01-02_workout/work/piece_{s}.mp4"
        edit = {
            "title": self.slug, "fps": FPS, "width": 1080, "height": 1920, "media": media,
            "plates": {"grade": NATIVE}, "clips": self.clips, "overlays": self.ov + [ec],
            "captions": {"wordsFile": "work/words.json", "outputTime": True, "style": "plate", "plateColor": "#56A0FB",
                         "keywordColor": "#FFFFFF", "karaoke": True, "maxWords": 3, "maxChars": 22, "keywords": keywords,
                         "zones": [{"at": 0, "dur": round(T + 0.01, 3), "top": 0.815}]},
            "voiceTrack": "work/voice.wav",
            "sfx": {"cues": sorted([c for c in cues if 0 <= c["at"] < T + END_DUR], key=lambda c: c["at"])},
            "tail": END_DUR,
        }
        if getattr(self, "shakes", None):
            edit["shakes"] = self.shakes
        if getattr(self, "pulses", None):
            edit["pulses"] = self.pulses
        write_edit(proj, edit)
        print(self.slug, f"T={T:.2f}s clips={len(self.clips)} cues={len(edit['sfx']['cues'])}")
        return T


# =====================================================================================================================
def slow(R, src, a, b, speed, fy=0.45, fx=0.5, zoom=1.15, tin=None):
    """a real 120 fps slow-motion rep (no interpolation: 120 fps at 0.25 = true frames); sound: suck-in + hit."""
    t0 = R.pic(src, a, b, speed=speed, zoom=[zoom, zoom + 0.08], fy=fy, fx=fx, tin=tin or {"type": "zoom", "frames": 4})
    d = (snap(b) - snap(a)) / speed
    R.cues += [cue(t0, "whoosh_in", -14), cue(t0 + 0.04, "impact", -16), cue(t0 + 0.04, "thump", -17), cue(t0 + d - 0.12, "air", -22)]
    R.shake(t0 + 0.04, 0.25)
    return t0


def fast(R, src, a, b, speed=2.5, fy=0.45, fx=0.5, zoom=1.0):
    """set-up / walking sped up (frame blend = natural motion blur), a quick tape-swipe sound."""
    t0 = R.pic(src, a, b, speed=speed, zoom=zoom, fy=fy, fx=fx)
    R.cues += [cue(t0, "rewind", -20, dur=0.35)]
    return t0


def reel():
    R = Reel("2027-01-02_upper")
    # OPEN directly on him talking (Coach Osama 2027-01-02): "عندي تمرين Upper، خلّيني أقولكم أنا بتمرن إيه، وأصورهالكم بالمرة"
    L = R.talk("6842", 0.0, 3.60, shots=[
        (1.33, dict(zoom=[1.0, 1.05], fy=0.40)),
        (3.60, dict(zoom=1.22, fy=0.35, tin={"type": "zoom", "frames": 4}, settle=1.04)),
    ])
    R.cues += [cue(0.0, "impact", -17), cue(0.0, "swell", -22)]
    R.title(L + 0.61, 1.0, ["UPPER", "DAY"], top=0.60, size=170, motion="slam", eyebrow="6 DAYS OUT", accent_last=True, sfx=False)
    R.cues += [cue(L + 0.61, "slam", -12), cue(L + 0.61, "thump", -15)]
    R.shake(L + 0.61, 0.35)
    R.icons(L + 1.65, 1.90, [{"icon": "Video", "label": "TRAIN WITH ME"}], top=0.62)
    R.cues.append(cue(R.t, "rewind", -15, dur=0.5))
    R.sting(1)
    # 6844: morning, empty gym + his iFIT line (kept in full at his request 2027-01-02)
    L = R.talk("6844", 0.0, 9.95, shots=[
        (2.06, dict(zoom=[1.0, 1.08], fy=0.45, tin={"type": "zoom", "frames": 5})),   # "أحسن حاجة إن انت تتمرن الصبح والجيم فاضي"
        (4.80, dict(zoom=1.55, fy=0.40)),                                                # "بدأت أول حاجة بالكوب بتاعي اللي جايبه من iFIT"
        (7.18, dict(zoom=1.30, fy=0.42, tin={"type": "zoom", "frames": 4})),            # "وانت كمان تقدر تطلب كل اللي انت عايزه من iFIT"
        (9.95, dict(zoom=1.60, fy=0.40, settle=1.04)),                                   # "واستعمل Promo Code OSAMA10 وتاخد خصم إضافي"
    ])
    R.icons(L + 0.96, 1.05, [{"icon": "Sunrise", "label": "EMPTY GYM"}], top=0.66)
    R.icons(L + 3.06, 1.70, [{"icon": "CupSoda", "label": "FROM iFIT"}], top=0.66)
    R.title(L + 5.56, 1.58, ["ORDER FROM", "iFIT"], top=0.64, size=120, motion="smooth", accent_last=True)
    R.title(L + 7.66, 2.29, ["PROMO CODE", "OSAMA10"], top=0.52, size=130, motion="slam", eyebrow="iFIT", accent_last=True)
    R.shake(L + 8.36, 0.25)
    R.cues += [cue(L + 8.36, "stack", -15), cue(L + 9.26, "key", -18)]
    # 01 WARM-UP (6848)
    L = R.talk("6848", 0.0, 6.06, shots=[
        (1.46, dict(zoom=1.0, fy=0.45, tin={"type": "whip", "dir": "right"})),
        (3.98, dict(zoom=1.30, fy=0.42)),                                                 # "وسخّن كويس جداً عشان هي الحاجة الوحيدة"
        (6.06, dict(zoom=1.12, fy=0.44, tin={"type": "zoom", "frames": 4})),            # "من الإصابة وتخليك جاهز طول التمرين"
    ])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.05, 2.0, "01", "WARM-UP", sub="EXERCISE", top=0.70, side="left")
    R.icons(L + 3.98, 1.90, [{"icon": "ShieldCheck", "label": "NO INJURIES", "mark": "check"}], top=0.66)
    # 02 INCLINE DUMBBELL PRESS (6849): the line, the kick-up sped, reps, one slow-motion top
    L = R.talk("6849", 0.0, 2.62, shots=[(2.62, dict(zoom=1.12, fy=0.45, tin={"type": "whip", "dir": "left"}))])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 1.12, 1.50, "02", "INCLINE DB PRESS", sub="EXERCISE", top=0.70, side="left")
    fast(R, "6849", 2.62, 4.60, 2.5, fy=0.5)
    R.talk("6849", 4.60, 7.40, shots=[(5.85, dict(zoom=1.15, fy=0.45)), (7.40, dict(zoom=1.32, fy=0.40, fx=0.55, tin={"type": "zoom", "frames": 3}))])
    # 6850: "أهم حاجة في التمرين لما تخلص، تاخدوا الوزن التقيل كده وترجعوه مكانه، بص" (he re-racks, camera follows)
    L = R.talk("6850", 0.0, 5.40, shots=[
        (1.42, dict(zoom=1.0, fy=0.45, tin={"type": "whip", "dir": "right"})),
        (5.40, dict(zoom=1.0, fy=0.50)),
    ])
    R.cues.append(cue(L, "whip", -15))
    R.title(L + 2.78, 2.40, ["RE-RACK", "YOUR WEIGHTS"], top=0.62, size=120, motion="slam", eyebrow="GYM ETIQUETTE", accent_last=True)
    R.cues += [cue(L + 3.90, "clank", -14)]
    # 03 LAT PULLDOWN WIDE (6852)
    L = R.talk("6852", 0.0, 2.80, shots=[(2.80, dict(zoom=1.10, fy=0.45, tin={"type": "whip", "dir": "left"}))])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.96, 1.80, "03", "LAT PULLDOWN", sub="WIDE GRIP", top=0.70, side="left")
    fast(R, "6852", 2.80, 4.40, 2.5, fy=0.5)
    R.talk("6852", 4.40, 7.60, shots=[(6.15, dict(zoom=1.22, fy=0.40)), (7.60, dict(zoom=1.40, fy=0.36, fx=0.55, tin={"type": "zoom", "frames": 3}))])
    # 04 LATERAL + FRONT RAISES (6854): 5 + 5, from 8 to 12, the pump
    L = R.talk("6854", 0.0, 3.60, shots=[
        (1.86, dict(zoom=1.0, fy=0.35, tin={"type": "whip", "dir": "right"})),
        (3.60, dict(zoom=1.20, fy=0.32)),
    ])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.40, 1.60, "04", "LATERAL + FRONT", sub="EXERCISE", top=0.70, side="left")
    R.title(L + 2.84, 0.76, ["5 LATERAL"], top=0.66, size=120, motion="slam", accent_last=True)
    R.talk("6854", 3.60, 5.16, zoom=1.10, fy=0.34, tin={"type": "zoom", "frames": 3})
    L2 = R.talk("6854", 5.16, 11.60, shots=[
        (7.54, dict(zoom=1.0, fy=0.35, tin={"type": "zoom", "frames": 4})),               # "خمس عدات Front"
        (10.06, dict(zoom=1.25, fy=0.32)),                                               # "ببدأ من وزن التمانية وبنهي بالاتناشر"
        (11.60, dict(zoom=1.42, fy=0.30, settle=1.04)),                                  # "تعمل Pump حكاية"
    ]) - 5.16
    R.title(L2 + 5.58, 1.90, ["5 FRONT"], top=0.66, size=120, motion="slam", accent_last=True)
    R.title(L2 + 8.46, 1.55, ["8 → 12"], top=0.64, size=170, motion="slam", eyebrow="WEIGHT")
    R.shake(L2 + 9.18, 0.2)
    R.cues += [cue(L2 + 9.18, "stack", -16)]
    R.title(L2 + 10.56, 1.04, ["PUMP"], top=0.64, size=200, motion="slam", accent_last=True)
    R.shake(L2 + 10.56, 0.35)
    R.cues += [cue(L2 + 10.56, "boom", -15)]
    # 05 DUMBBELL BICEPS CURL (6859)
    L = R.talk("6859", 0.0, 2.80, shots=[(2.80, dict(zoom=1.12, fy=0.45, tin={"type": "whip", "dir": "left"}))])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.24, 2.0, "05", "BICEPS CURL", sub="EXERCISE", top=0.70, side="left")
    R.talk("6859", 2.80, 4.60, zoom=1.40, fy=0.42, tin={"type": "zoom", "frames": 3})
    # 06 TRICEPS ON THE CABLE (6864): he stands right of centre in the cable tower
    L = R.talk("6864", 0.0, 3.30, shots=[
        (1.80, dict(zoom=1.15, fy=0.45, fx=0.75, tin={"type": "whip", "dir": "right"})),
        (3.30, dict(zoom=1.32, fy=0.42, fx=0.78)),
    ])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.86, 1.80, "06", "TRICEPS · CABLE", sub="EXERCISE", top=0.70, side="left")
    R.talk("6864", 3.30, 5.00, zoom=1.25, fy=0.42, fx=0.76, tin={"type": "zoom", "frames": 3})
    # 07 SHRUGS (b6866 line, a6866 the set in the mirror)
    L = R.talk("b6866", 0.0, 2.20, shots=[(2.20, dict(zoom=1.0, fy=0.45, tin={"type": "whip", "dir": "left"}))])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.48, 1.70, "07", "SHRUGS", sub="LAST EXERCISE", top=0.70, side="left")
    R.talk("a6866", 0.50, 3.00, zoom=[1.05, 1.15], fy=0.40, tin={"type": "zoom", "frames": 4})
    # OUTRO (6874): "كده بخلّص سيشن الـUpper بتاعتي، باقي 6 أيام على الـCompetition، اعمل Follow واستنى التمرينات اللي جاية"
    L = R.talk("6874", 0.0, 4.70, shots=[
        (1.38, dict(zoom=1.0, fy=0.30, tin={"type": "whip", "dir": "right"})),
        (2.68, dict(zoom=1.18, fy=0.26)),
        (4.70, dict(zoom=1.32, fy=0.25, settle=1.05)),
    ])
    R.cues.append(cue(L, "whip", -15))
    R.title(L + 1.38, 1.24, ["6 DAYS OUT"], top=0.62, size=140, motion="slam", eyebrow="COMPETITION", accent_last=True)
    R.title(L + 2.68, 2.02, ["FOLLOW", "THE JOURNEY"], top=0.62, size=120, motion="slam", accent_last=True)
    R.shake(L + 2.68, 0.3)
    # the session log card (created motion piece), then the OSM end card
    t0 = R.piece("recap")
    R.cues += [cue(t0 + 0.52 + i * 0.2, "key", -18) for i in range(7)] + [cue(t0 + 2.0, "slam", -13), cue(t0 + 2.0, "thump", -15)]
    return R.build(["Upper،", "بالتسخين،", "الإصابة", "Incline", "مكانه،", "Lat", "Lateral", "خمس", "التمانية", "بالاتناشر،", "Pump",
                    "Biceps", "Triceps", "بالـShrugs", "6", "Follow"], "OSM · TRAIN WITH ME")


if __name__ == "__main__":
    render_assets()
    reel()
