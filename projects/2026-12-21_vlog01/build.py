"""OSM VLOG 01 (Coach Osama 2026-12-21): a day between training and work, two weeks before the AlphaX competition.
Master template for the series: projects/_vlog (vlog.py + overlay.html), docs/VLOG_SERIES_TEMPLATE.md.

Source: source/main.mov (Drive "Flog 1", iPhone HLG 1080x1920 30 fps, 75.5 s, sha256 in sha256.txt). It is his own
assembly with a music bed under it, so his voice is separated (tools/separate.py -> work/sep/main.vocals.wav) and gated
to his speech for the 8-bit studio render. v2 (his correction): the DELIVERY uses his original sound (voice + his music,
unchanged) and his original HLG picture; no OSM music.

COMPETITION RULE (his brief): the competition in two weeks is AlphaX, NOT HYROX. On screen it is only ever "ALPHAX".
"HYROX" appears only where he names his HYROX training session (plan row, chapter, his own words in the captions).

    .venv/bin/python -I projects/2026-12-21_vlog01/build.py edit      # edit.json, work/voice.wav, work/music, work/overlay.json
    .venv/bin/python tools/render_edit.py projects/2026-12-21_vlog01 [--preview]
    .venv/bin/python -I projects/2026-12-21_vlog01/build.py stills    # overlay review stills
    .venv/bin/python -I projects/2026-12-21_vlog01/build.py overlay   # work/ov graphics layer
    .venv/bin/python -I projects/2026-12-21_vlog01/build.py original  # DELIVERY (v2): renders/vlog01_v2.mp4 = his HLG picture +
                                                                      # his original audio + graphics + SFX (render_edit output
                                                                      # is only used for its end-card frames)
"""
import json
import subprocess
import sys
from pathlib import Path

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parents[1] / "projects/_vlog"))
import vlog as V  # noqa: E402

SRC = P / "source/main.mov"
EP = "01"

# (in, out, options): source seconds. Pauses and repeated/empty moments removed; silent stretches ramped.
CLIPS = [
    ("hook", 0.000, 1.700, {}),                                  # "متبقي أسبوعين على البطولة" (the hook line, first frame)
    ("car", 2.200, 8.967, {}),                                   # sting over "النهارده أخدكم في Vlog سريع", then the plan
    ("drive", 9.000, 13.400, {"speed": 2.5}),                    # silent drive, ramped
    ("arrive", 13.900, 22.167, {"zoom": [1.0, 1.05], "chapter": ("MORNING",)}),
    ("upper", 22.167, 24.367, {"chapter": ("SESSION 1 · UPPER",)}),
    ("reps", 24.367, 29.000, {"speed": 2.0}),                    # silent reps, ramped
    ("upper2", 29.000, 36.967, {}),
    ("evening", 36.967, 40.950, {"chapter": ("EVENING",)}),
    ("punch", 41.550, 44.467, {"zoom": 1.15, "focusY": 0.42}),   # pause cut, punch-in on "مش أي Option"
    ("drink", 44.467, 50.533, {}),
    ("warmup", 50.533, 57.733, {"chapter": ("SESSION 2 · HYROX",)}),
    ("run", 57.733, 60.400, {}),
    ("burpee", 61.900, 63.900, {"drop": True}),                  # music drop on this cut (4 beats long)
    ("row", 64.033, 66.933, {}),
    ("night", 66.933, 72.400, {"chapter": ("END OF DAY",)}),
    ("night2", 72.400, 75.500, {"zoom": 1.12, "focusY": 0.42}),  # punch-in for the sign-off
]
SPANS = [(0.0, 1.62), (2.2, 8.80), (13.9, 24.30), (29.15, 40.92), (41.55, 58.85), (66.30, 75.45)]   # his speech (source s)

# caption phrases (source start, text): his exact words, Egyptian Arabic as spoken, English terms in Latin.
# Checked against Whisper medium + large-v3 (full file, vocals stem, per-segment, Arabic and English decodes).
CAPS = [
    (0.00, "متبقي أسبوعين"), (0.88, "على البطولة"),
    (2.26, "النهارده أخدكم"), (2.90, "في Vlog سريع"), (3.68, "ما بين التمرين"), (4.60, "والشغل"),
    (5.06, "النهارده عندنا"), (5.48, "تمرينتين"), (6.30, "تمرين Upper"), (7.14, "وتمرين بالليل"), (8.20, "HYROX"),
    (13.92, "وهنا وصلت الجيم"), (15.00, "قدامنا يوم طويل"), (16.14, "يلا بينا"),
    (16.88, "وده أهم جزء"), (18.04, "بالنسبة لي في اليوم"), (18.98, "Morning Coffee"), (19.86, "ده أهم حاجة"),
    (21.06, "لازم تحصل فيه"), (22.12, "وبعد كده"), (22.66, "بدأت أول تمرين"), (23.50, "إيه؟ Upper"),
    (29.15, "وأوزاني بدأت تقل"), (30.40, "الفترة اللي فاتت"), (31.20, "عشان بدأت أهتم"), (31.90, "أكتر بالـHYROX"),
    (32.62, "على حساب الجيم"), (34.70, "بس بدأت أرجّع"), (35.70, "أوزاني واحدة واحدة"), (36.50, "من تاني"),
    (36.80, "وطبعا آخر اليوم"), (38.00, "بعد شغل طويل"), (39.30, "ومرّنت الصبح Upper"),
    (41.58, "عندي تمرين HYROX"), (42.92, "مش أي Option"), (43.72, "إن احنا نهزر"),
    (44.68, "واستخدمت Amino Energy"), (45.96, "اللي فيه Electrolytes"), (46.72, "تقدر تطلبه من iFit"),
    (47.88, "وتستعمل Promo Code"), (48.86, "OSAMA10"), (49.40, "هتاخد خصم إضافي"),
    (50.76, "وبعد كده دخلت"), (51.56, "في الـWarm up"), (52.18, "لازم تسخّن جسمك"), (53.12, "كويس أوي"),
    (53.64, "طبعا كنت حاسس"), (54.36, "إن أنا تعبان"), (55.02, "الأول شوية"), (55.70, "بس بدأت أدخل"),
    (56.54, "في المود"), (56.86, "واحدة واحدة"), (57.66, "وبعد كده"), (58.10, "بدأت التمرين"),
    (66.40, "الحمد لله"), (67.85, "اليوم خلص"), (68.35, "زي ما أنا عايز بالظبط"),
    (69.99, "خلصت تمرين الـUpper"), (71.00, "والـHYROX"), (72.43, "مستني رأيكم"), (73.25, "في الـVlog ده"),
    (74.19, "واستنوا الـVlogs"), (75.01, "اللي جاية"),
]
CAP_END = {8.20: 8.85, 23.50: 24.35, 32.62: 34.10, 36.50: 36.85, 40.0: 40.92, 43.72: 44.68, 58.10: 58.90, 75.01: 75.45}

PLAN = {"eyebrow": "TODAY · 2 SESSIONS", "rows": [(6.30, "01", "UPPER", ""), (8.20, "02", "HYROX", "NIGHT")]}
HOOK = {"eyebrow": "ALPHAX COMPETITION", "title": "*2 WEEKS* OUT"}      # AlphaX, never HYROX
NEXT = {"at": 74.19, "eyebrow": "COMING SOON", "title": "VLOG *02*"}


def timeline():
    tl = V.Timeline()
    for name, a, b, o in CLIPS:
        c = {k: v for k, v in o.items() if k in ("speed", "zoom", "focusY", "focusX")}
        tl.add("main", a, b, **c)
    return tl


def out_t(tl, t):
    """source -> output seconds, for times inside 1x clips (captions / spoken cues)"""
    try:
        return tl.out(t)
    except ValueError:
        for (name, a, b, o), s in zip(CLIPS, tl.starts):  # in a cut-out pause: snap to the next clip start
            if t < a:
                return s / V.FPS
        raise


def edit():
    tl = timeline()
    T = tl.total()
    W = P / "work"
    W.mkdir(exist_ok=True)
    clips, cues = [], []
    ch_n = 0
    chapters = []
    drop_t = None
    for (name, a, b, o), c, s in zip(CLIPS, tl.clips, tl.starts):
        st = s / V.FPS
        c = dict(c)
        if "chapter" in o:
            ch_n += 1
            c["tin"] = V.TRANSITION
            chapters.append({"at": round(st + 0.10, 3), "end": round(st + 0.10 + V.CHAPTER_DUR, 3),
                             "eyebrow": f"CHAPTER {ch_n:02d}", "title": o["chapter"][0]})
            cues += V.sfx_chapter(st)
        if c.get("speed", 1) != 1:
            cues += V.sfx_ramp(st)
        if o.get("drop"):
            drop_t = st
        if name in ("burpee", "row"):
            cues += V.sfx_cut(st)
        clips.append(c)
    # the sting sits on the second clip (his "النهارده أخدكم في Vlog سريع"), hiding the pause cut
    sting_at = tl.starts[1] / V.FPS
    cues += V.sfx_sting(sting_at)
    cues += V.sfx_title(0.0)
    caps = []
    for i, (t, txt) in enumerate(CAPS):
        a = out_t(tl, t)
        nxt = out_t(tl, CAPS[i + 1][0]) if i + 1 < len(CAPS) else None
        e = out_t(tl, CAP_END[t]) if t in CAP_END else nxt
        if nxt is not None:
            e = min(e, nxt)
        caps.append({"at": round(a, 3), "end": round(e - 0.001, 3), "text": txt})
    plan_rows = [{"at": round(out_t(tl, t), 3), "n": n, "text": x, "sub": sub} for t, n, x, sub in PLAN["rows"]]
    for r in plan_rows:
        cues += V.sfx_row(r["at"])
    car_end = (tl.starts[2]) / V.FPS
    nxt_at = out_t(tl, NEXT["at"])
    cues.append(V.cue(nxt_at, "click", -19))
    spec = {"fps": V.FPS, "frames": tl.total_frames(), "layout": V.LAYOUT,
            "sting": {"at": round(sting_at, 3), "dur": V.STING_DUR, "word": "VLOG", "ep": EP, "eyebrow": V.STING_EYEBROW},
            "hook": {"at": 0.0, "end": round(sting_at, 3), **HOOK},
            "plan": {"at": round(plan_rows[0]["at"] - 0.35, 3), "end": round(car_end, 3), "eyebrow": PLAN["eyebrow"], "rows": plan_rows},
            "chapters": chapters, "next": {"at": round(nxt_at, 3), "end": round(T, 3), "eyebrow": NEXT["eyebrow"], "title": NEXT["title"]},
            "caps": caps}
    (W / "overlay.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    V.voice_track(P / "work/sep/main.vocals.wav", tl, SPANS, W / "voice.wav")
    cues += V.end_card_sfx(T)
    ec = V.end_card(T)
    ec.update(image="brand/end/osm-end-photo.jpg")
    V.write_edit(P, {
        "title": f"OSM Vlog {EP}", "fps": V.FPS, "width": 1080, "height": 1920, "media": {"main": "source/main.mov"},
        "plates": {"grade": V.NATIVE, "sharpen": "cas=strength=0.2"}, "clips": clips, "overlays": [ec],
        "voiceTrack": "work/voice.wav",
        "sfx": {"cues": sorted(cues, key=lambda c: c["at"])}, "tail": V.END_DUR,
        "dialogueFx": "highpass=f=80,acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.5", "dialogueLufs": -16.0,
    })
    print(f"T={T:.2f}s ({tl.total_frames()} frames) + end {V.END_DUR}s; sting {sting_at:.2f}; montage {drop_t:.2f}; "
          f"{len(caps)} captions, {len(chapters)} chapters, {len(cues)} sfx")


def stills():
    spec = json.loads((P / "work/overlay.json").read_text())
    ts = [0.5, spec["sting"]["at"] + 0.2, spec["sting"]["at"] + 0.5, spec["sting"]["at"] + 1.2, spec["plan"]["rows"][1]["at"] + 0.4]
    ts += [c["at"] + 1.0 for c in spec["chapters"]] + [spec["next"]["at"] + 0.6]
    V.render_overlay(P / "work/overlay.json", P / "work/ovs", [round(t, 3) for t in ts])
    print(ts)


def overlay():
    V.render_overlay(P / "work/overlay.json", P / "work/ov")


def final():
    V.composite(P / f"renders/{P.name}.mp4", P / "work/ov", P / "renders/vlog01_final.mp4")


def original():
    """v2 (his correction): his original picture (HLG 10-bit, untouched colours) + his original audio + graphics + SFX.
    Needs: build.py edit + overlay, and renders/<p>.mp4 (only its end card frames are used)."""
    sys.path.insert(0, str(P.parents[1] / "tools"))
    import render_edit as RE
    tl = timeline()
    settle = {i for i, (_, _, _, o) in enumerate(CLIPS) if "chapter" in o}
    R = P / "renders"
    pic = R / "vlog01_v2_picture.mp4"
    V.render_original(P, SRC, tl, settle, P / "work/ov", R / f"{P.name}.mp4", pic)
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(pic)],
                                 capture_output=True, text=True).stdout)
    snd = P / "work/original_audio.wav"
    V.original_audio(SRC, tl, total, snd)
    cues = json.loads((P / "edit.json").read_text())["sfx"]["cues"]
    mixed = P / "work/v2_mix.wav"
    RE.build_mix(snd, cues, total, V.FPS, mixed)
    RE.master_audio(mixed, R / "vlog01_v2.mp4", -14.0, -1.0, video=pic)
    print(R / "vlog01_v2.mp4")


if __name__ == "__main__":
    {"edit": edit, "stills": stills, "overlay": overlay, "final": final, "original": original}[sys.argv[1] if len(sys.argv) > 1 else "edit"]()
