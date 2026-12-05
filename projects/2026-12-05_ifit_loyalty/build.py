"""iFit Loyalty Program Reel (Coach Osama 2026-12-05). His take (source/main.mov, iPhone HLG 9:16, 32.7 s) is the voice, untouched and
continuous (0.25 -> 32.10 s). Picture: him, with iFit's real assets as B-roll on the words they show (the iFit website recording he
sent on 2026-11-09 = source/ifit_site.mp4, sha256 fd37e9ef..., the White Friday banner at 0-2.5 s is never used; his own iFit box
unboxing IMG_5654/5656) and graphics on their own moments because he is framed close (chin at 0.72-0.79 of the height):
"iFIT LOYALTY PROGRAM" card, the 3 reward tiers card (rows land on the beat), "FROM JANUARY" over the website, OSAMA10 card,
iFit end card + "ORDER ON ifit-eg.com". Colour: his footage only converted HLG -> BT.709 (mobius tone map), no grade; blue #56A0FB
and white only in captions and graphics. Captions: the locked OSM bar, his exact Egyptian words, below his chin. SFX only, no music.

    .venv/bin/python -I projects/2026-12-05_ifit_loyalty/build.py && .venv/bin/python tools/render_edit.py projects/2026-12-05_ifit_loyalty
"""
import json, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "projects/_c5"))
from common import cue, write_edit  # noqa: E402

FPS = 30
fr = lambda t: round(t * FPS) / FPS
V0, V1 = 0.25, 32.10                       # his voice span in the source
T = fr(V1 - V0)                            # 31.85 s
END = 2.4
HLG = "zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv"
SDR = "null"
# his words (one per Whisper large-v3 word, same count)
SPOKEN = ("لو انت بتطلب مكملاتك من iFit، ركز في الفيديو ده عشان الأردر اللي جاي هيوفر لك فلوس. iFit عملت برنامج جديد اسمه Loyalty Program. "
          "باختصار البرنامج ده بيكافئك على أي أردر انت بتطلبه من الويب سايت بتاعهم. يعني مثلاً لو انت طلبت بـ3000 هتاخد 300 جنيه "
          "وهكتب لك بقى الأرقام هنا على الاسكرين. الرصيد ده هتقدر تستخدمه خصم مع الأردر اللي بعده بداية من شهر يناير. "
          "بصراحة دي صفقة بتجيب كل احتياجك من المكملات وكمان بتكسب مع كل أردر. ادخل دلوقتي على الويب سايت iFit "
          "واستفيد بالـLoyalty Program وما تنساش برومو كود OSAMA10 هتاخد خصم إضافي.")
# B-roll on the OUTPUT timeline: (from, to, media, source in, grade)
BROLL = [(10.10, 12.40, "site", 3.0, SDR),          # "على أي أردر من الويب سايت بتاعهم"
         (19.60, 21.10, "site", 9.0, SDR),          # "بداية من شهر يناير" (+ FROM JANUARY)
         (22.40, 24.10, "box", 0.40, HLG),          # "بتجيب كل احتياجك من المكملات": his iFit box
         (25.85, 28.40, "site", 15.0, SDR)]         # "ادخل دلوقتي على الويب سايت iFit": iFit athletes page (him)


def whisper():
    d = json.loads((P / "work/tx/large-v3/main.words.json").read_text())
    return [w for s in d["segments"] for w in s["words"]]


def end_clip(W):
    """iFit end card: official wordmark (#4C4C4C, on white, never recoloured) + ORDER ON ifit-eg.com (OSM blue pill)."""
    logo = (ROOT / "projects/2026-11-09_ifit/brand/ifit-logo.svg").resolve()
    html = f"""<!doctype html><html><head><meta charset=utf-8><style>
@font-face{{font-family:Inter;src:url('file://{ROOT}/brand/fonts/Inter[opsz,wght].ttf');font-weight:100 900}}
html,body{{margin:0;width:1080px;height:1920px;background:#fff}}
img{{position:absolute;left:190px;top:760px;width:700px}}
.t{{position:absolute;left:0;right:0;top:1010px;text-align:center;font:800 34px Inter;letter-spacing:.38em;color:#4C4C4C;padding-left:.38em}}
.p{{position:absolute;left:50%;top:1110px;transform:translateX(-50%);background:#56A0FB;color:#fff;font:800 48px Inter;padding:20px 44px;border-radius:20px;white-space:nowrap}}
</style></head><body><img src="file://{logo}"><div class=t>LOYALTY PROGRAM</div><div class=p>ORDER ON ifit-eg.com</div></body></html>"""
    (W / "end.html").write_text(html)
    js = f"""const {{chromium}}=require('/opt/node-tools/node_modules/playwright');(async()=>{{const b=await chromium.launch({{args:['--allow-file-access-from-files']}});
const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});await p.goto('file://{W}/end.html');await p.evaluate(()=>document.fonts.ready);
await p.waitForTimeout(300);await p.screenshot({{path:'{W}/end.png'}});await b.close()}})()"""
    (W / "end.js").write_text(js)
    subprocess.run(["node", str(W / "end.js")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(W / "end.png"), "-t", f"{END + 0.2}",
                    "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", str(W / "end.mp4")], check=True)


def main():
    W = P / "work"; W.mkdir(exist_ok=True)
    ww = whisper()
    raw = [w["w"] for w in ww]
    times, i = [], 0
    while i < len(ww):                                       # "بـ" + "3000" etc. split by Whisper: join to the spoken word
        if (raw[i] in ("بـ", "بال") or (raw[i] == "اسامة" and raw[i + 1].startswith("10"))) and i + 1 < len(ww):
            times.append((ww[i]["start"], ww[i + 1]["end"])); i += 2
        else:
            times.append((ww[i]["start"], ww[i]["end"])); i += 1
    spoken = SPOKEN.split()
    assert len(spoken) == len(times), (len(spoken), len(times), raw)
    words = [{"w": w, "start": round(a - V0, 3), "end": round(b - V0, 3)} for w, (a, b) in zip(spoken, times)]
    at = lambda prefix, n=0: [w for w in words if w["w"].startswith(prefix)][n]["start"]
    end_clip(W)
    # picture
    clips, cues, t = [], [], 0.0
    for (a, b, src, sin, g) in BROLL:
        if a > t:
            clips.append({"src": "main", "in": fr(V0 + t), "out": fr(V0 + a), "grade": HLG, "zoom": [1.0, 1.03], "focusY": .4,
                          **({"tin": {"type": "zoom", "frames": 4}} if clips else {})})
        clips.append({"src": src, "in": sin, "out": round(sin + fr(b) - fr(a), 4), "grade": g, "zoom": [1.0, 1.05], "focusY": .5 if src == "site" else .4,
                      "tin": {"type": "whip", "dir": "left" if len(clips) % 2 else "right", "frames": 4}})
        cues.append(cue(a, "whoosh_in", -16))
        t = b
    clips.append({"src": "main", "in": fr(V0 + t), "out": fr(V1), "grade": HLG, "zoom": [1.0, 1.04], "focusY": .4, "tin": {"type": "zoom", "frames": 4}})
    clips.append({"src": "end", "in": 0, "out": END, "grade": SDR, "tin": {"type": "flash", "frames": 3}})
    # graphics
    ov = []
    t_lp = at("Loyalty") - 0.35
    ov.append({"type": "kineticTitle", "at": round(t_lp, 3), "dur": 1.6, "eyebrow": "NEW FROM iFIT",
               "lines": [{"text": "LOYALTY"}, {"text": "PROGRAM", "accent": True}], "backdrop": True, "motion": "smooth", "depth": True})
    cues += [cue(t_lp, "slam", -13), cue(t_lp - 0.25, "whoosh_in", -17)]
    t_3k = at("بـ3000")
    tiers_end = at("الرصيد") - 0.05
    ov.append({"type": "kineticTitle", "at": round(t_3k - 0.25, 3), "dur": round(tiers_end - t_3k + 0.25, 3), "eyebrow": "iFIT LOYALTY PROGRAM",
               "lines": [{"text": "ORDER → REWARD", "size": 96}], "top": 0.17, "backdrop": True, "motion": "smooth"})
    t_screen = at("الاسكرين")
    rows = [(t_3k, "3,000 EGP  →  300 EGP"), (t_screen - 0.55, "5,000 EGP  →  600 EGP"), (t_screen + 0.05, "8,000 EGP  →  1,200 EGP")]
    ov.append({"type": "checklist", "at": round(t_3k - 0.05, 3), "dur": round(tiers_end - t_3k + 0.05, 3), "top": 0.34, "plate": "#56A0FB", "scale": 1.3,
               "items": [{"at": round(x - t_3k + 0.05, 3), "text": s} for x, s in rows]})
    cues += [cue(t_3k - 0.25, "whoosh_in", -16)] + [cue(x, "click", -13) for x, _ in rows] + [cue(x + 0.02, "blip", -18) for x, _ in rows]
    t_jan = at("بداية")
    ov.append({"type": "checklist", "at": round(t_jan, 3), "dur": 1.35, "top": 0.42, "plate": "#56A0FB", "scale": 1.3,
               "items": [{"at": 0.0, "text": "REWARDS FROM JANUARY"}]})
    cues.append(cue(t_jan, "impact", -14))
    t_code = at("OSAMA10") - 0.1
    ov.append({"type": "kineticTitle", "at": round(t_code, 3), "dur": round(T - t_code, 3), "eyebrow": "PROMO CODE",
               "lines": [{"text": "OSAMA10", "accent": True, "size": 190}], "top": 0.33, "backdrop": True, "motion": "smooth", "depth": True})
    cues += [cue(t_code, "slam", -12), cue(T, "boom", -10), cue(T + 0.1, "chime", -17)]
    # voice
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(P / "source/main.mov"), "-af",
                    f"atrim=start={V0}:end={V1},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st={T - 0.05}:d=0.05,apad",
                    "-t", f"{T + END:.3f}", "-c:a", "pcm_s24le", str(W / "vo.wav")], check=True)
    (W / "vo.words.json").write_text(json.dumps({"segments": [{"words": words}]}, ensure_ascii=False))
    edit = {"title": "iFit Loyalty", "fps": FPS, "width": 1080, "height": 1920,
            "media": {"main": "source/main.mov", "site": "source/ifit_site.mp4", "box": "source/IMG_5656.MOV", "end": "work/end.mp4"},
            "plates": {"grade": None, "sharpen": "cas=strength=0.2"}, "clips": clips, "overlays": ov,
            "captions": {"wordsFile": "work/vo.words.json", "outputTime": True, "style": "plate", "plateColor": "#56A0FB",
                         "keywordColor": "#FFFFFF", "karaoke": True, "maxWords": 3, "maxChars": 22,
                         "keywords": ["Loyalty", "فلوس.", "يناير.", "OSAMA10"],
                         "zones": [{"at": 0, "dur": round(T + 0.01, 3), "top": 0.80}]},
            "sfx": {"cues": sorted(cues, key=lambda c: c["at"])}, "tail": 0, "voiceTrack": "work/vo.wav",
            "dialogueFx": "highpass=f=70,acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.5", "dialogueLufs": -16.0}
    write_edit(P, edit)
    print(f"T={T:.2f}s + end {END}s, {len(clips)} clips, {len(words)} words")


if __name__ == "__main__":
    main()
