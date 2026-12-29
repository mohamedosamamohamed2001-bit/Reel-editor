"""Draw the reference's six captions (exact wording) as 1080x1920 transparent PNGs, each line placed so its ink box matches the
reference's ink box (measured in the screen recording: analysis/ref_caption_boxes.json; the reel fills the 1320x2868 phone screen,
so output px = (recording px + 146.6) / 1.49375 horizontally and recording px / 1.49375 vertically).
Fonts (OFL, fonts/): Amiri (Arabic, the reference's Naskh), EB Garamond (English serif). Colour = measured off-white."""
import json, pathlib, subprocess, numpy as np
from PIL import Image
P = pathlib.Path(__file__).resolve().parents[1]
S = 1.49375; OX = (2868 / 1920 * 1080 - 1320) / 2
TEXT = {
 "P1": ["وأنا مش عارف أنا عديت", "And I don't know how I got through"],
 "P2": ["بكل ده إزاي", "all of this."],
 "P3": ["بس اللي متأكد منه", "But what I am certain of"],
 "P4": ["إن ربنا هو اللي كان بيقوّيني وقتها", "is that Allah was the One giving me"],
 "P5": ["والحمد لله على كل حاجة", "And praise be to Allah for everything."],
 "P6": ["وأملي فيه كبير إنه هيعوضني", "I have great hope that He will make it", "up to me."],
}
COLOR = "rgb(246,246,246)"
BOX = json.load(open(P / "analysis/ref_caption_boxes.json"))

def render(lines):
    """lines: [(text, arabic, size, spacing)] -> list of RGBA arrays (tight canvas 1600x400 each)."""
    divs = "".join(f'<div id=l{i} style="position:absolute;left:0;top:{i*420}px;width:1600px;height:400px;display:flex;align-items:center;'
                   f'justify-content:center;white-space:nowrap;color:{COLOR};font:{"500 " if not ar else ""}{sz}px {"AM" if ar else "EBG"};'
                   f'letter-spacing:{sp}em;{"direction:rtl" if ar else ""}">{t}</div>' for i, (t, ar, sz, sp) in enumerate(lines))
    html = P / "work/cap.html"
    html.write_text(f"""<html><head><meta charset=utf-8><style>@font-face{{font-family:AM;src:url({P}/fonts/Amiri-Regular.ttf)}}
@font-face{{font-family:EBG;src:url({P}/fonts/EBGaramond[wght].ttf)}}body{{margin:0;background:transparent}}</style></head><body>{divs}</body></html>""")
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:%d}});"
          "await p.goto('file://%s');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);"
          "await p.screenshot({path:'%s',omitBackground:true,fullPage:true});await b.close()})()") % (len(lines) * 420, html, P / "work/cap.png")
    subprocess.run(["node", "-e", js], check=True)
    a = np.asarray(Image.open(P / "work/cap.png").convert("RGBA"))
    return [a[i * 420:i * 420 + 400] for i in range(len(lines))]

def ink(a):
    m = a[..., 3] > 40; ys, xs = np.where(m); return xs.min(), xs.max(), ys.min(), ys.max()

def main():
    spec = {}
    for k, lines in TEXT.items():
        tg = [dict(w=(b["x1"] - b["x0"]) / S, h=(b["y1"] - b["y0"]) / S, cx=(b["cx"] + OX) / S, y0=b["y0"] / S, y1=b["y1"] / S)
              for b in BOX[k]["lines"]]
        spec[k] = [(t, i == 0, g) for i, (t, g) in enumerate(zip(lines, tg))]
    # pass 1: measure ink width at 100 px, per letter-spacing for English
    first = [(t, ar, 100, 0.0 if ar else sp) for k in spec for (t, ar, g) in spec[k] for sp in ([0] if ar else [0, 0.03, 0.06])]
    imgs = render(first); meas = {}
    for (t, ar, _, sp), im in zip(first, imgs):
        x0, x1, y0, y1 = ink(im); meas[(t, sp)] = (x1 - x0 + 1, y1 - y0 + 1)
    # English: one letter-spacing for all lines (Instagram uses one style): the one whose fitted heights match best
    best, berr = 0, 1e9
    for sp in [0, 0.03, 0.06]:
        err = 0
        for k in spec:
            for (t, ar, g) in spec[k]:
                if ar: continue
                w, h = meas[(t, sp)]; err += abs(h * g["w"] / w - g["h"]) / g["h"]
        if err < berr: best, berr = sp, err
    final = []
    for k in spec:
        for (t, ar, g) in spec[k]:
            sp = 0 if ar else best; w, h = meas[(t, sp)]
            final.append((t, ar, round(100 * g["w"] / w, 2), sp))
    imgs = render(final); i = 0; report = {"english_letter_spacing": best}
    for k in spec:
        can = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        for (t, ar, g) in spec[k]:
            im = imgs[i]; x0, x1, y0, y1 = ink(im); i += 1
            tile = Image.fromarray(im[y0:y1 + 1, x0:x1 + 1])
            px = round(g["cx"] - (x1 - x0) / 2); py = round((g["y0"] + g["y1"]) / 2 - (y1 - y0) / 2)
            can.alpha_composite(tile, (px, py))
            report[f"{k}:{t}"] = dict(size=final[i - 1][2], ink_w=int(x1 - x0 + 1), target_w=round(g["w"], 1), ink_h=int(y1 - y0 + 1),
                                      target_h=round(g["h"], 1), x=px, y=py)
        can.save(P / f"design/{k}.png")
    json.dump(report, open(P / "design/captions_report.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=0))

main()
