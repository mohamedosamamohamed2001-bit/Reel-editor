"""2026 year-recap carousel, v3 = English (he preferred it over the Arabic v2, kept in build_ar.py) (Coach Osama 2026-12-31): 14 slides, 1080x1350 (4:5), his copy, his own photos and video frames.
Design: editorial sports-magazine. Photos sit in clean frames (no text on them, no glow/blur/haze); copy in solid black panels.
One identity on every slide: header (2026 · CHAPTER nn / OSM wordmark) and a 12-month timeline at the bottom that fills as you swipe.
Run: python3 design/build.py   (needs work/view from design/prep.py)"""
import subprocess, pathlib
D = pathlib.Path(__file__).resolve().parent
OUT = D / "slides"; OUT.mkdir(exist_ok=True)
B = "#56A0FB"; MON = "JFMAMJJASOND"
CSS = f"""
@font-face{{font-family:Barlow;src:url(../../../../brand/fonts/BarlowCondensed-Bold.ttf);font-weight:700}}
@font-face{{font-family:Barlow;src:url(../../../../brand/fonts/BarlowCondensed-SemiBold.ttf);font-weight:600}}
@font-face{{font-family:Inter;src:url("../../../../brand/fonts/Inter[opsz,wght].ttf");font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;background:#000;color:#fff;overflow:hidden}}
.s{{position:relative;width:1080px;height:1350px;overflow:hidden;background:#000}}
.ph{{position:absolute;background-size:cover;background-repeat:no-repeat}}
.h{{font-family:Barlow;font-weight:700;text-transform:uppercase;line-height:.86}}
.hd{{position:absolute;left:48px;top:50px;font-family:Inter;font-weight:700;font-size:19px;letter-spacing:4px;color:#fff}}
.hd span{{color:{B}}}
.logo{{position:absolute;right:48px;top:38px;width:130px;mix-blend-mode:lighten}}
.tl{{position:absolute;left:48px;right:48px;top:1270px;display:flex;gap:8px}}
.tl div{{flex:1;font-family:Inter;font-weight:600;font-size:15px;letter-spacing:1px;color:#6B7789;text-align:center}}
.tl div i{{display:block;height:5px;background:#1E2734;margin-bottom:10px}}
.tl .p i{{background:#2F5684}} .tl .c i{{background:{B}}} .tl .c{{color:#fff}}
.tx{{position:absolute;left:48px;width:984px}}
.mo{{font-size:150px;letter-spacing:1px}}
.ch{{font-family:Barlow;font-weight:600;font-size:40px;letter-spacing:5px;color:{B};text-transform:uppercase;margin-top:14px}}
.q{{font-family:Inter;font-weight:500;font-size:31px;line-height:1.35;color:#fff;margin-top:20px}}
.ev{{font-family:Inter;font-weight:600;font-size:23px;letter-spacing:2px;text-transform:uppercase;color:#C9D2DE;margin-top:18px;line-height:1.6}}
.ev b{{color:{B};font-weight:700}}
.num{{position:absolute;right:48px;font-family:Barlow;font-weight:700;color:#1E2734;font-size:150px;line-height:.86}}
.stat{{font-family:Barlow;font-weight:700;font-size:120px;line-height:.86;color:{B}}}
.lab{{font-family:Inter;font-weight:700;font-size:17px;letter-spacing:4px;color:#8C98AA;text-transform:uppercase}}
"""
def ph(img, x, y, w, h, pos="50% 50%", size="cover"):
    return f'<div class=ph style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background-image:url(../../work/view/{img});background-position:{pos};background-size:{size}"></div>'
def timeline(m):
    return '<div class=tl>' + ''.join(f'<div class={"c" if i == m else "p" if i < m else ""}><i></i>{MON[i]}</div>' for i in range(12)) + '</div>'
def page(body, m=None, chap=None):
    hd = f'<div class=hd>2026 <span>·</span> {chap}</div>' if chap else ''
    tl = timeline(m) if m is not None else ''
    return f"""<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body><div class=s>{body}{hd}
<img class=logo src=../../../../brand/logo/osm-wordmark-780x264.jpg>{tl}</div></body></html>"""
def text(top, month, chap, quote, events=None, stat=None, n=None):
    ms = ' style="font-size:128px"' if (stat or events) and top < 900 else ''
    ev = f'<div class=ev>{events}</div>' if events else ''
    st = f'<div style="display:flex;align-items:flex-end;gap:22px;margin-top:22px"><div class=stat>{stat[0]}</div><div class=lab style="padding-bottom:10px">{stat[1]}</div></div>' if stat else ''
    return f'<div class=tx style="top:{top}px"><div class="h mo"{ms}>{month}</div><div class=ch>{chap}</div>{ev}{st}<div class=q>{quote}</div></div>'

S = {}
# 01 cover
S[1] = page(ph("beach2.jpg", 0, 0, 1080, 840, "50% 18%") + """
<style>.logo{top:888px;width:170px}</style><div class=tx style="top:872px"><div class=h style="font-size:250px;letter-spacing:2px">20<span style="color:#56A0FB">26</span></div>
<div class=h style="font-size:58px;line-height:1;margin-top:22px">A year that challenged me,<br>changed me, and made me grow.</div>
<div class=lab style="margin-top:24px;color:#C9D2DE">12 months. Different chapters. One journey.</div></div>""")
# 02 January: one big portrait
S[2] = page(ph("jan_a.jpg", 48, 110, 984, 800, "50% 35%") + text(940, "January", "The beginning", "Every journey starts somewhere."), 0, "CHAPTER 01")
# 03 February: two photos
S[3] = page(ph("feb_mirror.jpg", 48, 110, 486, 800, "50% 40%") + ph("feb_gym.jpg", 546, 110, 486, 800, "45% 50%")
            + text(940, "February", "Consistency", "Showing up, even when nobody is watching."), 1, "CHAPTER 02")
# 04 March: tall + wide
S[4] = page(ph("dips.jpg", 48, 110, 560, 800, "50% 40%") + ph("coach.jpg", 620, 110, 412, 800, "72% 50%")
            + text(940, "March", "The process", "Trusting the process. Building something bigger."), 2, "CHAPTER 03")
# 05 April: graduation project (frame from his video), magazine column
S[5] = page(ph("lecture.jpg", 48, 110, 560, 1000, "80% 50%", "auto 125%") +
            '<div class=tx style="top:130px;left:640px;width:392px"><div class=lab style="color:#56A0FB">Faculty of Physical Education</div></div>'
            + '<div class=tx style="top:560px;left:640px;width:392px"><div class="h mo" style="font-size:132px">April</div>'
            '<div class=ch style="font-size:36px;line-height:1.1">Graduation<br>project</div>'
            '<div class=q style="font-size:29px">Another milestone. Another step forward.</div></div>', 3, "CHAPTER 04")
# 06 May: iFIT + trip
S[6] = page(ph("ifit.jpg", 48, 110, 620, 740, "50% 35%") + ph("ifit_bag.jpg", 680, 110, 352, 740, "50% 60%")
            + text(880, "May", "New beginnings", "New opportunities, new experiences.", "<b>/</b> Joined iFIT"), 4, "CHAPTER 05")
# 07 June: study + training
S[7] = page(ph("notebook.jpg", 48, 110, 984, 800, "50% 55%")
            + text(940, "June", "Keep moving", "Still learning. Still growing. Still moving forward."), 5, "CHAPTER 06")
# 08 July: highs & lows. The ad on top, then a blue line that breaks (the accident), then continues.
S[8] = page(ph("ad_set.jpg", 48, 110, 486, 640, "50% 55%") + ph("ad_face.jpg", 546, 110, 486, 640, "60% 30%") + f"""
<div class=tx style="top:780px"><div class="h mo">July</div><div class=ch>Highs &amp; lows</div></div>
<div style="position:absolute;left:48px;top:985px;width:984px;display:flex;align-items:center;gap:0">
 <div class=lab style="color:#fff;white-space:nowrap">My first commercial</div><div style="flex:1;height:4px;background:{B};margin:0 18px"></div>
 <div style="width:70px"></div>
 <div style="flex:.55;height:4px;background:#2F5684;margin:0 18px"></div><div class=lab style="white-space:nowrap">An accident</div></div>
<div class=q style="position:absolute;left:48px;top:1040px;width:984px">Sometimes life makes you stop,<br>so you can come back <span style="color:{B}">stronger.</span></div>""", 6, "CHAPTER 07")
# 09 August: Ras Sudr
# August: Ras Sudr + the CMS Movement Specialist certificate (dated 7/8/2026; photo IMG_2140 sits among his August photos)
S[9] = page(ph("beach1.jpg", 48, 110, 560, 740, "50% 45%") + ph("cms_up.jpg", 620, 110, 412, 364, "45% 45%") + ph("resort.jpg", 620, 486, 412, 364, "50% 50%")
            + text(880, "August", "Ras Sudr", "Sometimes you need to disconnect to reconnect.", "<b>/</b> Ras Sudr trip &nbsp; <b>/</b> CMS · Movement Specialist certificate"), 7, "CHAPTER 08")
# 10 September: Ain Sokhna
S[10] = page(ph("white2.jpg", 48, 110, 486, 800, "50% 45%") + ph("white1.jpg", 546, 110, 486, 800, "50% 45%")
             + text(940, "September", "Ain Sokhna", "Collecting memories beyond the gym."), 8, "CHAPTER 09")
# 11 October: AlphaX
S[11] = page(ph("ax_finish.jpg", 48, 110, 620, 700, "60% 12%") + ph("ax_ski.jpg", 680, 110, 352, 344, "40% 30%") + ph("ax_wall.jpg", 680, 466, 352, 344, "45% 45%")
             + text(836, "October", "First AlphaX competition", "Stepping outside my comfort zone.", "23 October 2026", ("1:32", "Finish time, approx.")), 9, "CHAPTER 10")
# 12 November: HYROX
S[12] = page(ph("hx_carry.jpg", 48, 110, 620, 700, "50% 40%") + ph("hx_line.jpg", 680, 110, 352, 700, "35% 40%")
             + text(836, "November", "HYROX", "Testing my limits. Discovering what I'm capable of.", None, ("1:27:00", "Final result")), 10, "CHAPTER 11")
# 13 December: education
S[13] = page(ph("epi.jpg", 48, 110, 984, 400, "50% 45%") + ph("ncsc.jpg", 48, 522, 486, 288, "50% 30%") + ph("field.jpg", 546, 522, 486, 288, "50% 60%")
             + text(836, "December", "Education &amp; growth", "Never stop learning. Never stop improving.",
                    "<b>/</b> ISSA Certified Fitness Trainer (CFT)<br><b>/</b> EPI NCSC Strength &amp; Conditioning: Phase 1 &amp; Phase 2 journey"), 11, "CHAPTER 12")
# 14 the message of the year: contact strip of the 12 chapters + copy
strip = ["jan_a", "feb_mirror", "dips", "lecture", "ifit", "notebook", "ad_face", "beach1", "white2", "ax_finish", "hx_carry", "ncsc"]
cells = ''.join(ph(f"{n}.jpg", 48 + i * 82, 110, 74, 120, "50% 35%") for i, n in enumerate(strip))
S[14] = page(cells + f"""
<div class=tx style="top:296px"><div class=h style="font-size:132px">2026, you taught<br>me <span style="color:{B}">a lot.</span></div>
<div class=q style="font-size:34px;margin-top:48px;line-height:1.5;color:#C9D2DE">Some months brought achievements.<br>Some brought challenges.<br>Some gave me memories.<br>And some taught me lessons I never expected.</div>
<div class=q style="font-size:38px;margin-top:34px;font-weight:700">But every single chapter made me grow.</div>
<div style="width:120px;height:5px;background:{B};margin-top:44px"></div>
<div class=h style="font-size:64px;line-height:1;margin-top:34px">I'm not ending this year as the same<br>person who started it.</div>
<div class=lab style="margin-top:28px;color:#C9D2DE">Here's to everything that comes next.</div></div>""", 12, "THE MESSAGE")
files = []
for i, h in S.items():
    p = OUT / f"slide{i:02d}.html"; p.write_text(h); files.append(str(p))
subprocess.run(["node", str(D / "shot.js"), *files], check=True)
