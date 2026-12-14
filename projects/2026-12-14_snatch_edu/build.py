"""Snatch technique breakdown (Coach Osama 2026-12-14). One source: his take (source/main.mov, iPhone HLG 1080x1920, 163.6 s;
sha256 in sha256.txt). His full spoken explanation is kept; only four silent, static stretches are cut (all measured below
-40 dBFS): a hang hold (88.3-89.6), a static set-up hold (130.73-131.9), the walk to the front (156.6-157.0) and the tail
after his last word (162.3-). Every demonstration rep stays.

Picture: his take, plates.grade "auto" (HLG decoded properly), no zoom except a 1.035 shift at jump cuts.
Teaching layer: overlay.html (solid Night cards, left column, never over his head or the bar): phase card, set-up cues,
numbered step cards (script names), coaching-cue callouts. Captions: locked #56A0FB bar, white text, his exact words,
one line, centred just below his feet (top 0.915), the only zone that stays clear of his face and the bar in every phase.

    .venv/bin/python -I projects/2026-12-14_snatch_edu/build.py edit       # edit.json + work/words.json + work/spec.json
    .venv/bin/python tools/render_edit.py projects/2026-12-14_snatch_edu [--preview]
    .venv/bin/python -I projects/2026-12-14_snatch_edu/build.py overlay    # work/ov/ PNG sequence
    .venv/bin/python -I projects/2026-12-14_snatch_edu/build.py final      # renders/snatch_final.mp4
"""
import json, os, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, end_card, end_card_sfx, write_edit, END_DUR  # noqa: E402

FPS = 30
# keep ranges in SOURCE frames (cuts measured silent and static)
KEEP = [(0, 2649), (2688, 3922), (3957, 4698), (4710, 4869)]
T_FR = sum(b - a for a, b in KEEP)
T = T_FR / FPS


def out(t):
    """source seconds -> output seconds (a time inside a cut snaps to the next kept frame)"""
    f, acc = t * FPS, 0
    for a, b in KEEP:
        if f < a:
            return acc / FPS
        if f <= b:
            return (acc + f - a) / FPS
        acc += b - a
    return acc / FPS


def words():
    d = json.loads((P / "work/tx2/main.words.json").read_text())
    ws = [w for s in d["segments"] for w in s["words"]] if "segments" in d else d["words"]
    W = [[w["w"].strip(), w["start"], w["end"]] for w in ws]
    W = [w for w in W if w[1] < 162.5]                       # 162.75+ "Step four squat snatch" = hallucination (silence)
    W = [w for w in W if not (w[0] == "do" and abs(w[1] - 2.44) < 0.05)]   # false start "how to do perform"
    fixed = []
    for i, (w, a, b) in enumerate(W):
        if w.lower().startswith("step") and i + 1 < len(W) and W[i + 1][0].lower().startswith("position"):
            w = "Start" if w[0] == "S" else "start"            # he says "start position" (heard as "step position")
        if w == "knee.":
            w = "knees."
        fixed.append([w, a, b])
    # "mid foot" -> one word "mid-foot"
    for i in range(len(fixed) - 1):
        if fixed[i] and fixed[i + 1] and fixed[i][0] == "mid" and fixed[i + 1][0] == "foot":
            fixed[i] = ["mid-foot", fixed[i][1], fixed[i + 1][2]]; fixed[i + 1] = None
    fixed = [w for w in fixed if w]
    # Whisper stretches a word over the pause after it: cap every word at 0.7 s
    for w in fixed:
        w[2] = min(w[2], w[1] + 0.7)
    return fixed


def spec():
    o = lambda t: round(out(t), 3)
    ph = lambda a, b, eb, ttl: {"at": o(a), "end": o(b), "eyebrow": eb, "title": ttl}
    st = lambda a, b, n, tot, name: {"at": o(a), "end": o(b), "n": str(n), "total": str(tot), "name": name}
    cl = lambda a, b, eb, txt: {"at": o(a), "end": o(b), "eyebrow": eb, "text": txt}
    cu = lambda a, b, eb, items, num=False: {"at": o(a), "end": o(b), "eyebrow": eb, "numbered": num,
                                             "items": [{"at": o(t), "text": x} for t, x in items]}
    p1 = [(27.20, "SHRUGS & TRIPLE EXTENSION"), (30.48, "ELBOWS HIGH"), (35.33, "MUSCLE SNATCH"), (42.38, "OVERHEAD SQUAT"),
          (50.56, "SNATCH LAND"), (65.50, "SNATCH DROP"), (76.33, "JUMP & CATCH")]
    p2 = [(89.85, "HANG SLIDES"), (96.68, "HANG SNATCH PULL"), (100.68, "HANG MUSCLE SNATCH"), (110.27, "HANG SNATCH")]
    p3 = [(135.10, "SNATCH PULL"), (138.82, "MUSCLE SNATCH"), (142.82, "POWER SNATCH"), (147.56, "SQUAT SNATCH")]
    steps = []
    for seq, end in ((p1, 82.30), (p2, 116.90), (p3, 156.55)):
        for i, (t, name) in enumerate(seq):
            steps.append(st(t, seq[i + 1][0] - 0.06 if i + 1 < len(seq) else end, i + 1, len(seq), name))
    return {
        "dur": round(T, 3),
        "phases": [ph(0.15, 6.60, "OSM · TECHNIQUE", "THE SNATCH"), ph(6.78, 12.20, "BREAKDOWN", "3 PHASES"),
                   ph(12.30, 82.30, "PHASE 1", "STARTING POSITION"), ph(82.43, 116.90, "PHASE 2", "HANG POSITION"),
                   ph(117.03, 156.55, "PHASE 3", "FLOOR POSITION")],
        "steps": steps,
        "cues": [cu(7.54, 12.20, "START POSITIONS", [(7.60, "STARTING POSITION"), (8.00, "HANG POSITION"), (8.40, "FLOOR POSITION")], True),
                 cu(14.00, 24.00, "SET-UP", [(14.16, "HOOK GRIP"), (17.88, "BACK STRAIGHT"), (20.74, "BEND YOUR KNEES")]),
                 cu(85.45, 89.80, "SET-UP", [(85.59, "HOOK GRIP"), (86.67, "BACK STRAIGHT")]),
                 cu(122.20, 134.95, "SET-UP", [(122.40, "HOOK GRIP"), (124.56, "BAR OVER MID-FOOT"), (127.28, "CHEST UP"),
                                               (129.02, "BACK STRAIGHT"), (130.36, "HIPS SLIGHTLY ABOVE THE KNEES")])],
        "callouts": [cl(39.56, 42.30, "COACHING CUE", "DRIVE THE BAR USING YOUR HIPS"),
                     cl(57.57, 64.50, "COACHING CUE", "LITTLE JUMP, LAND, BEND YOUR KNEES"),
                     cl(67.22, 75.50, "COACHING CUE", "SAME, A LITTLE DEEPER"),
                     cl(103.98, 110.20, "COACHING CUE", "MAKE CONTACT WITH THE BAR USING YOUR HIPS"),
                     cl(157.17, 162.30, "PROGRAMMING", "5–6 REPS OF EACH MOVEMENT")],
    }


def edit():
    Wd = P / "work"; Wd.mkdir(exist_ok=True)
    W = words()
    (Wd / "words.json").write_text(json.dumps({"segments": [{"words": [{"w": w, "start": round(out(a), 3), "end": round(out(b), 3)}
                                                                         for w, a, b in W]}]}, ensure_ascii=False))
    sp = spec()
    zones = caption_zones([(w, out(a), out(b)) for w, a, b in W])
    (Wd / "spec.json").write_text(json.dumps(sp, ensure_ascii=False, indent=1))
    clips = []
    for i, (a, b) in enumerate(KEEP):
        c = {"src": "main", "in": round(a / FPS, 4), "out": round(b / FPS, 4), "zoom": 1.0 if i % 2 == 0 else 1.035, "focusY": 0.5}
        if i:
            c["tin"] = {"type": "zoom", "frames": 4}
        clips.append(c)
    cues = [cue(0.10, "whoosh_in", -18)]
    for k, (a, b) in enumerate(KEEP[1:]):
        cues.append(cue(sum(y - x for x, y in KEEP[:k + 1]) / FPS, "air", -22))
    for p in sp["phases"][1:]:
        cues.append(cue(p["at"], "whoosh_in", -17))
    for s in sp["steps"]:
        cues.append(cue(s["at"], "click", -17))
    for c_ in sp["cues"]:
        for it in c_["items"]:
            cues.append(cue(it["at"], "blip", -22))
    for c_ in sp["callouts"]:
        cues.append(cue(c_["at"], "key", -21))
    cues += end_card_sfx(T)
    ec = end_card(T); ec.update(image="brand/end/osm-end-photo.jpg")
    keywords = ["hook", "grip", "straight", "knees.", "triple", "extend.", "elbows", "high.", "hips.", "overhead.", "deeper",
                "catch", "slides.", "pull.", "contact", "mid-foot", "chest", "knees", "power", "squat"]
    write_edit(P, {
        "title": "Snatch technique breakdown", "fps": FPS, "width": 1080, "height": 1920,
        "media": {"main": "source/main.mov"},
        "plates": {"grade": "auto", "sharpen": "cas=strength=0.2"}, "clips": clips, "overlays": [ec],
        "captions": {"wordsFile": "work/words.json", "outputTime": True, "style": "plate", "plateColor": "#56A0FB",
                     "keywordColor": "#FFFFFF", "karaoke": True, "maxWords": 3, "maxChars": 22, "keywords": keywords,
                     "zones": zones},
        "sfx": {"cues": sorted(cues, key=lambda c: c["at"])}, "tail": END_DUR,
        "dialogueFx": "highpass=f=70,acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.5", "dialogueLufs": -16.0,
    })
    print(f"T={T:.2f}s ({T_FR} frames) + end {END_DUR}s, {len(clips)} clips, {len(W)} words, {len(cues)} sfx")


CAP_TOP, CAP_WORDS, CAP_CHARS = 0.915, 3, 16


def caption_zones(ow):
    """The studio keeps runs of English words together (meant for English terms inside Arabic captions), so in an
    all-English take whole sentences stack into 3-line captions. Zone edges always break a group: give every short
    phrase (<= 3 words, <= 16 chars, one line) its own zone, all at the same height just below his feet and the bar."""
    starts, cur = [], None
    for w, a, b in ow:
        if cur is None or a - cur[2] > 0.35 or cur[1] >= CAP_WORDS or cur[3] + 1 + len(w) > CAP_CHARS or cur[4]:
            starts.append(a); cur = [a, 0, b, -1, False]
        cur[1] += 1; cur[2] = b; cur[3] += 1 + len(w); cur[4] = w[-1] in ".!?"
    edges = [0.0] + [round(a - 0.01, 3) for a in starts[1:]] + [round(T + 0.01, 3)]
    return [{"at": edges[i], "dur": round(edges[i + 1] - edges[i], 3), "top": CAP_TOP} for i in range(len(edges) - 1)]


def run(c):
    print(" ".join(map(str, c))); subprocess.run(list(map(str, c)), check=True)


def overlay():
    run(["node", P / "render_overlay.js", P / "work/spec.json", P / "work/ov", "--fps", FPS])


def final():
    base = P / f"renders/{P.name}.mp4"
    dst = P / "renders/snatch_final.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", base, "-framerate", FPS, "-i", P / "work/ov/f_%05d.png",
         "-filter_complex", "[0:v][1:v]overlay=eof_action=pass:format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "0:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", "-c:a", "copy", dst])
    print(dst)


if __name__ == "__main__":
    {"edit": edit, "overlay": overlay, "final": final}[sys.argv[1] if len(sys.argv) > 1 else "edit"]()
