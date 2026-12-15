"""Studio edits for the two presenter Reels (see pipeline.py). Writes edit.json into
projects/2026-12-15_protein (clip a) and projects/2026-12-15_program (clip b).

His voice is one unbroken take (output time = source time). Picture = work/<r>_comp.mp4 (him in front, footage behind),
split only for punch-ins on the key lines. Close car selfie: head_check measured his chin at 0.70-0.80 of the height and his
face column covering x 160-1040, so no graphic fits under the chin or beside the head. Captions sit at 0.815 (below the
chin, above the 14% bottom safe band) and the key lines are short full-frame title cards (kineticTitle backdrop, hard cut,
1.3-1.8 s) while his voice continues; he is on screen the rest of the time. Captions = his exact Egyptian words
(ref_<r>.txt aligned onto Whisper large-v3 word times: work/<r>.aligned.json).

    .venv/bin/python -I projects/2026-12-15_presenter/edits.py
    .venv/bin/python tools/render_edit.py projects/2026-12-15_protein  (and _program)
"""
import json, shutil, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, end_card, end_card_sfx, make_music, write_edit, END_DUR  # noqa: E402
sys.path.insert(0, str(P))
from pipeline import SEGMENTS  # noqa: E402

FPS = 30
fr = lambda t: round(t * FPS) / FPS


def words(r):
    d = json.loads((P / f"work/{r}.aligned.json").read_text())
    return [w for s in d["segments"] for w in s["words"]]


def at(W, text, n=0):
    return [w["start"] for w in W if w["w"].rstrip(".,،؟?") == text][n]


def clips_from(r, cuts):
    """cuts = [(from, to, zoom)] contiguous; zoom number or [a, b]"""
    out = []
    for a, b, z in cuts:
        out.append({"src": "comp", "in": fr(a), "out": fr(b), "zoom": z, "focusY": 0.36, "grade": "null"})
    return out


def title(a, b, lines, top=0.36, size=104, eyebrow=None):
    o = {"type": "kineticTitle", "at": fr(a), "dur": round(fr(b) - fr(a), 3), "top": top, "motion": "smooth", "depth": True, "backdrop": True,
         "lines": [{"text": t, "size": size} for t in lines]}
    if eyebrow:
        o["eyebrow"] = eyebrow
    return o


def bg_cues(r, T):
    t, cs = 0.0, []
    for until, *_ in SEGMENTS[r][:-1]:
        if until < T:
            cs.append(cue(until, "whoosh_in", -23))
    return cs


def write(slug, r, T, clips, ov, cues, keywords, music_sections, extra_end=None):
    proj = ROOT / f"projects/{slug}"
    (proj / "work").mkdir(parents=True, exist_ok=True)
    W = words(r)
    (proj / "work/words.json").write_text(json.dumps({"segments": [{"words": W}]}, ensure_ascii=False))
    (proj / ".gitignore").write_text("source/\nwork/\nrenders/\n")
    shutil.copy(P / f"ref_{r}.txt", proj / "captions_exact.txt")
    ec = end_card(T); ec.update(image="brand/end/osm-end-photo.jpg")
    if extra_end:
        ec.update(extra_end)
    ov.append(ec)
    cues = cues + bg_cues(r, T) + end_card_sfx(T)
    music = make_music(proj, {"bpm": 120, "key": "D", "mode": "minor", "style": "drive", "seed": 21, "duration": T + END_DUR,
                              "sections": music_sections + [{"type": "outro", "until": T + END_DUR}]}, gain_db=-15)
    write_edit(proj, {
        "title": slug, "fps": FPS, "width": 1080, "height": 1920,
        "media": {"comp": f"../2026-12-15_presenter/work/{r}_comp.mp4", "fg": f"../2026-12-15_presenter/work/{r}_fg.mp4"},  # fg: cover frame only
        "plates": {"grade": "null", "sharpen": "cas=strength=0.15"}, "clips": clips, "overlays": ov,
        "captions": {"wordsFile": "work/words.json", "outputTime": True, "style": "plate", "plateColor": "#56A0FB",
                     "keywordColor": "#FFFFFF", "karaoke": True, "maxWords": 3, "maxChars": 22, "keywords": keywords,
                     "zones": [{"at": 0, "dur": round(T + 0.01, 3), "top": 0.815}]},
        "sfx": {"cues": sorted(cues, key=lambda c: c["at"])}, "music": music, "tail": END_DUR,
        "dialogueFx": "highpass=f=70,acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.5", "dialogueLufs": -16.0,
    })
    print(slug, f"T={T:.2f}", len(clips), "clips", len(ov), "overlays")


def protein():
    W, r = words("a"), "a"
    T = fr(27.10)
    clips = clips_from(r, [(0, 3.10, [1.0, 1.04]), (3.10, 8.58, [1.0, 1.03]), (8.58, 11.50, 1.14), (11.50, 19.66, [1.0, 1.04]),
                           (19.66, 23.40, [1.0, 1.03]), (23.40, T, 1.12)])
    ov = [title(1.90, 3.10, ["PROTEIN POWDER", "VS FOOD?"]),
          title(at(W, "بديل") - 0.1, at(W, "بديل") + 1.35, ["NOT A MAGIC", "SUBSTITUTE"]),
          title(at(W, "OSAMA10") - 0.12, T, ["OSAMA10"], size=170, eyebrow="PROMO CODE")]
    cues = [cue(1.90, "thump", -16), cue(3.10, "click", -18), cue(8.58, "thump", -15), cue(at(W, "احتياجك"), "click", -17),
            cue(at(W, "بديل") - 0.1, "thump", -16), cue(at(W, "بديل") + 1.35, "click", -18),
            cue(at(W, "iFit"), "click", -16), cue(23.40, "thump", -15), cue(at(W, "OSAMA10") - 0.12, "slam", -13)]
    write("2026-12-15_protein", r, T, clips, ov, cues, ["البروتين.", "سحري", "iFit،", "OSAMA10", "احتياجك"],
          [{"type": "intro", "until": 3.10}, {"type": "groove", "until": 19.66}, {"type": "build", "until": 23.40, "stop": True},
           {"type": "drop", "until": T}], extra_end={"sub": "CODE OSAMA10"})


def program():
    W, r = words("b"), "b"
    T = fr(22.10)
    clips = clips_from(r, [(0, 4.82, [1.0, 1.04]), (4.82, 9.20, [1.0, 1.03]), (9.20, 12.70, 1.12), (12.70, 17.08, [1.0, 1.03]),
                           (17.08, T, 1.12)])
    ov = [title(3.30, 4.82, ["NEW PROGRAM", "EVERY MONTH?"]),
          title(9.20, 10.60, ["PROGRESS IN THE", "SAME EXERCISE"], size=92),
          title(at(W, "تغيرهاش") - 0.05, T, ["PROGRESS", "NOT THE CALENDAR"], size=96)]
    cues = [cue(3.30, "thump", -16), cue(4.82, "click", -18), cue(9.20, "thump", -15), cue(10.60, "click", -18),
            cue(at(W, "الأوزان"), "blip", -19), cue(at(W, "العدات"), "blip", -19), cue(at(W, "التكنيك"), "blip", -19),
            cue(17.08, "thump", -15), cue(at(W, "تغيرهاش") - 0.05, "slam", -14)]
    write("2026-12-15_program", r, T, clips, ov, cues, ["Plateau", "بتتطور", "الأوزان،", "العدات،", "شهر"],
          [{"type": "intro", "until": 4.82}, {"type": "groove", "until": 17.08}, {"type": "build", "until": 19.40, "stop": True},
           {"type": "drop", "until": T}])


if __name__ == "__main__":
    protein(); program()
