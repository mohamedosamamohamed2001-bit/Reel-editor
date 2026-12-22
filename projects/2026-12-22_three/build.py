"""Three separate OSM Reels (Coach Osama 2026-12-22, Drive folder 1nQjHrOsi4H75cZrODVHtfTY-ZidBtwS7, 16 iPhone HLG takes).

    projects/2026-12-22_v1hyrox   HYROX · MYTH: you don't have to be the strongest   (6580 hook, 6579, 6578, 6577)
    projects/2026-12-22_v2coach   DO YOU NEED A COACH? (personal trainer)           (6586 hook, 6587, 6595, 6596, 6593, 6594, 6592)
    projects/2026-12-22_v3rest    REST BETWEEN SETS                                 (6603 real set as cold open, 6599, 6601, 6602)
    (6573 = an earlier take of the 6579 line, not used.)

Same studio system as the Etiquette series (Reel class: voice continuous, punch-ins on phrase edges, whips/zooms, kinetic
titles, icon tiles, step badges, checklists, shakes, one sound per graphic, original 120 bpm bed, OSM end card), each with
its own concept and its own sting (motion/pieces/etiquette_rule with label/eye). LOCKED COLOUR RULE: his colours are never
changed; the delivered file is tools/hdr_master.py (his HLG pixels untouched). The SDR render (NATIVE, no sharpening) is
only the working / QA copy. Captions = his exact words (ref/*.txt aligned in analysis/words/*.json); English terms in English.

    .venv/bin/python -I projects/2026-12-22_three/build.py [1 2 3]
"""
import json, math, subprocess, sys, urllib.parse
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, end_card, end_card_sfx, make_music, write_edit, END_DUR  # noqa: E402

FPS = 30
snap = lambda t: round(round(t * FPS) / FPS, 4)
js = lambda x: int(math.floor(x + 0.5))
TAKES = ["6577", "6578", "6579", "6580", "6586", "6587", "6592", "6593", "6594", "6595", "6596", "6599", "6601", "6602", "6603"]
SRC = {k: f"source/IMG_{k}.MOV" for k in TAKES}
WORDS = {k: json.loads((P / f"analysis/words/{k}.json").read_text())["segments"][0]["words"] for k in SRC}
STING_DUR = 1.8
STINGS = {
    1: "label=HYROX&rule=MYTH&title=STRENGTH ISN'T|EVERYTHING&eye=FACT CHECK&ar=الحقيقة",
    2: "label=PERSONAL TRAINER&rule=?&title=DO YOU NEED|A COACH?&eye=ASK THE COACH&ar=محتاج كوتش؟",
    3: "label=BETWEEN SETS&rule=30s&title=REST IS|TRAINING&eye=RECOVERY&ar=الراحة بين الستات",
}
# English terms he says in English stay English in the captions (Arabic prefix + isolated English part)
EN = {"هايروكس؟": "HYROX", "الهايروكس": "الـHYROX", "الاسترنث": "الـStrength", "والاندورانس": "والـEndurance", "والباور": "والـPower",
      "الستيشنز": "الـStations", "السليد": "الـSled", "بوش": "Push", "والسليد": "والـSled", "بول.": "Pull.", "الفاكتورز": "الـFactors",
      "بيرسونال": "Personal", "ترينر": "Trainer", "نولدج": "Knowledge", "نولدج،": "Knowledge،", "الريست": "الـRest", "السِت": "الـSet",
      "سِت،": "Set،"}
NATIVE = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
          "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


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
        music = make_music(proj, {"bpm": 120, "key": "E", "mode": "minor", "style": "drive", "seed": 50 + rule, "duration": T + END_DUR,
                                  "sections": music_sections + [{"type": "outro", "until": T + END_DUR}]}, gain_db=-16)
        media = {k: f"../2026-12-22_three/{v}" for k, v in SRC.items()}
        for r in STINGS:
            media[f"sting{r}"] = f"../2026-12-22_three/work/sting{r}.mp4"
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
# VIDEO 1 — HYROX: strength isn't everything (myth -> fact)
# =====================================================================================================================
def v1():
    R = Reel("2026-12-22_v1hyrox")
    # HOOK (close-up, 6580): the myth as a question, answered with a hard "لا" -> MYTH stamp
    L = R.talk("6580", 0.0, 5.30, shots=[
        (2.78, dict(zoom=[1.0, 1.06], fy=0.30)),
        (4.40, dict(zoom=1.16, fy=0.26, tin={"type": "zoom", "frames": 4})),            # "HYROX؟ الحقيقة هنا"
        (5.30, dict(zoom=1.30, fy=0.95, settle=1.05)),                                     # "لا."
    ])
    R.cues += [cue(0.0, "impact", -17), cue(0.0, "swell", -22)]
    R.title(L + 1.14, 1.6, ["TOO WEAK", "FOR HYROX?"], top=0.60, size=118, motion="smooth")
    R.title(L + 4.40, 0.88, ["MYTH."], top=0.62, size=220, motion="slam", eyebrow="FACT CHECK")
    R.shake(L + 4.40, 0.6)
    R.cues += [cue(L + 4.40, "boom", -14), cue(L + 4.40, "stack", -14)]
    R.cues.append(cue(R.t, "rewind", -15, dur=0.5))
    R.sting(1)
    # what HYROX really is (6579: he walks in talking and sits on the ball)
    L = R.talk("6579", 0.0, 5.95, shots=[
        (1.62, dict(zoom=1.0, fy=0.3, tin={"type": "zoom", "frames": 5})),
        (2.96, dict(zoom=1.06, fy=0.0)),                                                  # "هو مزيج ما بين" (he bends to sit: head kept)
        (5.95, dict(zoom=1.40, fy=0.6, settle=1.04)),                                     # Strength / Endurance / Power
    ])
    R.title(L + 0.0, 1.55, ["NOT JUST", "STRENGTH"], top=0.40, size=150, motion="slam", backdrop=True, accent_last=True)  # he walks in: head above the frame
    R.checklist(L + 2.90, 3.10, [(L + 2.96, "STRENGTH"), (L + 4.04, "ENDURANCE"), (L + 5.10, "POWER")], top=0.55)
    R.cues += [cue(L + 2.96, "thump", -17), cue(L + 4.04, "thump", -17), cue(L + 5.10, "slam", -15)]
    R.pulse(L + 5.10)
    # 6578: long runs + the stations
    L = R.talk("6578", 0.0, 6.85, shots=[
        (2.22, dict(zoom=1.30, fy=0.6, tin={"type": "whip", "dir": "left"})),          # "تجري مسافات طويلة"
        (3.96, dict(zoom=1.18, fy=0.6)),                                                  # "وفي نفس الوقت"
        (6.85, dict(zoom=1.08, fy=0.0, settle=1.02)),                                     # Sled Push / Sled Pull (standing: head in frame)
    ])
    R.cues.append(cue(L, "whip", -15))
    R.icons(L + 1.14, 1.10, [{"icon": "Footprints", "label": "LONG RUNS"}], top=0.56)
    R.badge(L + 3.96, 1.35, "◆", "STATIONS", sub="BETWEEN EVERY RUN", top=0.60, side="left")
    R.badge(L + 5.36, 0.62, "→", "SLED PUSH", top=0.60, side="right")
    R.badge(L + 5.98, 0.87, "←", "SLED PULL", top=0.68, side="left")
    R.cues += [cue(L + 5.40, "stack", -18), cue(L + 6.02, "stack", -18)]
    # 6577: the takeaway
    L = R.talk("6577", 0.0, 6.00, shots=[
        (2.04, dict(zoom=1.0, fy=0.3, tin={"type": "whip", "dir": "right"})),         # "مش لازم تكون أقوى واحد في الجيم"
        (3.56, dict(zoom=1.06, fy=0.0)),                                                  # "المهم إن انت لازم تشتغل على"
        (6.00, dict(zoom=1.40, fy=0.6, settle=1.05)),                                     # "كل الـFactors"
    ])
    R.cues.append(cue(L, "whip", -15))
    R.title(L + 0.0, 1.45, ["NOT THE", "STRONGEST"], top=0.40, size=150, motion="slam", backdrop=True, accent_last=True)   # covers the empty ball before he walks in
    R.title(L + 3.56, 2.40, ["TRAIN", "EVERY FACTOR"], top=0.66, size=124, motion="slam", accent_last=True)
    R.shake(L + 3.56, 0.3)
    sec = [{"type": "intro", "until": 5.30}, {"type": "build", "until": 5.30 + STING_DUR, "stop": True},
           {"type": "drop", "until": R.t - 6.0}, {"type": "groove", "until": R.t}]
    return R.build(["القوة", "الـStrength", "والـEndurance", "والـPower", "طويلة،", "الـFactors"], sec, 1, "OSM · HYROX FACT CHECK")


# =====================================================================================================================
# VIDEO 2 — do you need a personal trainer? (three cases -> the verdict)
# =====================================================================================================================
def v2():
    R = Reel("2026-12-22_v2coach")
    L = R.talk("6586", 0.0, 7.70, shots=[
        (1.94, dict(zoom=[1.10, 1.18], fy=0.6)),
        (4.90, dict(zoom=1.34, fy=0.6, tin={"type": "zoom", "frames": 4})),             # "Personal Trainer عشان تحقق نتيجة كويسة؟"
        (7.70, dict(zoom=1.20, fy=0.6)),                                                   # "الحقيقة هنا، مع إن ناس كتير قوي هتزعل مني"
    ])
    R.cues += [cue(0.0, "impact", -17), cue(0.0, "swell", -22)]
    R.title(L + 0.20, 4.64, ["PERSONAL", "TRAINER?"], top=0.57, size=130, motion="smooth", accent_last=True)
    R.icons(L + 5.92, 1.65, [{"icon": "Flame", "label": "UNPOPULAR OPINION"}], top=0.57)
    R.cues.append(cue(R.t, "rewind", -15, dur=0.5))
    R.sting(2)
    # the answer lands right after the sting
    L = R.talk("6586", 7.90, 8.60, zoom=1.42, fy=0.6, tin={"type": "zoom", "frames": 3})
    R.title(L + 0.12, 0.62, ["NOT ALWAYS."], top=0.58, size=150, motion="slam")
    R.shake(L + 0.12, 0.5)
    R.cues += [cue(L + 0.12, "boom", -15)]
    # CASE 01: experienced -> you can do it solo (6587)
    L = R.talk("6587", 0.0, 7.95, shots=[
        (2.94, dict(zoom=1.30, fy=0.6, tin={"type": "whip", "dir": "left"})),
        (5.98, dict(zoom=1.18, fy=0.6)),
        (7.95, dict(zoom=1.40, fy=0.6, settle=1.04)),                                     # "تقدر تعمل نتيجة كويسة"
    ])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.05, 2.80, "01", "EXPERIENCED", sub="CASE", top=0.62, side="left")
    R.checklist(L + 2.90, 3.20, [(L + 2.94, "RIGHT FORM"), (L + 4.68, "A PLAN FOR YOUR GOAL")], top=0.56)
    R.title(L + 6.50, 1.40, ["SOLO ✓"], top=0.58, size=170, motion="slam", accent_last=True)
    # CASE 02: beginner -> you need a coach, at least at the start (6595 + 6596)
    L = R.talk("6595", 0.0, 8.40, shots=[
        (2.90, dict(zoom=1.30, fy=0.6, tin={"type": "whip", "dir": "right"})),
        (6.70, dict(zoom=1.18, fy=0.6)),
        (8.40, dict(zoom=1.42, fy=0.6, settle=1.05)),                                     # "محتاج كوتش معاك"
    ])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.05, 2.80, "02", "BEGINNER", sub="CASE", top=0.62, side="left")
    R.icons(L + 2.90, 2.90, [{"icon": "Dumbbell", "label": "NEW TO THE MACHINES"}], top=0.57)
    R.title(L + 6.74, 1.60, ["COACH ✓"], top=0.58, size=170, motion="slam", accent_last=True)
    R.shake(L + 6.74, 0.3)
    L = R.talk("6596", 0.0, 3.55, shots=[(3.55, dict(zoom=[1.18, 1.26], fy=0.6, tin={"type": "zoom", "frames": 4}))])
    R.cues.append(cue(L, "whoosh_in", -18))
    R.title(L + 0.0, 1.45, ["AT THE START"], top=0.58, size=120, motion="smooth")
    R.icons(L + 1.94, 1.55, [{"icon": "UserCheck", "label": "THEN SOLO"}], top=0.57)
    # CASE 03: advanced but stuck -> a coach (6593)
    L = R.talk("6593", 0.0, 17.95, shots=[
        (2.98, dict(zoom=1.30, fy=0.6, tin={"type": "whip", "dir": "left"})),           # "لو انت حد متقدم شوية وبتعرف تتمرن صح"
        (5.92, dict(zoom=1.18, fy=0.6)),                                                  # "بس واقف عند نقطة معينة ومش لاقي أي نتيجة"
        (7.86, dict(zoom=1.40, fy=0.6, settle=1.04)),                                     # "فانت ساعتها لازم يكون معاك كوتش"
        (10.58, dict(zoom=1.20, fy=0.6)),                                                 # "عشان يعني ده تخصصنا"
        (12.90, dict(zoom=1.45, fy=0.6, tin={"type": "zoom", "frames": 4})),            # Knowledge x3
        (16.78, dict(zoom=1.22, fy=0.6)),                                                 # "فاحنا نقدر لو حتة بسيطة نزودهالك"
        (17.95, dict(zoom=1.38, fy=0.6, settle=1.04)),                                    # "ده هيفرق معاك جداً"
    ])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.05, 2.85, "03", "ADVANCED", sub="CASE", top=0.62, side="left")
    R.icons(L + 3.42, 2.40, [{"icon": "TrendingDown", "label": "STUCK. NO RESULTS", "mark": "x"}], top=0.57)
    R.title(L + 6.78, 1.70, ["COACH ✓"], top=0.58, size=170, motion="slam", accent_last=True)
    R.icons(L + 9.12, 1.40, [{"icon": "GraduationCap", "label": "OUR SPECIALTY"}], top=0.57)
    for k, x in enumerate((11.24, 11.80, 12.20)):                                          # the triple: stacks up word by word
        R.title(L + x, 12.95 - x, ["KNOWLEDGE"] * (k + 1), top=0.56, size=96, motion="slam", sfx=False)
        R.cues += [cue(L + x, "slam", -14 + k), cue(L + x, "thump", -16)]
        R.shake(L + x, 0.18 + 0.1 * k)
    R.icons(L + 15.00, 1.75, [{"icon": "Target", "label": "SMALL TWEAKS"}], top=0.57)
    R.title(L + 16.92, 1.00, ["BIG DIFFERENCE"], top=0.58, size=128, motion="slam", accent_last=True)
    # point two (6594): training is more than 3x10
    L = R.talk("6594", 0.0, 10.65, shots=[
        (1.10, dict(zoom=1.30, fy=0.6, tin={"type": "whip", "dir": "right"})),
        (3.58, dict(zoom=1.42, fy=0.6, settle=1.04)),                                     # "التمرين مش عبارة إن انت تمرن 3 في 10"
        (7.58, dict(zoom=1.18, fy=0.6)),                                                  # "في حاجات تانية كتير ... مش حاجة واحدة ثابتة"
        (10.65, dict(zoom=1.32, fy=0.6, tin={"type": "zoom", "frames": 4})),            # "الكوتش ساعتها يقدر يوجهك"
    ])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.05, 1.10, "+", "POINT TWO", top=0.62, side="left")
    R.icons(L + 2.78, 1.70, [{"icon": "Repeat", "label": "NOT JUST 3 × 10", "mark": "x"}], top=0.57)
    R.icons(L + 5.80, 1.75, [{"icon": "Layers", "label": "NEVER ONE FIXED THING"}], top=0.57)
    R.icons(L + 8.42, 2.10, [{"icon": "Compass", "label": "THE COACH GUIDES YOU"}], top=0.57)
    # the verdict (6592)
    L = R.talk("6592", 0.0, 4.85, shots=[
        (1.46, dict(zoom=1.18, fy=0.6, tin={"type": "zoom", "frames": 5})),
        (4.85, dict(zoom=1.38, fy=0.6, settle=1.05)),
    ])
    R.cues.append(cue(L, "whoosh_in", -16))
    R.title(L + 1.46, 1.70, ["YOUR GOAL", "FIRST"], top=0.56, size=130, motion="slam", accent_last=True)
    R.shake(L + 1.46, 0.3)
    R.checklist(L + 3.20, 1.65, [(L + 3.48, "SOLO"), (L + 4.14, "WITH A COACH")], top=0.58)
    sec = [{"type": "intro", "until": 7.70}, {"type": "build", "until": 7.70 + STING_DUR, "stop": True},
           {"type": "drop", "until": R.t - 20.0}, {"type": "groove", "until": R.t}]
    return R.build(["Personal", "Trainer", "خبرة", "مبتدئ", "كوتش", "Knowledge", "لهدفك،"], sec, 2, "OSM · ASK THE COACH")


# =====================================================================================================================
# VIDEO 3 — rest between sets (a real set as the cold open)
# =====================================================================================================================
def v3():
    R = Reel("2026-12-22_v3rest")
    # COLD OPEN (6603): the last rep, the effort, dumbbells down, breathing on the bench -> the question
    L = R.talk("6603", 0.0, 8.50, shots=[
        (1.20, dict(zoom=1.06, fy=0.35)),                                                  # last rep + effort
        (2.70, dict(zoom=1.0, fy=0.40)),                                                   # dumbbells down
        (4.45, dict(zoom=1.22, fy=0.26, settle=1.04)),                                     # breathing: the rest
        (6.84, dict(zoom=[1.0, 1.08], fy=0.30, tin={"type": "zoom", "frames": 4})),      # "لو انت بتريح ثلاثين ثانية بس"
        (8.50, dict(zoom=1.30, fy=0.26, settle=1.04)),                                     # "ما بين كل Set، اسمعني الفيديو ده"
    ])
    R.cues += [cue(L + 0.40, "impact", -19), cue(L + 1.62, "clank", -11, pitch=0.85), cue(L + 1.70, "clank", -15, pitch=0.95),
               cue(L + 1.62, "thump", -14)]
    R.shake(L + 1.62, 0.35)
    R.badge(L + 2.75, 1.70, "⏱", "REST", sub="00:30", top=0.62, side="left")
    R.cues += [cue(L + 2.80 + 0.5 * k, "key", -18) for k in range(4)]
    R.title(L + 5.74, 1.05, ["30s?"], top=0.58, size=230, motion="slam", accent_last=True)
    R.shake(L + 5.74, 0.45)
    R.cues += [cue(L + 5.74, "boom", -16)]
    R.cues.append(cue(R.t, "rewind", -15, dur=0.5))
    R.sting(3)
    # 6599: rest is not wasted time
    L = R.talk("6599", 0.0, 11.85, shots=[
        (2.10, dict(zoom=1.0, fy=0.30, tin={"type": "zoom", "frames": 5})),
        (4.80, dict(zoom=1.20, fy=0.24, settle=1.04)),                                     # "ده وقت مهم جداً ويمكن أهم من التمرين نفسه"
        (7.14, dict(zoom=1.0, fy=0.30, tin={"type": "whip", "dir": "left"})),            # "جسمك بيبقى محتاج إنه هو"
        (8.96, dict(zoom=1.22, fy=0.24)),                                                  # "يستعيد الطاقة بتاعته من تاني"
        (11.85, dict(zoom=1.08, fy=0.28, tin={"type": "zoom", "frames": 4})),            # "عشان تقدر تأدي الـSet اللي بعدها بنفس الكفاءة"
    ])
    R.icons(L + 1.44, 1.30, [{"icon": "Hourglass", "label": "WASTED TIME?", "mark": "x"}], top=0.60)
    R.title(L + 3.20, 1.55, ["MAYBE MORE", "IMPORTANT"], top=0.60, size=118, motion="smooth", accent_last=True)
    R.icons(L + 7.14, 1.80, [{"icon": "BatteryCharging", "label": "RECHARGE"}], top=0.60)
    R.cues += [cue(L + 7.30, "swell", -19)]
    R.checklist(L + 9.40, 2.40, [(L + 9.64, "NEXT SET"), (L + 10.80, "SAME QUALITY")], top=0.60)
    # 6601: rushing the rest
    L = R.talk("6601", 0.0, 6.30, shots=[
        (1.74, dict(zoom=1.20, fy=0.24, tin={"type": "whip", "dir": "right"})),          # "ولو بتستعجل في الراحة"
        (4.14, dict(zoom=1.0, fy=0.30)),                                                   # weights down / reps down
        (6.30, dict(zoom=1.30, fy=0.22, settle=1.05)),                                     # "أنا ليه مش بتطور"
    ])
    R.cues.append(cue(L, "whip", -15))
    R.badge(L + 0.05, 1.65, "!", "RUSHING", top=0.62, side="left")
    R.icons(L + 2.02, 1.05, [{"icon": "TrendingDown", "label": "WEIGHT ↓"}], top=0.60)
    R.icons(L + 3.10, 1.00, [{"icon": "TrendingDown", "label": "REPS ↓"}], top=0.60)
    R.title(L + 5.06, 1.20, ["NO PROGRESS?"], top=0.60, size=130, motion="slam")
    R.shake(L + 5.06, 0.3)
    # 6602: the rule
    L = R.talk("6602", 0.0, 3.85, shots=[
        (0.88, dict(zoom=1.30, fy=0.22, tin={"type": "zoom", "frames": 4})),
        (3.85, dict(zoom=1.08, fy=0.28)),
    ])
    R.cues.append(cue(L, "whoosh_in", -16))
    R.title(L + 0.0, 0.90, ["TRAIN RIGHT."], top=0.58, size=150, motion="slam", accent_last=True)
    R.shake(L + 0.0, 0.3)
    R.title(L + 1.06, 2.70, ["DON'T RUSH", "YOUR REST"], top=0.58, size=124, motion="smooth")
    sec = [{"type": "intro", "until": 8.50}, {"type": "build", "until": 8.50 + STING_DUR, "stop": True},
           {"type": "drop", "until": R.t - 10.0}, {"type": "groove", "until": R.t}]
    return R.build(["الـRest", "مهم", "يستعيد", "الطاقة", "أوزانك", "العدّات", "صح،"], sec, 3, "OSM · REST BETWEEN SETS")


if __name__ == "__main__":
    render_stings()
    for w in sys.argv[1:] or ["1", "2", "3"]:
        {"1": v1, "2": v2, "3": v3}[w]()
