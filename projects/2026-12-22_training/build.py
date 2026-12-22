"""OSM "Gym Floor Etiquette" series, episodes 04 + 05 (Coach Osama 2026-12-22, Drive folder 1pywwzpZhp6SmqZmAxup_AzkWY0W75fQp).

    projects/2026-12-22_etq4   RULE 04 · DON'T SLAM THE STACK  (IMG_6558 offence + hook, IMG_6581 lesson)
    projects/2026-12-22_etq5   RULE 05 · WIPE DOWN YOUR BENCH  (IMG_6562 offence + hook, IMG_6565 lesson)

The SAME series system as episodes 01-03 (projects/2026-12-16_etiquette/build.py, blueprint.md), one edit per episode that
joins the two approved openings: INSTANT REPLAY cold open on the offence in real 120 fps slow motion -> referee FOUL
freeze (shutter + whistle + slam) -> rewind into the RULE sting -> his hook line -> lesson (voice continuous, punch-ins on
phrase boundaries, icon tiles, titles, step badges, checklist) -> OSM end card. Real camera colours (NATIVE: HLG -> BT.709
only), captions = his exact words (ref/*.txt aligned onto Whisper times in work/words/*.json).

    .venv/bin/python -I projects/2026-12-22_training/build.py [4 5]
"""
import json, math, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, end_card, end_card_sfx, make_music, write_edit, END_DUR  # noqa: E402

FPS = 30
snap = lambda t: round(round(t * FPS) / FPS, 4)
js = lambda x: int(math.floor(x + 0.5))
SRC = {"hook4": "source/IMG_6558.mov", "lesson4": "source/IMG_6581.MOV", "hook5": "source/IMG_6562.MOV", "lesson5": "source/IMG_6565.MOV"}
WORDS = {k: json.loads((P / f"work/words/{k}.json").read_text())["segments"][0]["words"] for k in SRC}
RULES = {4: ("04", "DON'T SLAM|THE STACK"), 5: ("05", "WIPE DOWN|YOUR BENCH")}
STING_DUR = 1.8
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
        media = {k: f"../2026-12-22_training/{v}" for k, v in SRC.items()}
        for r in RULES:
            media[f"sting{r}"] = f"../2026-12-22_training/work/sting{r}.mp4"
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
# EPISODE 04 — don't slam the stack
# =====================================================================================================================
def ep4():
    R = Reel("2026-12-22_etq4")
    # cold open: the member's last curl at speed, then REAL slow motion (120 fps) as he lets go and the handle flies up
    R.pic("hook4", 1.10, 1.62, zoom=1.12, fy=0.30, fx=0.55)
    R.cues += [cue(0.0, "rewind", -15, dur=0.5), cue(0.02, "impact", -17), cue(0.0, "swell", -21)]
    R.badge(0.10, 2.25, "▶", "REPLAY", sub="GYM FLOOR CAM", top=0.70, side="left")
    t0 = R.pic("hook4", 1.62, 2.02, speed=0.3, zoom=1.30, fy=0.20, fx=0.58)      # release -> the bar flies -> the stack hits
    R.cues += [cue(t0, "whoosh_in", -18), cue(t0 + 0.15, "swell", -19)]
    hit = t0 + (1.98 - 1.62) / 0.3
    R.cues += [cue(hit, "stack", -7), cue(hit, "thump", -12)]
    R.shake(hit, 0.6)
    R.title(t0 + 0.2, hit - t0 - 0.2, ["LAST", "REP?"], top=0.46, size=150, motion="smooth")
    R.foul("hook4", 2.02, 1.05, zoom=1.12, fy=0.30, fx=0.55, eyebrow="SLAMMING THE STACK")
    R.cues.append(cue(R.t, "rewind", -14))
    R.sting(4)
    # his hook line: he walks in as the member walks away
    R.talk("hook4", 4.55, 8.20, zoom=[1.0, 1.08], fy=0.40)
    # lesson (IMG_6581)
    L = R.talk("lesson4", 0.0, 22.76, shots=[
        (3.64, dict(zoom=1.12, fy=0.36, tin={"type": "zoom", "frames": 5})),              # "أنا معاك إن دي آخر عدّة ليك وانت واصل للفشل العضلي"
        (6.18, dict(zoom=1.35, fy=0.33, tin={"type": "whip", "dir": "left"})),  # "بس يستحسن لما تيجي ترجّع الجهاز"
        (8.26, dict(zoom=1.22, fy=0.34, settle=1.04)),                           # "أهو" + he lowers it slowly and silently
        (10.40, dict(zoom=1.12, fy=0.36)),                                                  # "معلش تعالى على نفسك ورجّعه للآخر"
        (11.24, dict(zoom=1.38, fy=0.33, settle=1.05)),                          # "لسببين"
        (14.20, dict(zoom=1.12, fy=0.36, tin={"type": "whip", "dir": "right"})),          # "السبب الأول غلط على الجهاز والجهاز هيبوظ"
        (17.54, dict(zoom=1.35, fy=0.33)),                                        # "بعد كده هنعمله صيانة ... هياخد وقت"
        (20.26, dict(zoom=1.12, fy=0.36, tin={"type": "zoom", "frames": 4})),             # "ثانياً انت بتعمل دوشة وإزعاج للي حواليك"
        (22.76, dict(zoom=1.3, fy=0.33)),                                        # "فياريت نعمل كده، وشكراً"
    ])
    lt = lambda x: L + x
    R.icons(lt(0.95), 1.25, [{"icon": "Flame", "label": "LAST REP"}], top=0.58)
    R.icons(lt(2.35), 1.25, [{"icon": "BatteryLow", "label": "MUSCLE FAILURE"}], top=0.58)
    R.badge(lt(6.30), 1.95, "▼", "SLOW & QUIET", sub="ALL THE WAY DOWN", top=0.66, side="left")
    R.cues += [cue(lt(6.5 + 0.45 * k), "key", -24) for k in range(4)]
    R.title(lt(10.42), 0.80, ["2 REASONS"], top=0.58, size=140, motion="slam")
    R.shake(lt(10.42), 0.3)
    R.icons(lt(11.35), 2.75, [{"icon": "Wrench", "label": "IT BREAKS THE MACHINE", "mark": "x"}], top=0.58)
    R.icons(lt(14.30), 3.1, [{"icon": "Clock", "label": "MAINTENANCE = WAITING"}], top=0.58)
    R.icons(lt(17.64), 2.5, [{"icon": "Volume2", "label": "NOISE FOR EVERYONE", "mark": "x"}], top=0.58)
    R.cues += [cue(lt(18.86), "stack", -16)]                                      # under "دوشة"
    R.shake(lt(18.86), 0.25)
    R.cues += [cue(lt(3.64), "whip", -18), cue(lt(6.18), "thump", -18), cue(lt(8.26), "whoosh_out", -20), cue(lt(10.40), "thump", -17),
               cue(lt(11.24), "whip", -19), cue(lt(14.20), "whip", -18), cue(lt(17.54), "whoosh_in", -18), cue(lt(20.26), "thump", -18)]
    R.checklist(lt(20.30), 2.40, [(lt(20.40), "CONTROL THE RETURN"), (lt(20.95), "PROTECT THE MACHINE"), (lt(21.50), "KEEP IT QUIET")], top=0.56)
    sec = [{"type": "intro", "until": L - STING_DUR - 3.65}, {"type": "build", "until": L, "stop": True},
           {"type": "drop", "until": L + 10.4}, {"type": "groove", "until": R.t}]
    return R.build(["الفشل", "ترجّع", "للآخر،", "هيبوظ،", "صيانة،", "دوشة"], sec, 4)


# =====================================================================================================================
# EPISODE 05 — wipe down your bench
# =====================================================================================================================
def ep5():
    R = Reel("2026-12-22_etq5")
    # cold open: the sweat-soaked pad in real slow motion, slow push, the question
    t0 = R.pic("hook5", 0.0, 0.62, speed=0.4, zoom=[1.05, 1.18], fy=0.55, fx=0.45)
    R.cues += [cue(0.0, "rewind", -15, dur=0.5), cue(0.02, "impact", -17), cue(0.0, "swell", -21)]
    R.badge(0.10, 1.45, "▶", "REPLAY", sub="GYM FLOOR CAM", top=0.16, side="left")   # no face in this shot
    R.track(0.30, 1.25, "SWEAT", [{"t": 0, "x": 0.52, "y": 0.56}, {"t": 1.25, "x": 0.52, "y": 0.56}], side="right")
    R.title(0.55, 1.0, ["WHO LEFT", "THIS?"], top=0.66, size=140, motion="smooth")
    R.pulse(0.55)
    R.foul("hook5", 0.30, 1.05, zoom=1.12, fy=0.55, fx=0.45, eyebrow="SWEATY BENCH, NOT WIPED")
    R.cues.append(cue(R.t, "rewind", -14))
    R.sting(5)
    # his hook line (he wipes the sweat from his neck first)
    R.talk("hook5", 1.00, 5.75, zoom=[1.0, 1.06], fy=0.40)
    # lesson (IMG_6565): he is on the left of the frame, the bench in the middle
    L = R.talk("lesson5", 0.0, 24.40, shots=[
        (2.86, dict(zoom=1.15, fx=0.18, fy=0.38, tin={"type": "zoom", "frames": 5})),                    # "انت بعد ما خلّصت تمرينتك لقيت المنظر ده؟"
        (4.90, dict(zoom=1.35, fy=0.32, fx=0.2, settle=1.04)),                         # "يعني، تمام؟"
        (8.68, dict(zoom=1.15, fx=0.18, fy=0.38, tin={"type": "whip", "dir": "left"})),                  # "وفي حد هيلعب بعدك؟ فانت قوله بعد إذنك استنى ثانية"
        (13.40, dict(zoom=1.2, fy=0.40, fx=0.30)),                                     # "هنجيب الشيء الجميل ده والمناديل، مفيش أسهل من كده"
        (14.50, dict(zoom=1.22, fy=0.42, fx=0.42, tin={"type": "zoom", "frames": 4})),  # "هنرش": the spray
        (16.90, dict(zoom=1.12, fy=0.46, fx=0.40)),                                     # he wipes the pad
        (20.46, dict(zoom=1.15, fx=0.18, fy=0.38, tin={"type": "whip", "dir": "right"})),                # "نمسح مكاننا، بعد كده نقول للي هيتمرن معانا"
        (21.84, dict(zoom=1.35, fy=0.32, fx=0.2, settle=1.05)),                       # "اتفضل"
        (24.40, dict(zoom=1.15, fx=0.18, fy=0.38)),                                                         # "موضوع سهل وبسيط جداً، وشكراً"
    ])
    lt = lambda x: L + x
    R.icons(lt(0.70), 2.0, [{"icon": "Droplets", "label": "SWEAT ON THE PAD", "mark": "x"}], top=0.60)
    R.icons(lt(4.95), 1.5, [{"icon": "UserRound", "label": "SOMEONE'S NEXT"}], top=0.60)
    R.title(lt(6.60), 1.95, ["ONE", "SECOND"], top=0.60, size=130, motion="smooth")
    R.track(lt(9.30), 1.6, "SPRAY", [{"t": 0, "x": 0.30, "y": 0.47}, {"t": 1.6, "x": 0.30, "y": 0.47}], side="right")
    R.track(lt(10.40), 1.2, "TISSUES", [{"t": 0, "x": 0.52, "y": 0.47}, {"t": 1.2, "x": 0.52, "y": 0.47}], side="right")
    R.icons(lt(11.70), 1.55, [{"icon": "Sparkles", "label": "THAT EASY"}], top=0.60)
    R.badge(lt(13.50), 1.10, "01", "SPRAY", top=0.66, side="right")
    R.badge(lt(14.70), 2.10, "02", "WIPE", top=0.66, side="right")
    R.cues += [cue(lt(13.45), "spray", -12, bursts=2), cue(lt(14.85), "wipe", -15), cue(lt(15.45), "wipe", -16),
               cue(lt(16.05), "wipe", -15), cue(lt(16.65), "wipe", -17)]
    R.title(lt(20.50), 1.30, ["ALL YOURS."], top=0.60, size=150, motion="slam", accent_last=True)
    R.shake(lt(20.50), 0.3)
    R.cues += [cue(lt(2.86), "whip", -18), cue(lt(4.90), "thump", -18), cue(lt(8.68), "whip", -19), cue(lt(13.40), "whoosh_out", -20),
               cue(lt(14.50), "thump", -17), cue(lt(16.90), "whoosh_out", -20), cue(lt(20.46), "whip", -18), cue(lt(21.84), "thump", -18)]
    R.checklist(lt(21.90), 2.40, [(lt(22.00), "SPRAY IT"), (lt(22.55), "WIPE IT"), (lt(23.10), "HAND IT OVER CLEAN")], top=0.56)
    sec = [{"type": "intro", "until": L - STING_DUR - 4.85}, {"type": "build", "until": L, "stop": True},
           {"type": "drop", "until": L + 13.4}, {"type": "groove", "until": R.t}]
    return R.build(["المنظر", "استنى", "والمناديل،", "هنرش،", "نمسح", "اتفضل."], sec, 5)


if __name__ == "__main__":
    want = sys.argv[1:] or ["4", "5"]
    for w in want:
        {"4": ep4, "5": ep5}[w]()
