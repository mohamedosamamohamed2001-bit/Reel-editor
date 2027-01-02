"""Two OSM Reels from one Drive folder (Coach Osama 2027-01-02, folder 1H7s8OclNQhDzqlbik77UwBdV9PF4zi3Z, 11 iPhone HLG takes).

    projects/2027-01-02_v1taper   RACE WEEK: I cut the intensity, I don't add it   (close-up setup: 6803 hook, 6821, 6820, 6822, 6819)
    projects/2027-01-02_v2fuel    WHAT TO EAT BEFORE THE RACE                       (wide setup:     6818 hook, 6817, 6816, 6815, 6814)
    (6804 = the same recording as 6822, same creation time, 20 frames shorter: not used.)

His brief (PERMANENT): premium edit, created motion graphics, footage colours untouched, background untouched,
NO MUSIC, his original voice exactly as recorded (cut per take with 8 ms fades, level gain to -14 LUFS only: no EQ,
no denoise, no compression), SFX allowed. Same studio system as 2026-12-22_three (Reel class) minus the music bed and
the dialogue chain. Explainer scenes = motion/pieces/race_prep (scene per beat, timed to his words); series sting =
motion/pieces/etiquette_rule with label/eye. Delivery = tools/hdr_master.py (his HLG pixels untouched); the SDR
render is only the working / QA copy. Captions = his exact words (ref/*.txt aligned in analysis/words/*.json).

    .venv/bin/python -I projects/2027-01-02_drive_edit/build.py [1 2]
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
SRC = {"6803": "source/IMG_6803.mov", **{k: f"source/IMG_{k}.MOV" for k in ["6814", "6815", "6816", "6817", "6818", "6819", "6820", "6821", "6822"]}}
WORDS = {k: json.loads((P / f"analysis/words/{k}.json").read_text())["segments"][0]["words"] for k in SRC}
STING_DUR = 1.8
STINGS = {
    1: "label=RACE WEEK&rule=-6&title=TRAIN LESS.|NOT ZERO.&eye=COMPETITION PREP&ar=أسبوع الكمبتيشن",
    2: "label=RACE FUEL&rule=#1&title=NOTHING NEW|ON RACE DAY&eye=COMPETITION PREP&ar=أكل الكمبتيشن",
}
PIECES = {"taper": 3.8, "fatigue": 4.7, "daybefore": 4.3, "minus3": 4.7}
EN = {}
NATIVE = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
          "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def render_assets():
    for k, q in STINGS.items():
        out = P / f"work/sting{k}.mp4"
        if not out.exists():
            subprocess.run(["node", str(ROOT / "tools/seek_render.js"), str(ROOT / "motion/pieces/etiquette_rule/piece.html"), str(out),
                            "--dur", str(STING_DUR), "--fps", "30", "--sub", "4", "--crf", "12",
                            "--query", urllib.parse.quote(q, safe="=&|")], check=True)
    for s, d in PIECES.items():
        out = P / f"work/piece_{s}.mp4"
        if not out.exists():
            subprocess.run(["node", str(ROOT / "tools/seek_render.js"), str(ROOT / "motion/pieces/race_prep/piece.html"), str(out),
                            "--dur", str(d), "--fps", "30", "--sub", "4", "--crf", "12", "--query", f"scene={s}"], check=True)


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
        media = {k: f"../2027-01-02_drive_edit/{v}" for k, v in SRC.items()}
        for r in STINGS:
            media[f"sting{r}"] = f"../2027-01-02_drive_edit/work/sting{r}.mp4"
        for s in PIECES:
            media[f"sting_{s}"] = f"../2027-01-02_drive_edit/work/piece_{s}.mp4"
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
# VIDEO 1 — RACE WEEK: "I cut the intensity, I don't add it" (close-up setup: face ~y 0.20-0.32, chest from 0.40)
# =====================================================================================================================
def v1():
    R = Reel("2027-01-02_v1taper")
    # HOOK (6803): "باقي 6 أيام على الـCompetition، وعلى فكرة أنا بقلل شدة التمرين مش بزودها"
    L = R.talk("6803", 0.0, 4.10, shots=[
        (1.34, dict(zoom=[1.0, 1.06], fy=0.30)),
        (2.08, dict(zoom=1.18, fy=0.28, tin={"type": "zoom", "frames": 4})),          # "وعلى فكرة"
        (4.10, dict(zoom=1.34, fy=0.27, settle=1.04)),                                   # "أنا بقلل شدة التمرين مش بزودها"
    ])
    R.cues += [cue(0.0, "impact", -17), cue(0.0, "swell", -22)]
    R.title(L + 0.10, 1.90, ["6 DAYS", "OUT"], top=0.60, size=150, motion="slam", eyebrow="COMPETITION", accent_last=True)
    R.shake(L + 0.10, 0.4)
    R.icons(L + 2.46, 0.90, [{"icon": "Gauge", "label": "INTENSITY", "mark": "down"}], top=0.58)
    R.title(L + 3.36, 0.74, ["NOT UP."], top=0.60, size=170, motion="slam")
    R.shake(L + 3.36, 0.3)
    R.cues += [cue(L + 3.36, "boom", -16)]
    R.cues.append(cue(R.t, "rewind", -15, dur=0.5))
    R.sting(1)
    # 6821: "أنا بقلل شدة التمرين، مش معناه إن أنا برتاح خالص"
    L = R.talk("6821", 0.0, 3.40, shots=[
        (1.40, dict(zoom=1.0, fy=0.30, tin={"type": "zoom", "frames": 5})),
        (3.40, dict(zoom=1.26, fy=0.27, settle=1.04)),                                   # "مش معناه إن أنا برتاح خالص"
    ])
    R.badge(L + 0.05, 1.30, "↓", "LESS INTENSITY", top=0.62, side="left")
    R.icons(L + 2.14, 1.20, [{"icon": "BedDouble", "label": "FULL REST?", "mark": "x"}], top=0.58)
    # 6820: fewer sets, distance about half (explainer scene), keep training until about a day before
    L = R.talk("6820", 0.0, 8.34, shots=[
        (0.60, dict(zoom=1.14, fy=0.28, tin={"type": "whip", "dir": "left"})),          # "يعني مثلاً"
        (4.40, dict(src="sting_taper", cin=0.0, grade="null", tin={"type": "zoom", "frames": 4})),  # sets / distance / half
        (6.10, dict(zoom=1.0, fy=0.30, tin={"type": "whip", "dir": "right"})),          # "لكن بفضل أتمرن لغاية قبل الـCompetition تقريباً"
        (8.34, dict(zoom=1.30, fy=0.27, settle=1.04)),                                   # "بيوم، عشان جسمي يفضل متعود على التمرين"
    ])
    R.cues += [cue(L, "whip", -15), cue(L + 0.60, "whoosh_in", -15)]
    R.cues += [cue(L + 0.60 + 0.45 + i * 0.16, "blip", -21) for i in range(6)] + [cue(L + 0.60 + 1.55, "stack", -17),
               cue(L + 0.60 + 1.8, "key", -19), cue(L + 0.60 + 2.3, "click", -19), cue(L + 4.40, "whip", -15)]
    R.badge(L + 6.10, 1.20, "-1", "DAY BEFORE", sub="STILL TRAINING", top=0.62, side="left")
    R.checklist(L + 6.40, 1.94, [(L + 6.62, "BODY STAYS USED TO IT")], top=0.58)
    # 6822: what you built in a week won't go in the rest week; push before the race and the fatigue stays (explainer)
    L = R.talk("6822", 0.0, 8.75, shots=[
        (2.02, dict(zoom=1.22, fy=0.28, tin={"type": "whip", "dir": "left"})),         # "اللي انت بنيته في أسبوع"
        (4.04, dict(zoom=1.0, fy=0.30)),                                                  # "في الأسبوع اللي انت هتريح فيه قبل الـCompetition"
        (8.75, dict(src="sting_fatigue", cin=0.0, grade="null", tin={"type": "zoom", "frames": 4})),  # push -> fatigue stays
    ])
    R.cues.append(cue(L, "whip", -15))
    R.title(L + 0.22, 1.70, ["WHAT YOU BUILT", "STAYS"], top=0.60, size=110, motion="smooth", accent_last=True)
    R.icons(L + 2.48, 1.50, [{"icon": "BatteryCharging", "label": "REST WEEK"}], top=0.58)
    R.cues += [cue(L + 4.04, "whoosh_in", -15), cue(L + 4.04 + 0.9, "swell", -20), cue(L + 4.04 + 2.75, "slam", -15),
               cue(L + 4.04 + 2.75, "thump", -16)]
    R.shake(L + 4.04 + 2.75, 0.25)
    # 6819 outro: fired up + rested, not drained; follow for the result
    L = R.talk("6819", 0.0, 4.65, shots=[
        (1.34, dict(zoom=1.0, fy=0.30, tin={"type": "zoom", "frames": 5})),
        (3.08, dict(zoom=1.22, fy=0.27)),                                                 # "متحمس ومرتاح، مش مجهد"
        (4.65, dict(zoom=1.36, fy=0.27, settle=1.05)),                                   # "وتابعني عشان تعرف النتيجة"
    ])
    R.cues.append(cue(L, "whoosh_in", -16))
    R.checklist(L + 1.20, 1.86, [(L + 1.34, "FIRED UP"), (L + 1.92, "RESTED"), (L + 2.40, "NOT DRAINED")], top=0.56)
    R.title(L + 3.08, 1.57, ["FOLLOW FOR", "THE RESULT"], top=0.60, size=118, motion="slam", accent_last=True)
    R.shake(L + 3.08, 0.3)
    return R.build(["الـCompetition،", "بقلل", "شدة", "الـSets", "للنص،", "بيوم،", "متعود", "بنيته", "التعب", "متحمس", "ومرتاح،", "النتيجة"],
                   "OSM · COMPETITION PREP")


# =====================================================================================================================
# VIDEO 2 — WHAT TO EAT BEFORE THE RACE (wide setup: face ~y 0.23-0.33, hands at 0.45, legs 0.55-0.78)
# =====================================================================================================================
def v2():
    R = Reel("2027-01-02_v2fuel")
    # HOOK (6818): "أكبر غلطة أكل قبل أي سباق، إنك تجرب حاجة جديدة"
    L = R.talk("6818", 0.0, 3.06, shots=[
        (1.46, dict(zoom=[1.30, 1.38], fy=0.30)),
        (3.06, dict(zoom=1.62, fy=0.28, tin={"type": "zoom", "frames": 4}, settle=1.04)),  # "إنك تجرب حاجة جديدة"
    ])
    R.cues += [cue(0.0, "impact", -17), cue(0.0, "swell", -22)]
    R.title(L + 0.05, 1.40, ["#1 MISTAKE"], top=0.62, size=150, motion="slam", eyebrow="RACE FUEL")
    R.shake(L + 0.05, 0.4)
    R.title(L + 1.90, 1.16, ["TRYING", "SOMETHING NEW"], top=0.62, size=110, motion="slam", accent_last=True)
    R.cues.append(cue(R.t, "rewind", -15, dur=0.5))
    R.sting(2)
    # 6817: "مكمل جديد، أكل جديد، أي حاجة جديدة ممكن تبوظ معدتك اليوم ده"
    L = R.talk("6817", 0.0, 4.40, shots=[
        (1.52, dict(zoom=1.40, fy=0.30, tin={"type": "whip", "dir": "left"})),
        (2.48, dict(zoom=1.18, fy=0.30)),                                                 # "أي حاجة جديدة"
        (4.40, dict(zoom=1.56, fy=0.28, settle=1.04)),                                   # "ممكن تبوظ معدتك اليوم ده"
    ])
    R.cues.append(cue(L, "whip", -15))
    R.icons(L + 0.0, 0.84, [{"icon": "Pill", "label": "NEW SUPPLEMENT", "mark": "x"}], top=0.60)
    R.icons(L + 0.86, 1.40, [{"icon": "Utensils", "label": "NEW FOOD", "mark": "x"}], top=0.60)
    R.title(L + 2.72, 1.68, ["UPSET", "STOMACH"], top=0.62, size=130, motion="slam", accent_last=True)
    R.shake(L + 2.72, 0.3)
    # 6816: "بس في حاجة فعلاً لازم تغيرها اليوم اللي قبله"
    L = R.talk("6816", 0.0, 2.40, shots=[
        (1.16, dict(zoom=1.18, fy=0.30, tin={"type": "zoom", "frames": 5})),
        (2.40, dict(zoom=1.48, fy=0.28, settle=1.04)),
    ])
    R.cues.append(cue(L, "whoosh_in", -16))
    R.title(L + 0.30, 1.30, ["BUT ONE THING", "CHANGES"], top=0.62, size=110, motion="smooth", accent_last=True)
    R.badge(L + 1.64, 0.76, "-1", "THE DAY BEFORE", top=0.62, side="left")
    # 6815: carbs up the night before (explainer), then avoid heavy / fibre / fat
    L = R.talk("6815", 0.0, 10.0, shots=[
        (0.60, dict(zoom=1.30, fy=0.30, tin={"type": "whip", "dir": "right"})),         # "ومن قبلها لازم"
        (4.90, dict(src="sting_daybefore", cin=0.0, grade="null", tin={"type": "zoom", "frames": 4})),  # carbs: rice / pasta / potatoes
        (8.16, dict(zoom=1.20, fy=0.30, tin={"type": "whip", "dir": "left"})),          # "وابعد عن الأكلات التقيلة ..."
        (10.0, dict(zoom=1.50, fy=0.28, settle=1.04)),                                   # "عشان معدتك دايماً تفضل مرتاحة"
    ])
    R.cues += [cue(L, "whip", -15), cue(L + 0.60, "whoosh_in", -15), cue(L + 0.60 + 0.3, "accent", -19)]
    R.cues += [cue(L + 0.60 + x, "blip", -18) for x in (1.3, 1.76, 2.16)] + [cue(L + 0.60 + x + 0.1, "click", -21) for x in (1.3, 1.76, 2.16)]
    R.cues.append(cue(L + 4.90, "whip", -15))
    R.badge(L + 4.90, 0.84, "✕", "AVOID", top=0.62, side="left")
    R.icons(L + 5.74, 0.90, [{"icon": "Beef", "label": "HEAVY FOOD", "mark": "x"}], top=0.60)
    R.icons(L + 6.66, 0.70, [{"icon": "Salad", "label": "FIBRE", "mark": "x"}], top=0.60)
    R.icons(L + 7.40, 0.74, [{"icon": "Droplet", "label": "FAT", "mark": "x"}], top=0.60)
    R.icons(L + 8.44, 1.50, [{"icon": "Smile", "label": "EASY ON THE STOMACH", "mark": "check"}], top=0.60)
    # 6814: race day, 3 h before: protein + carbs, a bit more carb (explainer); good luck
    L = R.talk("6814", 0.0, 7.95, shots=[
        (1.06, dict(zoom=1.20, fy=0.30, tin={"type": "zoom", "frames": 5})),           # "واليوم اللي فيه الـCompetition"
        (5.76, dict(src="sting_minus3", cin=0.0, grade="null", tin={"type": "zoom", "frames": 4})),   # -3 h, protein + carbs
        (7.95, dict(zoom=1.42, fy=0.28, tin={"type": "whip", "dir": "right"}, settle=1.04)),  # "وبالتوفيق للجميع في الـCompetition"
    ])
    R.cues.append(cue(L, "whoosh_in", -16))
    R.badge(L + 0.10, 0.94, "◆", "RACE DAY", top=0.62, side="left")
    R.cues += [cue(L + 1.06, "whoosh_in", -15), cue(L + 1.06 + 0.25, "key", -18), cue(L + 1.06 + 0.6, "click", -20),
               cue(L + 1.06 + 2.0, "blip", -18), cue(L + 1.06 + 2.45, "blip", -18), cue(L + 1.06 + 3.5, "accent", -19), cue(L + 5.76, "whip", -15)]
    R.title(L + 5.90, 2.05, ["GOOD LUCK"], top=0.62, size=160, motion="slam", eyebrow="COMPETITION DAY", accent_last=True)
    R.shake(L + 5.90, 0.3)
    return R.build(["أكبر", "غلطة", "جديدة", "معدتك", "كربوهيدرات،", "رز", "مكرونة", "بطاطس،", "التقيلة", "مرتاحة", "بتلات", "بروتين", "وكارب،", "زيادة"],
                   "OSM · COMPETITION PREP")


if __name__ == "__main__":
    render_assets()
    for w in sys.argv[1:] or ["1", "2"]:
        {"1": v1, "2": v2}[w]()
