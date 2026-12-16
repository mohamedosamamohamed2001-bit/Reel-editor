"""OSM "Gym Floor Etiquette" series (Coach Osama 2026-12-16): 3 videos x 2 opening concepts = 6 edits.

    projects/2026-12-16_etq<N><A|B>      N = 1 share the machine / 2 scrolling on the machine / 3 re-rack your weights

Same series system in all six (blueprint.md):
  * Version A "FOUL CALL": his hook line first, then a referee freeze-frame on the offence (whistle, shutter, slam
    "FOUL!"), then the RULE sting (motion/pieces/etiquette_rule), the skit and the lesson.
  * Version B "INSTANT REPLAY": a cold open on the offence in REAL slow motion (his 120 fps footage), broadcast
    REPLAY badge + tracking ring on the offence + a question title, rewind into the RULE sting, then his hook line,
    the skit and the lesson.
Everything after the opening is the same edit in A and B. His voice is cut from the takes (voiceTrack), so cutaways
(the offence) play under his words; captions are his exact words (ref/*.txt, aligned in work/words/*.json).

    .venv/bin/python -I projects/2026-12-16_etiquette/build.py [1A 1B ...]
"""
import json, math, shutil, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, end_card, end_card_sfx, make_music, write_edit, END_DUR  # noqa: E402

FPS = 30
snap = lambda t: round(round(t * FPS) / FPS, 4)
js = lambda x: int(math.floor(x + 0.5))
SRC = {k: f"source/dl/{k}.mov" for k in ["one1", "one2", "one3", "two1", "two2", "two3", "three1", "three2"]}
WORDS = {k: json.loads((P / f"work/words/{k}.json").read_text())["segments"][0]["words"] for k in SRC}
RULES = {1: ("01", "SHARE THE MACHINE"), 2: ("02", "NO SCROLLING|ON THE MACHINE"), 3: ("03", "RE-RACK YOUR WEIGHTS")}
STING_DUR = 1.8
# Coach Osama 2026-12-16: "don't touch the colours, I want the real colours of the video". No creative grade: only the
# technical HLG (iPhone HDR) -> BT.709 conversion every SDR player does to show it, nothing else (no WB, contrast,
# saturation or vibrance changes).
NATIVE = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
          "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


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
    def build(self, keywords, music_sections, rule):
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
        (proj / "work/words.json").write_text(json.dumps({"segments": [{"words": self.words}]}, ensure_ascii=False))
        ec = end_card(T)
        ec.update(image="brand/end/osm-end-photo.jpg", sub="GYM FLOOR ETIQUETTE · RULE " + RULES[rule][0])
        cues = self.cues + end_card_sfx(T)
        music = make_music(proj, {"bpm": 120, "key": "E", "mode": "minor", "style": "drive", "seed": 30 + rule, "duration": T + END_DUR,
                                  "sections": music_sections + [{"type": "outro", "until": T + END_DUR}]}, gain_db=-16)
        media = {k: f"../2026-12-16_etiquette/{v}" for k, v in SRC.items()}
        for r in (1, 2, 3):
            media[f"sting{r}"] = f"../2026-12-16_etiquette/work/sting{r}.mp4"
        edit = {
            "title": self.slug, "fps": FPS, "width": 1080, "height": 1920, "media": media,
            "plates": {"grade": NATIVE, "sharpen": "cas=strength=0.25"}, "clips": self.clips, "overlays": self.ov + [ec],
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
# VIDEO 1 — share the machine (one1 hook, one3 skit, one2 lesson)
# =====================================================================================================================
def v1(ver):
    R = Reel(f"2026-12-16_etq1{ver}")
    if ver == "A":
        # A: FOUL CALL. His hook line with a slow push, the other member resting on the machine behind him.
        R.talk("one1", 0.0, 2.80, zoom=[1.0, 1.10], fy=0.42)
        R.track(0.70, 1.9, "THIS GUY", [{"t": 0, "x": 0.74, "y": 0.56}, {"t": 1.9, "x": 0.76, "y": 0.56}], side="left")
        R.foul("one3", 6.30, 1.05, zoom=1.45, fy=0.50, fx=0.66, eyebrow="RESTING ON THE MACHINE")
        R.sting(1)
    else:
        # B: INSTANT REPLAY. Real slow motion of the member scrolling between his "sets" while Coach Osama waits.
        t0 = R.pic("one3", 5.30, 6.50, speed=0.42, zoom=1.35, fy=0.52, fx=0.62)
        R.cues += [cue(0.0, "rewind", -15, dur=0.5), cue(0.02, "impact", -16), cue(0.0, "swell", -20)]
        R.badge(0.10, 2.70, "▶", "REPLAY", sub="GYM FLOOR CAM", top=0.40, side="left")   # under the member's chin
        R.track(0.45, 2.30, "STILL RESTING", [{"t": 0, "x": 0.56, "y": 0.64}, {"t": 2.3, "x": 0.56, "y": 0.64}], side="left")
        R.title(1.25, 1.55, ["IS THIS", "YOU?"], top=0.66, size=150, motion="smooth")
        R.pulse(1.25)
        R.cues.append(cue(R.t, "rewind", -14))
        R.sting(1)
        R.talk("one1", 0.0, 2.80, zoom=[1.0, 1.10], fy=0.42)
    # ---- shared main edit ----
    # skit: he asks to swap, the member pulls his headphones off, "only two sets", "two?", "yeah yeah"
    s = R.talk("one3", 1.90, 10.10, shots=[
        (4.05, dict(zoom=1.0, tin={"type": "whip", "dir": "left"})),
        (5.85, dict(zoom=1.22, fy=0.46, fx=0.58)),                       # headphones off: "إيه؟" / "ممكن أبدّل؟"
        (8.25, dict(zoom=1.30, fy=0.50, fx=0.64, settle=1.04)),          # the member: "معايا مجموعتين بس"
        (9.30, dict(zoom=1.30, fy=0.40, fx=0.26, settle=1.04)),          # Coach Osama: "اتنين؟"
        (10.10, dict(zoom=1.22, fy=0.50, fx=0.64)),                      # "آه آه"
    ])
    ot = lambda x: s + (x - 1.90)
    R.cues += [cue(ot(4.05), "whoosh_out", -20), cue(ot(5.85), "thump", -17), cue(ot(8.25), "whip", -18), cue(ot(9.30), "thump", -17)]
    R.track(ot(6.0), 2.1, "2 MORE SETS", [{"t": 0, "x": 0.62, "y": 0.62}, {"t": 2.1, "x": 0.62, "y": 0.62}], side="left")
    R.title(ot(8.75), 1.25, ["2 SETS?"], top=0.6, size=150, motion="slam")
    R.shake(ot(8.75), 0.35)
    # lesson (one2): him on the machine; punch-ins on the key phrases, the skit as cutaways under his words
    L = R.talk("one2", 0.0, 9.55, shots=[
        (1.36, dict(zoom=1.0, tin={"type": "zoom", "frames": 5})),        # "ده ملك لكل اللي في الجيم"
        (2.52, dict(zoom=1.22, fy=0.56)),                                  # "مش احتكار ليك لوحدك"
        (4.10, dict(zoom=1.0)),                                            # "فلازم وقت الرست بتاعك"
        (5.88, dict(src="one3", cin=4.92, zoom=1.15, fy=0.48, fx=0.45)),  # cutaway: "لو حد محتاج يبدّل معاك عالماشين" -> him asking
        (6.82, dict(zoom=1.22, fy=0.56, tin={"type": "whip", "dir": "right"})),  # "بدّل معاه"
        (9.55, dict(zoom=1.0)),                                            # "عشان الموقف ده أصلاً ممكن يحصل معاك، وشكراً"
    ])
    lt = lambda x: L + x
    R.icons(lt(0.15), 1.25, [{"icon": "Users", "label": "FOR EVERYONE"}], top=0.58)
    R.icons(lt(1.40), 1.10, [{"icon": "User", "label": "NOT YOURS ALONE", "mark": "x"}], top=0.62)
    R.icons(lt(2.60), 1.45, [{"icon": "Timer", "label": "REST TIME"}], top=0.58)
    R.icons(lt(5.90), 0.90, [{"icon": "Repeat", "label": "SWAP SETS", "mark": "check"}], top=0.62)
    R.cues += [cue(lt(1.36), "whip", -19), cue(lt(4.10), "whoosh_out", -20), cue(lt(5.88), "whip", -17), cue(lt(6.82), "thump", -18)]
    R.checklist(lt(6.95), 2.55, [(lt(7.05), "SHARE THE MACHINE"), (lt(7.6), "SWAP SETS IN YOUR REST"), (lt(8.15), "IT COULD BE YOU NEXT")], top=0.56)
    sec = [{"type": "intro", "until": 2.8 if ver == "A" else 2.9}, {"type": "build", "until": s, "stop": True},
           {"type": "drop", "until": L}, {"type": "groove", "until": R.t}]
    return R.build(["احتكار", "يبدّل", "بدّل", "الرست", "اتنين؟"], sec, 1)


# =====================================================================================================================
# VIDEO 2 — scrolling on the machine (two3 hook, two2 + two1 lesson)
# =====================================================================================================================
def v2(ver):
    R = Reel(f"2026-12-16_etq2{ver}")
    if ver == "A":
        R.talk("two3", 0.20, 3.62, zoom=[1.0, 1.10], fy=0.45)
        R.track(1.2, 2.2, "PHONE MODE: ON", [{"t": 0, "x": 0.62, "y": 0.70}, {"t": 2.2, "x": 0.62, "y": 0.70}], side="left")
        R.foul("two3", 2.40, 1.05, zoom=1.5, fy=0.62, fx=0.62, eyebrow="SCROLLING ON THE MACHINE")
        R.sting(2)
    else:
        R.pic("two3", 1.00, 2.20, speed=0.42, zoom=1.45, fy=0.62, fx=0.62)
        R.cues += [cue(0.0, "rewind", -15, dur=0.5), cue(0.02, "impact", -16), cue(0.0, "swell", -20)]
        R.badge(0.10, 2.70, "▶", "REPLAY", sub="GYM FLOOR CAM", top=0.16, side="left")
        R.track(0.45, 2.15, "SCROLL TIME", [{"t": 0, "x": 0.62, "y": 0.70}, {"t": 2.15, "x": 0.62, "y": 0.70}], side="left")
        R.title(1.25, 1.40, ["SET OR", "SCROLL?"], top=0.40, size=150, motion="smooth")
        R.pulse(1.25)
        R.cues.append(cue(R.t, "rewind", -14))
        R.sting(2)
        R.talk("two3", 0.20, 3.62, zoom=[1.0, 1.10], fy=0.45)
    # lesson part 1 (two2): no scrolling on the machine; someone else may want it but be too shy to ask
    L = R.talk("two2", 0.0, 8.95, shots=[
        (1.40, dict(zoom=1.0, tin={"type": "zoom", "frames": 5})),          # "ما ينفعش وقت الراحة بتاعك"
        (2.80, dict(src="two3", cin=1.4, zoom=1.5, fy=0.64, fx=0.60)),      # cutaway: "يبقى انت قاعد بتسكرول بالتليفون"
        (5.20, dict(zoom=1.2, fy=0.40, tin={"type": "whip", "dir": "left"})),  # "ممكن يبقى فيه حد تاني عايز يلعب معاك عالجهاز"
        (7.90, dict(src="two3", cin=0.4, zoom=1.25, fy=0.42, fx=0.30)),     # cutaway: Coach Osama waiting, "مكسوف ..."
        (8.95, dict(zoom=1.0)),                                              # "أو أياً كان السبب"
    ])
    lt = lambda x: L + x
    R.icons(lt(0.10), 1.25, [{"icon": "Timer", "label": "YOUR REST"}], top=0.52)
    R.track(lt(1.50), 1.25, "SCROLLING...", [{"t": 0, "x": 0.55, "y": 0.66}, {"t": 1.25, "x": 0.55, "y": 0.66}], side="left")
    R.icons(lt(2.90), 2.20, [{"icon": "UserRound", "label": "SOMEONE'S WAITING"}], top=0.55)
    R.title(lt(5.35), 2.45, ["TOO SHY", "TO ASK"], top=0.56, size=120, motion="smooth")
    R.cues += [cue(lt(1.40), "whip", -18), cue(lt(2.80), "whip", -19), cue(lt(5.20), "thump", -18), cue(lt(7.90), "whoosh_out", -20)]
    # lesson part 2 (two1): be aware of the people around you, it could be you, we all help each other
    L2 = R.talk("two1", 0.0, 10.05, shots=[
        (1.62, dict(zoom=1.0, tin={"type": "whip", "dir": "right"})),      # "عارف إن ده ممكن يبقى وقت الرست بتاعك"
        (3.90, dict(zoom=1.22, fy=0.40)),                                    # "بس لازم تبقى واخد بالك من اللي حواليك"
        (6.20, dict(src="two3", cin=0.9, zoom=1.15, fy=0.45, fx=0.45)),     # cutaway: "يمكن حد عايز يبدّل معاك وانت مضايق"
        (8.05, dict(zoom=1.0, tin={"type": "zoom", "frames": 5})),          # "والموقف ده ممكن يحصل معاك انت"
        (10.05, dict(zoom=1.22, fy=0.40)),                                   # "فلازم كلنا نساعد بعض"
    ])
    l2 = lambda x: L2 + x
    R.icons(l2(1.75), 2.0, [{"icon": "Eye", "label": "LOOK AROUND"}], top=0.55)
    R.cues += [cue(l2(1.62), "thump", -18), cue(l2(3.90), "whip", -18), cue(l2(6.20), "whoosh_in", -17), cue(l2(8.05), "thump", -17)]
    R.title(l2(8.10), 1.85, ["WE ALL", "HELP EACH OTHER"], top=0.55, size=110, motion="smooth", accent_last=True)
    R.checklist(l2(6.30), 1.7, [(l2(6.40), "PHONE DOWN IN YOUR REST"), (l2(6.95), "LET OTHERS SWAP IN")], top=0.58)
    sec = [{"type": "intro", "until": L - STING_DUR}, {"type": "build", "until": L, "stop": True},
           {"type": "drop", "until": L2}, {"type": "groove", "until": R.t}]
    return R.build(["بتسكرول", "مكسوف", "واخد", "بالك", "نساعد"], sec, 2)


# =====================================================================================================================
# VIDEO 3 — re-rack your weights (three2 action + hook, three1 lesson)
# =====================================================================================================================
def v3(ver):
    R = Reel(f"2026-12-16_etq3{ver}")
    if ver == "A":
        # A: his hook line first (the dumbbells he just left lie on the floor behind him), then the FOUL replay
        R.talk("three2", 12.10, 15.75, zoom=[1.0, 1.08], fy=0.35)
        R.cues += [cue(R.t - 0.05, "swell", -19)]
        t0 = R.pic("three2", 10.10, 10.95, speed=0.35, zoom=1.12, fy=0.55, fx=0.50, tin={"type": "flash"})
        R.cues += [cue(t0, "rewind", -16, dur=0.4), cue(t0 + 1.25, "clank", -9), cue(t0 + 1.25, "thump", -12)]
        R.shake(t0 + 1.25, 0.5)
        R.foul("three2", 11.20, 1.05, zoom=1.0, fy=0.5, fx=0.5, eyebrow="WEIGHTS LEFT ON THE FLOOR")
        R.sting(3)
    else:
        # B: the whole set as a fast time-lapse, the drop in real slow motion, the question, then the hook line
        R.pic("three2", 1.80, 9.90, speed=3.0, zoom=1.0)
        R.badge(0.10, 2.6, "▶", "REPLAY", sub="GYM FLOOR CAM", top=0.70, side="left")   # no speech here: low, never above his head
        R.cues += [cue(0.0, "rewind", -15, dur=0.5), cue(0.05, "impact", -17)] + [cue(0.35 + 0.42 * k, "key", -22) for k in range(5)]
        t0 = R.pic("three2", 9.90, 11.0, speed=0.35, zoom=1.12, fy=0.55, fx=0.50, tin={"type": "zoom", "frames": 4})
        R.cues += [cue(t0, "swell", -18), cue(t0 + 1.43, "clank", -9), cue(t0 + 1.43, "thump", -12)]
        R.shake(t0 + 1.43, 0.5)
        t1 = R.pic("three2", 11.30, 11.30, freeze=1.4, zoom=1.0)
        R.cues += [cue(t1, "shutter", -14)]
        R.title(t1 + 0.05, 1.35, ["WHO'S PUTTING", "THESE BACK?"], top=0.58, size=110, motion="smooth")
        R.track(t1 + 0.1, 1.3, "LEFT HERE", [{"t": 0, "x": 0.47, "y": 0.90}, {"t": 1.3, "x": 0.47, "y": 0.90}], side="right")
        R.cues.append(cue(R.t, "rewind", -14))
        R.sting(3)
        R.talk("three2", 12.10, 15.75, zoom=[1.0, 1.08], fy=0.35)
    # lesson (three1): re-rack after your set; tidy floor; someone could trip; it's not anyone's job to clean after you
    L = R.talk("three1", 0.0, 22.70, shots=[
        (2.55, dict(zoom=1.0, tin={"type": "zoom", "frames": 5})),           # "يستحسن بعد ما تخلّص تمرينتك ترجّع الوزن مكانه"
        (5.15, dict(zoom=1.22, fy=0.58)),                                      # "عشان انت نفسك لما تيجي تمرّن التمرينة اللي بعدها"
        (7.05, dict(zoom=1.0)),                                                # "تلاقي الأوزان مترتبة في مكانها"
        # (Coach Osama 2026-12-16: no floor cutaways here, his face stays in frame; the drop is shown once, in the opening)
        (9.80, dict(zoom=1.32, fy=0.42, tin={"type": "whip", "dir": "left"})),  # "أوزان كتير على الأرض"
        (11.50, dict(zoom=1.0)),                                               # "عينك مش هتبقى مرتاحة في المكان"
        (15.20, dict(zoom=1.22, fy=0.58, settle=1.04)),                        # "أي حد معدّي يخبط في الوزن يقع"
        (17.60, dict(zoom=1.0, tin={"type": "whip", "dir": "right"})),        # "وغير كل ده مش دور أي حد في الجيم"
        (19.95, dict(zoom=1.22, fy=0.58)),                                     # "إن هو يرجّع الوزن مكان حد مكانه"
        (22.70, dict(zoom=1.0)),                                               # "فياريت كده، وشكراً"
    ])
    lt = lambda x: L + x
    R.icons(lt(0.40), 2.0, [{"icon": "Dumbbell", "label": "BACK ON THE RACK", "mark": "check"}], top=0.60)
    R.icons(lt(5.30), 1.65, [{"icon": "LayoutGrid", "label": "READY FOR YOUR NEXT EXERCISE"}], top=0.60)
    R.icons(lt(7.20), 2.4, [{"icon": "Dumbbell", "label": "WEIGHTS ON THE FLOOR", "mark": "x"}], top=0.62)
    R.icons(lt(11.6), 0.95, [{"icon": "TriangleAlert", "label": "TRIP HAZARD"}], top=0.60)
    R.title(lt(12.70), 2.4, ["SOMEONE", "COULD TRIP"], top=0.58, size=120, motion="slam")
    R.shake(lt(14.70), 0.45)
    R.cues += [cue(lt(14.70), "clank", -13)]
    R.title(lt(17.70), 2.2, ["NOT ANYONE", "ELSE'S JOB"], top=0.60, size=110, motion="smooth", accent_last=True)
    R.cues += [cue(lt(2.55), "whip", -19), cue(lt(5.15), "thump", -18), cue(lt(7.05), "whoosh_out", -20), cue(lt(9.80), "thump", -17),
               cue(lt(11.5), "whip", -18), cue(lt(15.2), "whoosh_out", -19), cue(lt(17.6), "thump", -17), cue(lt(19.95), "whip", -19)]
    R.checklist(lt(20.10), 2.55, [(lt(20.2), "RE-RACK YOUR WEIGHTS"), (lt(20.8), "KEEP THE FLOOR CLEAR"), (lt(21.4), "RESPECT THE GYM")], top=0.58)
    sec = [{"type": "intro", "until": L - STING_DUR - 3.6}, {"type": "build", "until": L, "stop": True},
           {"type": "drop", "until": L + 9.8}, {"type": "groove", "until": R.t}]
    return R.build(["ترجّع", "الوزن", "الأرض،", "يخبط", "دور"], sec, 3)


def stings():
    for r, (n, title) in RULES.items():
        out = P / f"work/sting{r}.mp4"
        if out.exists():
            continue
        q = f"rule={n}&title={title.replace(' ', '%20')}"
        subprocess.run(["node", str(ROOT / "tools/seek_render.js"), str(ROOT / "motion/pieces/etiquette_rule/piece.html"), str(out),
                        "--dur", str(STING_DUR), "--fps", "30", "--sub", "4", "--crf", "12", "--query", q], check=True, env={**__import__("os").environ, "NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()})


if __name__ == "__main__":
    stings()
    want = sys.argv[1:] or ["1A", "1B", "2A", "2B", "3A", "3B"]
    for w in want:
        {"1": v1, "2": v2, "3": v3}[w[0]](w[1])
