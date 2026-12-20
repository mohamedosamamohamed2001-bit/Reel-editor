"""Snatch video 2 (Coach Osama 2026-12-20): live coaching session (him + a client, wide shot, iPhone HLG 1080x1920 30 fps,
251.7 s, source/main.mov, sha256 in sha256.txt), edited as the same series as the Snatch breakdown of 2026-12-14
(projects/2026-12-14_snatch_edu): same teaching layer (phase card, numbered step cards, set-up cue lists, coaching-cue
callouts: solid Night cards, Inter Black Italic, Barlow numbers, Core Blue, Signal Cyan eyebrows), same locked caption bar
(#56A0FB, white, karaoke, 3 words max, at 0.915), same sound kit (whoosh on phases, click on steps, blip on cues,
key on callouts, air on the cuts/ramps), same end card.

New here (his request): the visuals are sped up. remap.py plays every moment he speaks at 1x (picture and voice in sync,
voice copied sample for sample) and every silent stretch (client reps, resets) at 2.5x with smooth ramps (3x on the two
set-up waits). Colours: his real colours (HLG -> BT.709 only), no grade.
Layout change forced by the footage: two people fill the middle of a wide shot (his head x 240-480, the client's
x 600-840), so the cards sit in one row on the empty floor under their feet instead of the left column.

    .venv/bin/python -I projects/2026-12-20_snatch2/remap.py        # work/remap.mov + work/remap.json
    .venv/bin/python -I projects/2026-12-20_snatch2/build.py edit   # edit.json, work/words.json, work/spec.json
    .venv/bin/python tools/render_edit.py projects/2026-12-20_snatch2 [--preview]
    .venv/bin/python -I projects/2026-12-20_snatch2/build.py overlay
    .venv/bin/python -I projects/2026-12-20_snatch2/build.py final  # renders/snatch2_final.mp4
"""
import json, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, end_card, end_card_sfx, write_edit, END_DUR  # noqa: E402

FPS = 30
MAP = json.loads((P / "work/remap.json").read_text())
SEGS, N = MAP["segs"], MAP["frames"]
T = N / FPS


def out(t):
    """source seconds -> output seconds through the speed map (exact inside talk, linear inside a ramp)"""
    f = t * FPS
    for kind, s0, s1, o0, o1, _ in SEGS:
        if f < s0:
            return o0 / FPS
        if f <= s1:
            return (o0 + (f - s0) * (o1 - o0) / max(1, s1 - s0)) / FPS
    return N / FPS


# caption fixes (index in the medium transcript -> text): checked against the large-v3 pass and video 1's script
FIX = {39: "start", 41: "Start", 76: "start", 56: "knees.", 215: "floor", 222: "hips", 223: "slightly above"}


def words():
    d = json.loads((P / "work/tx/main.words.json").read_text())
    ws = [w for s in d["segments"] for w in s["words"]]
    W = []
    for i, w in enumerate(ws):
        t = FIX.get(i, w["w"].strip())
        W.append([t, w["start"], min(w["end"], w["start"] + 0.7)])
    # "mid for feet," -> "mid-foot," (he says the bar is over the mid-foot, as in video 1)
    W[218] = ["mid-foot,", W[218][1], W[220][2]]; W[219] = W[220] = None
    return [w for w in W if w and w[1] < 250.7]


def spec():
    o = lambda t: round(out(t), 3)
    ph = lambda a, b, eb, ttl: {"at": o(a), "end": o(b), "eyebrow": eb, "title": ttl}
    st = lambda a, b, n, tot, name: {"at": o(a), "end": o(b), "n": str(n), "total": str(tot), "name": name}
    cl = lambda a, b, eb, txt: {"at": o(a), "end": o(b), "eyebrow": eb, "text": txt}
    cu = lambda a, b, eb, items, num=False: {"at": o(a), "end": o(b), "eyebrow": eb, "numbered": num,
                                             "items": [{"at": o(t), "text": x} for t, x in items]}
    p1 = [(45.63, "SHRUGS & TRIPLE EXTENSION"), (53.91, "ELBOWS HIGH"), (66.89, "MUSCLE SNATCH"), (83.56, "OVERHEAD SQUAT"),
          (89.92, "SNATCH LAND"), (102.36, "SNATCH DROP"), (112.08, "JUMP & CATCH")]
    p2 = [(145.76, "HANG SLIDES"), (151.78, "HANG SNATCH PULL"), (166.35, "HANG MUSCLE SNATCH"), (175.24, "HANG SNATCH")]
    p3 = [(225.30, "SNATCH PULL"), (232.24, "POWER SNATCH")]
    steps = []
    for seq, end in ((p1, 134.70), (p2, 198.55), (p3, 250.70)):
        for i, (t, name) in enumerate(seq):
            steps.append(st(t, seq[i + 1][0] - 0.06 if i + 1 < len(seq) else end, i + 1, len(seq), name))
    return {
        "dur": round(T, 3),
        "phases": [ph(0.10, 3.10, "OSM · TECHNIQUE", "THE SNATCH"), ph(3.16, 25.10, "FIRST", "ASSESSMENT"),
                   ph(25.23, 32.60, "BREAKDOWN", "3 PHASES"),
                   ph(32.67, 134.70, "PHASE 1", "STARTING POSITION"), ph(134.86, 198.55, "PHASE 2", "HANG POSITION"),
                   ph(198.69, 250.70, "PHASE 3", "FLOOR POSITION")],
        "steps": steps,
        "cues": [cu(4.02, 25.10, "ASSESS", [(5.60, "OVERHEAD SQUAT"), (18.61, "ONE MORE · WIDE")]),
                 cu(35.25, 43.25, "SET-UP", [(36.99, "HOOK GRIP"), (40.75, "BACK STRAIGHT"), (42.45, "BEND YOUR KNEES")]),
                 cu(138.02, 145.70, "SET-UP", [(140.74, "HOOK GRIP"), (143.08, "BACK STRAIGHT")]),
                 cu(201.46, 220.20, "SET-UP", [(202.49, "BAR OVER MID\u2011FOOT"), (206.35, "HIPS SLIGHTLY ABOVE THE KNEES"),
                                               (211.79, "BACK STRAIGHT")])],
        "callouts": [cl(62.67, 66.85, "PROGRAMMING", "5 REPS OF EACH MOVEMENT"),
                     cl(75.31, 83.50, "COACHING CUE", "DRIVE THE BAR FROM YOUR HIPS"),
                     cl(92.14, 102.30, "COACHING CUE", "SMALL JUMP, LAND, BEND YOUR KNEES"),
                     cl(103.56, 112.00, "COACHING CUE", "SAME, A LITTLE DEEPER"),
                     cl(120.22, 131.50, "COACHING CUE", "DRIVE THE BAR FROM YOUR HIPS"),
                     cl(184.90, 189.00, "COACHING CUE", "DRIVE THE BAR FROM YOUR HIPS"),
                     cl(220.28, 225.25, "COACHING CUE", "SIT DEEPER")],
    }


CAP_TOP, CAP_WORDS, CAP_CHARS = 0.915, 3, 16


def caption_zones(ow):
    """as video 1: every short phrase (<= 3 words, <= 16 chars, one line) gets its own zone at the same height"""
    starts, cur = [], None
    for w, a, b in ow:
        if cur is None or a - cur[2] > 0.35 or cur[1] >= CAP_WORDS or cur[3] + 1 + len(w) > CAP_CHARS or cur[4]:
            starts.append(a); cur = [a, 0, b, -1, False]
        cur[1] += 1; cur[2] = b; cur[3] += 1 + len(w); cur[4] = w[-1] in ".!?"
    edges = [0.0] + [round(a - 0.01, 3) for a in starts[1:]] + [round(T + 0.01, 3)]
    return [{"at": edges[i], "dur": round(edges[i + 1] - edges[i], 3), "top": CAP_TOP} for i in range(len(edges) - 1)]


def edit():
    Wd = P / "work"
    W = words()
    ow = [(w, out(a), out(b)) for w, a, b in W]
    (Wd / "words.json").write_text(json.dumps({"segments": [{"words": [{"w": w, "start": round(a, 3), "end": round(b, 3)}
                                                                         for w, a, b in ow]}]}, ensure_ascii=False))
    sp = spec()
    (Wd / "spec.json").write_text(json.dumps(sp, ensure_ascii=False, indent=1))
    clips = [{"src": "main", "in": 0.0, "out": round(T, 4), "zoom": 1.0, "focusY": 0.5}]
    cues = [cue(0.10, "whoosh_in", -18)]
    for kind, s0, s1, o0, o1, v in SEGS:          # video 1's "air" on each cut -> here on each speed-up (>= 0.8 s on screen)
        if kind == "fast" and o1 - o0 >= 24:
            cues.append(cue(o0 / FPS, "air", -22))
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
    keywords = ["hook", "grip,", "straight,", "straight.", "knees.", "triple", "extend.", "elbows", "high,", "hips.", "hips,",
                "overhead", "deeper.", "catch.", "slides,", "pull,", "mid-foot,", "power", "jump,", "sit,"]
    write_edit(P, {
        "title": "Snatch coaching session", "fps": FPS, "width": 1080, "height": 1920,
        "media": {"main": "work/remap.mov"},
        # remap.mov already carries the HLG -> BT.709 conversion: no grade (his real colours); same light sharpen as video 1
        "plates": {"grade": "format=yuv420p", "sharpen": "cas=strength=0.2"}, "clips": clips, "overlays": [ec],
        "captions": {"wordsFile": "work/words.json", "outputTime": True, "style": "plate", "plateColor": "#56A0FB",
                     "keywordColor": "#FFFFFF", "karaoke": True, "maxWords": 3, "maxChars": 22, "keywords": keywords,
                     "zones": caption_zones(ow)},
        "sfx": {"cues": sorted(cues, key=lambda c: c["at"])}, "tail": END_DUR,
        "dialogueFx": "highpass=f=70,acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.5", "dialogueLufs": -16.0,
    })
    print(f"T={T:.2f}s ({N} frames) + end {END_DUR}s, {len(W)} words, {len(cues)} sfx")


def run(c):
    print(" ".join(map(str, c))); subprocess.run(list(map(str, c)), check=True)


def overlay():
    run(["node", P / "render_overlay.js", P / "work/spec.json", P / "work/ov", "--fps", FPS])


def final():
    base = P / f"renders/{P.name}.mp4"
    dst = P / "renders/snatch2_final.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", base, "-framerate", FPS, "-i", P / "work/ov/f_%05d.png",
         "-filter_complex", "[0:v][1:v]overlay=eof_action=pass:format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "0:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", "-c:a", "copy", dst])
    print(dst)


if __name__ == "__main__":
    {"edit": edit, "overlay": overlay, "final": final}[sys.argv[1] if len(sys.argv) > 1 else "edit"]()
