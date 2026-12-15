"""v2 of the two presenter Reels (Coach Osama 2026-12-15), each in TWO hook versions for Instagram Trial Reels:

    projects/2026-12-15_program_hookA   projects/2026-12-15_program_hookB     (b.mov: "new program every month?")
    projects/2026-12-15_ifit_hookA      projects/2026-12-15_ifit_hookB        (a.mov: protein powder vs food + iFIT, code OSAMA10)

One edit per concept. Hook A = the video opens on his own opening question (face first) with a one-line hook title in the
band between his chin and the captions. Hook B = a ~2.4 s cold open of his own boldest line (cut from the same take, his
exact words), a whoosh + thump, then the IDENTICAL main edit. So both versions of a concept share every cut, caption,
title, SFX and the music after the hook.

Changes from v1 he asked for:
  * v3 (his follow-up: "my picture covers the video behind me, make me a bit smaller, background clear and visible"):
    work/<r>_comp3.mp4 = him at 86 % hung from the top with soft bottom/side edges over the CLEAR background (no blur,
    pipeline.comp3); clips alternate zoom 1.0 / 1.05, focusY from his measured hair line + chin (work/headpos.json) so his
    head is never cut and his chin stays above the captions; hook titles sit just under his measured chin.
    (v2 had him zoomed 1.2-1.26 over a blurred background: comp2.)
  * iFIT section rebuilt: his words "ادخل على iFit، هتلاقي كل اللي انت محتاجه" over the LIVE iFIT site (piece/ifit_montage.html:
    hero, shop by category, whey tiles; no prices) + his iFIT products photo; "وما تنساش" over his iFIT unboxing, "تستعمل"
    over his own training clip, back to him on "Promo Code", OSAMA10 code card, end card "CODE OSAMA10".
His voice is one continuous track per version (voiceTrack) cut from the original take; captions = his exact words.

    .venv/bin/python -I projects/2026-12-15_presenter/edits2.py
    .venv/bin/python tools/render_edit.py projects/2026-12-15_<concept>_hook<A|B>
"""
import json, shutil, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, end_card, end_card_sfx, make_music, write_edit, END_DUR  # noqa: E402
sys.path.insert(0, str(P))
from pipeline import SEGMENTS, FG3_SCALE, FG3_TOP  # noqa: E402

FPS, H = 30, 1920
fr = lambda t: round(t * FPS) / FPS
HLG = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
       "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv")
HEAD = json.loads((P / "work/headpos.json").read_text())
HAIR_MARGIN = 45          # px kept above his hair (output)
CHIN_LIMIT = 0.795        # captions start at 0.815


def words(r):
    d = json.loads((P / f"work/{r}.aligned.json").read_text())
    return [w for s in d["segments"] for w in s["words"]]


def at(W, text, n=0):
    return [w["start"] for w in W if w["w"].rstrip(".,،؟?") == text][n]


def framing(r, s0, s1, z):
    """focusY for zoom z over source span s0-s1: as low as possible (chin up) while the hair keeps HAIR_MARGIN."""
    # his measured hair line / chin (source px) mapped into comp3, where he is scaled FG3_SCALE and hung at FG3_TOP
    v = [(q[0], FG3_TOP + FG3_SCALE * q[1], FG3_TOP + FG3_SCALE * q[2]) for q in HEAD[r]
         if q[1] is not None and s0 - 0.05 <= q[0] <= s1 + 0.05]
    hair = min(q[1] for q in v)
    ch = H / z
    y = max(0.0, min(H - ch, hair - HAIR_MARGIN / z))
    chin = max((q[2] - y) * z for q in v) / H
    return round((y + ch / 2) / H, 4), chin


def talk(r, s0, s1, z):
    """a clip of him (comp3), zoom lowered in 0.01 steps until his chin clears the captions"""
    while True:
        fy, chin = framing(r, s0, s1, z)
        if chin <= CHIN_LIMIT or z <= 1.0:
            break
        z = round(z - 0.01, 3)
    return {"kind": "talk", "s0": s0, "s1": s1, "zoom": z, "focusY": fy, "chin": round(chin, 3)}


def cut(media, s0, s1, src_in, **kw):
    return {"kind": "cut", "media": media, "s0": s0, "s1": s1, "src_in": src_in, **kw}


def title(a, b, lines, top, size, backdrop=False, eyebrow=None):
    o = {"type": "kineticTitle", "at": fr(a), "dur": round(fr(b) - fr(a), 3), "top": top, "motion": "smooth", "depth": True,
         "lines": [{"text": t, "size": size} for t in lines]}
    if backdrop:
        o["backdrop"] = True
    if eyebrow:
        o["eyebrow"] = eyebrow
    return o


def build(slug, r, spans, plan, overlays, cues, keywords, music_sections, extra_end=None, joins=()):
    """spans: voice spans [(s0, s1)] of the source take in output order; plan: one list of picture items (SOURCE time)
    per span, cut to that span. Overlays and cues come in output time (the caller maps main source time with ot())."""
    proj = ROOT / f"projects/{slug}"
    (proj / "work").mkdir(parents=True, exist_ok=True)
    (proj / ".gitignore").write_text("source/\nwork/\nrenders/\n")
    shutil.copy(P / f"ref_{r}.txt", proj / "captions_exact.txt")
    W = words(r)
    clips, out_words, t = [], [], 0.0
    media = {"comp": f"../2026-12-15_presenter/work/{r}_comp3.mp4",
             "montage": "../2026-12-15_presenter/work/ifit_montage.mp4",
             "unbox": "../2026-12-15_presenter/source/ifit/new_copy5F20.mov",
             "train": "../2026-12-15_presenter/source/ifit/ifit_7DD.mp4",
             "fg": f"../2026-12-15_presenter/work/{r}_fg.mp4"}          # cover frame only
    for (s0, s1), items in zip(spans, plan):
        for it in items:
            a, b = max(it["s0"], s0), min(it["s1"], s1)
            if b - a < 0.02:
                continue
            o0, o1 = fr(t + a - s0), fr(t + b - s0)
            if it["kind"] == "talk":
                clips.append({"src": "comp", "in": fr(a), "out": fr(a) + (o1 - o0), "zoom": it["zoom"], "focusY": it["focusY"],
                              "grade": "null", "volume": 0})
            else:
                c = {"src": it["media"], "in": fr(it["src_in"] + a - it["s0"]), "zoom": it.get("zoom", 1),
                     "focusY": it.get("focusY", 0.5), "grade": it.get("grade", "null"), "volume": 0}
                c["out"] = c["in"] + (o1 - o0)
                clips.append(c)
        for w in W:
            mid = (w["start"] + w["end"]) / 2
            if s0 <= mid < s1:
                out_words.append({**w, "start": round(w["start"] - s0 + t, 3), "end": round(w["end"] - s0 + t, 3)})
        t = fr(t + s1 - s0)
    T = t
    # the voice: the same spans cut from the original take, 8 ms fades only at the joins
    vo = proj / "work/voice.wav"
    parts = []
    for i, (s0, s1) in enumerate(spans):
        parts.append(f"[0:a]atrim={s0:.4f}:{s1:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,"
                     f"afade=t=out:st={s1 - s0 - 0.008:.4f}:d=0.008[p{i}]")
    fc = ";".join(parts) + ";" + "".join(f"[p{i}]" for i in range(len(spans))) + f"concat=n={len(spans)}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(P / f"source/{r}.mov"), "-filter_complex", fc, "-map", "[a]",
                    "-ar", "48000", "-ac", "2", str(vo)], check=True)
    (proj / "work/words.json").write_text(json.dumps({"segments": [{"words": out_words}]}, ensure_ascii=False))
    ec = end_card(T); ec.update(image="brand/end/osm-end-photo.jpg")
    if extra_end:
        ec.update(extra_end)
    ov = overlays + [ec]
    cues = cues + end_card_sfx(T)
    music = make_music(proj, {"bpm": 120, "key": "D", "mode": "minor", "style": "drive", "seed": 21, "duration": T + END_DUR,
                              "sections": music_sections + [{"type": "outro", "until": T + END_DUR}]}, gain_db=-15)
    write_edit(proj, {
        "title": slug, "fps": FPS, "width": 1080, "height": 1920, "media": media,
        "plates": {"grade": "null", "sharpen": "cas=strength=0.15"}, "clips": clips, "overlays": ov,
        "captions": {"wordsFile": "work/words.json", "outputTime": True, "style": "plate", "plateColor": "#56A0FB",
                     "keywordColor": "#FFFFFF", "karaoke": True, "maxWords": 3, "maxChars": 22, "keywords": keywords,
                     "zones": [{"at": 0, "dur": round(T + 0.01, 3), "top": 0.815}]},
        "voiceTrack": "work/voice.wav",
        "sfx": {"cues": sorted(cues, key=lambda c: c["at"])}, "music": music, "tail": END_DUR,
        "dialogueFx": "highpass=f=70,acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.5", "dialogueLufs": -16.0,
    })
    report = [(round(c["in"], 2), c["src"], c.get("zoom"), c.get("focusY")) for c in clips]
    print(slug, f"T={T:.2f}", report)
    return T


def bg_changes(r, s0, s1):
    return [u for u, *_ in SEGMENTS[r][:-1] if s0 < u < s1]


# ---------------------------------------------------------------- protein powder vs food + iFIT (a.mov)
def ifit(hook):
    r, W = "a", words("a")
    END = fr(27.10)
    plan = [talk(r, 0, 3.10, 1.0), talk(r, 3.10, 8.58, 1.0), talk(r, 8.58, 11.50, 1.05), talk(r, 11.50, 13.90, 1.05),
            talk(r, 13.90, 17.62, 1.0), talk(r, 17.62, 21.04, 1.05),
            cut("montage", 21.04, 23.40, 0.0),                                             # "ادخل على iFit، هتلاقي كل اللي انت محتاجه"
            cut("unbox", 23.40, 24.14, 9.6, zoom=1.35, focusY=0.56, grade=HLG),           # "وما تنساش": his iFIT order
            cut("train", 24.14, 24.70, 2.35, zoom=1.12, focusY=0.42, grade=HLG + ",eq=gamma=1.22:saturation=1.05"),          # "تستعمل": him training
            talk(r, 24.70, END, 1.05)]                                                     # "Promo Code OSAMA10 ..."
    TEASE = (11.48, 13.86)                                                                 # "الـWhey بروتين مش بديل سحري للأكل"
    plan = ([[talk(r, *TEASE, 1.0)]] if hook == "B" else []) + [plan]      # one picture list per voice span
    spans = ([TEASE] if hook == "B" else []) + [(0.0, END)]
    off = fr(TEASE[1] - TEASE[0]) if hook == "B" else 0.0
    ot = lambda s: fr(off + s)                       # main source time -> output time
    ov, cues = [], []
    if hook == "B":
        ov.append(title(0.05, off - 0.05, ["WHEY ISN'T MAGIC"], top=0.705, size=68))
        cues += [cue(0.05, "thump", -16), cue(off, "whoosh_in", -15), cue(off + 0.04, "thump", -15)]
    ov += [title(ot(0.10), ot(2.20), ["PROTEIN POWDER VS FOOD?"], top=0.68, size=76),
           title(ot(at(W, "بديل") - 0.1), ot(at(W, "بديل") + 1.35), ["NOT A MAGIC", "SUBSTITUTE"], top=0.36, size=104, backdrop=True),
           title(ot(at(W, "OSAMA10") - 0.12), ot(END), ["OSAMA10"], top=0.645, size=118, eyebrow="PROMO CODE")]
    cues += [cue(ot(0.10), "click", -18), cue(ot(8.58), "thump", -16), cue(ot(at(W, "احتياجك")), "click", -18),
             cue(ot(at(W, "بديل") - 0.1), "thump", -16), cue(ot(at(W, "بديل") + 1.35), "click", -18),
             cue(ot(21.04), "whoosh_in", -17), *[cue(ot(x), "click", -19) for x in (21.96, 22.48)],
             cue(ot(22.94), "whoosh_in", -19), cue(ot(23.40), "click", -18), cue(ot(24.14), "click", -18),
             cue(ot(24.70), "whoosh_in", -19), cue(ot(at(W, "OSAMA10") - 0.12), "slam", -13)]
    cues += [cue(ot(u), "whoosh_in", -23) for u in bg_changes(r, 0, 21.04)]
    sec = [{"type": "intro", "until": ot(3.10)}, {"type": "groove", "until": ot(19.66)},
           {"type": "build", "until": ot(23.40), "stop": True}, {"type": "drop", "until": ot(END)}]
    return build(f"2026-12-15_ifit_hook{hook}", r, spans, plan, ov, cues, ["البروتين.", "سحري", "iFit،", "OSAMA10", "احتياجك"],
                 sec, extra_end={"sub": "CODE OSAMA10"})


# ---------------------------------------------------------------- new program every month? (b.mov)
def program(hook):
    r, W = "b", words("b")
    END = fr(22.10)
    plan = [talk(r, 0, 2.92, 1.0), talk(r, 2.92, 4.82, 1.05), talk(r, 4.82, 9.20, 1.0), talk(r, 9.20, 12.70, 1.05),
            talk(r, 12.70, 17.08, 1.0), talk(r, 17.08, END, 1.05)]
    TEASE = (19.40, 21.85)                                                                 # "ما تغيرهاش لمجرد إنه عدى شهر وخلاص"
    plan = ([[talk(r, *TEASE, 1.0)]] if hook == "B" else []) + [plan]
    spans = ([TEASE] if hook == "B" else []) + [(0.0, END)]
    off = fr(TEASE[1] - TEASE[0]) if hook == "B" else 0.0
    ot = lambda s: fr(off + s)
    ov, cues = [], []
    if hook == "B":
        ov.append(title(0.05, off - 0.05, ["STOP CHANGING", "YOUR PROGRAM"], top=0.64, size=86))
        cues += [cue(0.05, "thump", -16), cue(off, "whoosh_in", -15), cue(off + 0.04, "thump", -15)]
    ov += [title(ot(0.10), ot(2.92), ["NEW PROGRAM EVERY MONTH?"], top=0.69, size=76),
           title(ot(9.20), ot(10.60), ["PROGRESS IN THE", "SAME EXERCISE"], top=0.36, size=92, backdrop=True),
           title(ot(at(W, "تغيرهاش") - 0.05), ot(END), ["PROGRESS", "NOT THE CALENDAR"], top=0.36, size=96, backdrop=True)]
    cues += [cue(ot(0.10), "click", -18), cue(ot(9.20), "thump", -15), cue(ot(10.60), "click", -18),
             cue(ot(at(W, "الأوزان")), "blip", -19), cue(ot(at(W, "العدات")), "blip", -19), cue(ot(at(W, "التكنيك")), "blip", -19),
             cue(ot(17.08), "thump", -15), cue(ot(at(W, "تغيرهاش") - 0.05), "slam", -14)]
    cues += [cue(ot(u), "whoosh_in", -23) for u in bg_changes(r, 0, END)]
    sec = [{"type": "intro", "until": ot(4.82)}, {"type": "groove", "until": ot(17.08)},
           {"type": "build", "until": ot(19.40), "stop": True}, {"type": "drop", "until": ot(END)}]
    return build(f"2026-12-15_program_hook{hook}", r, spans, plan, ov, cues, ["Plateau", "بتتطور", "الأوزان،", "العدات،", "شهر"], sec)


if __name__ == "__main__":
    for h in "AB":
        program(h); ifit(h)
