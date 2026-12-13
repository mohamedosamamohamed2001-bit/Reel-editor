"""Trend4: iFit supplements box (Coach Osama 2026-12-13). Sources: his take (source/main.mov, iPhone HLG 9:16, 18.7 s; sha256 in
sha256.txt) and his product photo (IMG_5663.HEIC -> piece/products.png, P3 -> sRGB only). No reference videos (he confirmed).
His voice is the unbroken spine (output time = source time). Picture: him -> the product scene (piece/products.html: camera lands on
each product on the word, OSM tags) -> him -> product scene (zinc + collagen) -> him, punch-in on the CTA sentence ->
OSAMA10 card -> OSM end card. Colour: plates.grade "auto" (HLG decoded properly). Captions: locked #56A0FB bar, white text,
his exact words (English product names in Inter). Original music bed (tools/music.py) ducked under the voice + SFX on every move.

    .venv/bin/python -I projects/2026-12-13_trend4/build.py && .venv/bin/python tools/render_edit.py projects/2026-12-13_trend4
"""
import json, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, end_card, end_card_sfx, make_music, write_edit, END_DUR  # noqa: E402

FPS = 30
fr = lambda t: round(t * FPS) / FPS
T = fr(18.40)                       # last word ends 18.20
PIECE0 = 4.06                       # product piece local 0 = output 4.06

# Whisper large-v3 word times (2026-12-13, prompt "لو بتدور على مكملات، شوف البوكس ده من iFit."), one entry per spoken word
W = [("لو", 0.00, 0.08), ("بتدور", 0.08, 0.44), ("على", 0.44, 0.54), ("مكملات", 0.54, 1.04), ("تساعدك", 1.04, 1.58), ("في", 1.58, 1.74),
     ("الـLifestyle", 1.74, 2.30), ("بتاعك،", 2.30, 2.76), ("شوف", 2.76, 3.04), ("البوكس", 3.04, 3.30), ("ده", 3.30, 3.52), ("من", 3.52, 3.64),
     ("iFit.", 3.64, 3.98), ("عندنا", 4.06, 4.60), ("Creatine", 4.60, 5.12), ("وـPre-workout", 5.12, 5.96), ("وـAshwagandha", 5.96, 6.64),
     ("من", 6.64, 6.76), ("شركة", 6.76, 7.20), ("Wellness", 7.20, 7.54), ("Nutrition.", 7.54, 8.10), ("وفيه", 8.16, 8.76), ("كمان", 8.76, 9.00),
     ("من", 9.00, 9.10), ("شركة", 9.10, 9.46), ("ألفا", 9.46, 9.86), ("Zinc", 9.86, 10.22), ("وـCollagen", 10.22, 11.10), ("عشان", 11.10, 11.40),
     ("صحة", 11.40, 11.68), ("مفاصلك.", 11.68, 12.20), ("وكل", 12.40, 13.04), ("ده", 13.04, 13.28), ("تقدر", 13.28, 13.60), ("تطلبه", 13.60, 13.94),
     ("من", 13.94, 14.04), ("iFit.", 14.04, 14.52), ("وما", 14.60, 14.86), ("تنساش", 14.86, 15.18), ("تستخدم", 15.18, 15.66), ("كود", 15.66, 15.82),
     ("الخصم", 15.82, 16.20), ("بتاعي", 16.20, 16.52), ("OSAMA10", 16.52, 17.02), ("عشان", 17.02, 17.30), ("تاخد", 17.30, 17.58),
     ("خصم", 17.58, 17.88), ("إضافي.", 17.88, 18.20)]
at = lambda w, n=0: [s for x, s, _ in W if x == w][n]


def main():
    Wd = P / "work"; Wd.mkdir(exist_ok=True)
    (Wd / "vo.words.json").write_text(json.dumps({"segments": [{"words": [{"w": w, "start": a, "end": b} for w, a, b in W]}]}, ensure_ascii=False))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(P / "source/main.mov"), "-af",
                    f"atrim=start=0:end={T},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st={T - 0.06}:d=0.06,apad",
                    "-t", f"{T + END_DUR:.3f}", "-c:a", "pcm_s24le", str(Wd / "vo.wav")], check=True)
    main_clip = lambda a, b, **k: {"src": "main", "in": fr(a), "out": fr(b), **k}
    piece = lambda a, b, **k: {"src": "piece", "in": fr(a - PIECE0), "out": fr(b - PIECE0), "grade": "null", **k}
    clips = [
        main_clip(0.0, 4.06, zoom=[1.0, 1.06], focusY=.35),
        piece(4.06, 8.10, tin={"type": "whip", "dir": "left", "frames": 4}),
        main_clip(8.10, 9.40, zoom=[1.10, 1.14], focusY=.35, tin={"type": "zoom", "frames": 4}),
        piece(9.40, 12.30, tin={"type": "whip", "dir": "right", "frames": 4}),
        main_clip(12.30, 14.60, zoom=[1.0, 1.05], focusY=.35, tin={"type": "zoom", "frames": 4}),
        main_clip(14.60, T, zoom=[1.24, 1.30], focusY=.33),                       # punch-in on the CTA sentence (hard cut)
    ]
    ov, cues = [], []
    # hook title on the plyo box (below his hands, above the captions)
    ov.append({"type": "kineticTitle", "at": 0.10, "dur": 3.85, "top": 0.645, "motion": "smooth", "depth": True,
               "lines": [{"text": "SUPPLEMENT BOX", "size": 104}]})
    cues += [cue(0.0, "whoosh_in", -16), cue(0.12, "slam", -13), cue(at("البوكس"), "thump", -16)]
    # product scene: cut-in whooshes, a click + blip as each tag lands, impact on the brand chip
    cues += [cue(4.06, "whoosh_in", -14), cue(9.40, "whoosh_in", -14)]
    for w in ("Creatine", "وـPre-workout", "وـAshwagandha", "Zinc", "وـCollagen"):
        cues += [cue(at(w) + 0.02, "click", -14), cue(at(w) + 0.04, "blip", -19)]
    cues.append(cue(PIECE0 + 3.10, "impact", -15))
    # "order from iFit"
    t_ord = at("تطلبه")
    ov.append({"type": "checklist", "at": round(t_ord, 3), "dur": round(14.55 - t_ord, 3), "top": 0.62, "plate": "#56A0FB", "scale": 1.3,
               "items": [{"at": 0.0, "text": "ORDER FROM iFIT"}]})
    cues += [cue(t_ord, "click", -13), cue(14.60, "thump", -14)]
    # promo code card to the end of his voice
    t_code = fr(at("OSAMA10") - 0.08)
    ov.append({"type": "kineticTitle", "at": t_code, "dur": round(T - t_code, 3), "eyebrow": "PROMO CODE", "top": 0.33, "backdrop": True,
               "motion": "smooth", "depth": True, "lines": [{"text": "OSAMA10", "accent": True, "size": 190}, {"text": "EXTRA DISCOUNT", "size": 76}]})
    cues += [cue(t_code - 0.2, "whoosh_in", -15), cue(t_code, "slam", -12), *end_card_sfx(T)]
    ec = end_card(T); ec.update(image="brand/end/osm-end-photo.jpg", sub="CODE OSAMA10")
    ov.append(ec)
    music = make_music(P, {"bpm": 120, "key": "D", "mode": "minor", "style": "trap", "seed": 11, "duration": T + END_DUR,
                           "sections": [{"type": "intro", "until": 4.06}, {"type": "groove", "until": 12.30},
                                        {"type": "groove", "until": t_code - 1.0}, {"type": "build", "until": t_code, "stop": True},
                                        {"type": "drop", "until": T}, {"type": "outro", "until": T + END_DUR}]}, gain_db=-10)
    write_edit(P, {
        "title": "iFit supplements box", "fps": FPS, "width": 1080, "height": 1920,
        "media": {"main": "source/main.mov", "piece": "work/products_piece.mp4"},
        "plates": {"grade": "auto", "sharpen": "cas=strength=0.2"}, "clips": clips, "overlays": ov,
        "captions": {"wordsFile": "work/vo.words.json", "outputTime": True, "style": "plate", "plateColor": "#56A0FB",
                     "keywordColor": "#FFFFFF", "karaoke": True, "maxWords": 3, "maxChars": 22,
                     "keywords": ["iFit.", "Creatine", "مفاصلك.", "OSAMA10"],
                     "zones": [{"at": 0, "dur": round(T + 0.01, 3), "top": 0.80}]},
        "sfx": {"cues": sorted(cues, key=lambda c: c["at"])}, "music": music, "tail": END_DUR, "voiceTrack": "work/vo.wav",
        "dialogueFx": "highpass=f=70,acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.5", "dialogueLufs": -16.0,
    })
    print(f"T={T:.2f}s + end {END_DUR}s, {len(clips)} clips")


if __name__ == "__main__":
    main()
