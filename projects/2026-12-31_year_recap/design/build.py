"""2026 year-recap carousel (Coach Osama 2026-12-31): 14 slides, 1080x1350 (4:5), his copy, his own photos and video frames.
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
@font-face{{font-family:Plex;src:url(../../../../brand/fonts/IBMPlexSansArabic-Bold.ttf);font-weight:700}}
@font-face{{font-family:Plex;src:url(../../../../brand/fonts/IBMPlexSansArabic-SemiBold.ttf);font-weight:600}}
@font-face{{font-family:Plex;src:url(../../../../brand/fonts/IBMPlexSansArabic-Medium.ttf);font-weight:500}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;background:#000;color:#fff;overflow:hidden}}
.s{{position:relative;width:1080px;height:1350px;overflow:hidden;background:#000}}
.ph{{position:absolute;background-size:cover;background-repeat:no-repeat}}
.h{{font-family:Barlow;font-weight:700;text-transform:uppercase;line-height:.86}}
.hd{{position:absolute;left:48px;top:44px;font-family:Plex;font-weight:700;font-size:22px;color:#fff}}
.hd span{{color:{B}}}
.logo{{position:absolute;right:48px;top:38px;width:130px;mix-blend-mode:lighten}}
.tl{{position:absolute;left:48px;right:48px;top:1270px;display:flex;gap:8px}}
.tl div{{flex:1;font-family:Inter;font-weight:600;font-size:15px;letter-spacing:1px;color:#6B7789;text-align:center}}
.tl div i{{display:block;height:5px;background:#1E2734;margin-bottom:10px}}
.tl .p i{{background:#2F5684}} .tl .c i{{background:{B}}} .tl .c{{color:#fff}}
.tx{{position:absolute;left:48px;width:984px;direction:rtl;text-align:right}}
.en{{font-family:Inter;direction:ltr;unicode-bidi:isolate}}
.mo{{font-size:150px;letter-spacing:1px}}
.ch{{font-family:Plex;font-weight:700;font-size:40px;color:{B};text-transform:uppercase;margin-top:14px}}
.q{{font-family:Plex;font-weight:500;font-size:34px;line-height:1.5;color:#fff;margin-top:20px}}
.ev{{font-family:Plex;font-weight:600;font-size:26px;color:#C9D2DE;margin-top:14px;line-height:1.6}}
.ev b{{color:{B};font-weight:700}}
.num{{position:absolute;right:48px;font-family:Barlow;font-weight:700;color:#1E2734;font-size:150px;line-height:.86}}
.stat{{font-family:Barlow;font-weight:700;font-size:120px;line-height:.86;color:{B}}}
.lab{{font-family:Plex;font-weight:600;font-size:22px;color:#8C98AA}}
"""
def ph(img, x, y, w, h, pos="50% 50%", size="cover"):
    return f'<div class=ph style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background-image:url(../../work/view/{img});background-position:{pos};background-size:{size}"></div>'
def timeline(m):
    return '<div class=tl>' + ''.join(f'<div class={"c" if i == m else "p" if i < m else ""}><i></i>{MON[i]}</div>' for i in range(12)) + '</div>'
def page(body, m=None, chap=None):
    hd = f'<div class=hd><span class=en style="letter-spacing:3px">2026</span> <span>·</span> {chap}</div>' if chap else ''
    tl = timeline(m) if m is not None else ''
    return f"""<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body><div class=s>{body}{hd}
<img class=logo src=../../../../brand/logo/osm-wordmark-780x264.jpg>{tl}</div></body></html>"""
def text(top, month, chap, quote, events=None, stat=None, n=None):
    ms = ' style="font-size:128px"' if (stat or events) and top < 900 else ''
    ev = f'<div class=ev>{events}</div>' if events else ''
    st = f'<div style="display:flex;align-items:flex-end;gap:22px;margin-top:22px"><div class=stat>{stat[0]}</div><div class=lab style="padding-bottom:10px">{stat[1]}</div></div>' if stat else ''
    return f'<div class=tx style="top:{top}px"><div class="h mo"{ms}>{month}</div><div class=ch>{chap}</div>{ev}{st}<div class=q>{quote}</div></div>'

S = {}
EN = lambda t: f'<span class=en>{t}</span>'
# 01 cover (v2 photo: beach, Aug 2026)
S[1] = page(ph("beach2.jpg", 0, 0, 1080, 840, "50% 18%") + f"""
<div class=tx style="top:872px"><div class=h style="font-size:230px;letter-spacing:2px;direction:ltr;text-align:right">20<span style="color:#56A0FB">26</span></div>
<div class=q style="font-size:50px;font-weight:700;line-height:1.35;margin-top:18px">سنة اتحدتني، غيّرتني، وخلّتني أكبر.</div>
<div class=lab style="margin-top:14px;color:#C9D2DE;font-size:26px">١٢ شهر. فصول مختلفة. رحلة واحدة.</div></div>""")
S[2] = page(ph("jan2.jpg", 48, 110, 984, 800, "50% 30%") + text(940, "January", "البداية", "كل رحلة ليها بداية."), 0, "الفصل ١")
S[3] = page(ph("feb_mirror.jpg", 48, 110, 486, 800, "50% 40%") + ph("feb_gym.jpg", 546, 110, 486, 800, "45% 50%")
            + text(940, "February", "الاستمرارية", "إني أكون موجود، حتى لما محدش شايف."), 1, "الفصل ٢")
S[4] = page(ph("dips.jpg", 48, 110, 560, 800, "50% 40%") + ph("coach.jpg", 620, 110, 412, 800, "72% 50%")
            + text(940, "March", "الطريق", "بثق في الطريق، وببني حاجة أكبر."), 2, "الفصل ٣")
S[5] = page(ph("lecture.jpg", 476, 110, 556, 1000, "80% 50%", "auto 125%") +
            '<div class=tx style="top:130px;left:48px;width:396px"><div class=lab style="color:#56A0FB">كلية التربية الرياضية</div></div>'
            + '<div class=tx style="top:560px;left:48px;width:396px"><div class="h mo" style="font-size:132px">April</div>'
            '<div class=ch style="font-size:40px;line-height:1.3">مشروع التخرج</div>'
            '<div class=q style="font-size:32px">إنجاز جديد،<br>وخطوة كمان لقدّام.</div></div>', 3, "الفصل ٤")
S[6] = page(ph("ifit.jpg", 48, 110, 620, 740, "50% 35%") + ph("ifit_bag.jpg", 680, 110, 352, 740, "50% 60%")
            + text(880, "May", "بدايات جديدة", "فرص جديدة، وتجارب جديدة.", f"انضميت لـ{EN('iFIT')} &nbsp;<b>/</b>&nbsp; رحلة العين السخنة"), 4, "الفصل ٥")
S[7] = page(ph("notebook.jpg", 48, 110, 984, 800, "50% 55%")
            + text(940, "June", "مكمّل", "لسه بتعلّم، لسه بكبر، ولسه مكمّل لقدّام."), 5, "الفصل ٦")
S[8] = page(ph("ad_set.jpg", 48, 110, 486, 640, "50% 55%") + ph("ad_face.jpg", 546, 110, 486, 640, "60% 30%") + f"""
<div class=tx style="top:780px"><div class="h mo">July</div><div class=ch>الحلو والصعب</div></div>
<div style="position:absolute;left:48px;top:990px;width:984px;display:flex;align-items:center;direction:rtl">
 <div class=lab style="color:#fff;white-space:nowrap">أول إعلان ليّا</div><div style="flex:1;height:4px;background:{B};margin:0 18px"></div>
 <div style="width:70px"></div>
 <div style="flex:.55;height:4px;background:#2F5684;margin:0 18px"></div><div class=lab style="white-space:nowrap">حادثة</div></div>
<div class=tx style="top:1040px"><div class=q style="margin-top:0">ساعات الحياة بتوقّفك،<br>عشان ترجع <span style="color:{B}">أقوى.</span></div></div>""", 6, "الفصل ٧")
# August: Ras Sudr + the CMS Movement Specialist certificate (dated 7/8/2026, photo IMG_2140 sits among his August photos)
S[9] = page(ph("beach1.jpg", 48, 110, 560, 740, "50% 45%") + ph("cms_up.jpg", 620, 110, 412, 364, "45% 45%") + ph("resort.jpg", 620, 486, 412, 364, "50% 50%")
            + text(880, "August", "رأس سدر", "ساعات لازم تفصل، عشان ترجع لنفسك.",
                   f"رحلة رأس سدر &nbsp;<b>/</b>&nbsp; شهادة {EN('CMS · Movement Specialist')}"), 7, "الفصل ٨")
S[10] = page(ph("white2.jpg", 48, 110, 486, 800, "50% 45%") + ph("white1.jpg", 546, 110, 486, 800, "50% 45%")
             + text(940, "September", "العين السخنة", "ذكريات برّه الجيم."), 8, "الفصل ٩")
S[11] = page(ph("ax_finish.jpg", 48, 110, 620, 700, "60% 12%") + ph("ax_ski.jpg", 680, 110, 352, 344, "40% 30%") + ph("ax_wall.jpg", 680, 466, 352, 344, "45% 45%")
             + text(836, "October", f"أول بطولة {EN('AlphaX')}", "خطوة برّه منطقة الراحة.", "٢٣ أكتوبر ٢٠٢٦", ("1:32", "الوقت تقريبًا")), 9, "الفصل ١٠")
S[12] = page(ph("hx_carry.jpg", 48, 110, 620, 700, "50% 40%") + ph("hx_line.jpg", 680, 110, 352, 700, "35% 40%")
             + text(836, "November", EN("HYROX"), "باختبر حدودي، وباكتشف أنا أقدر على إيه.", None, ("1:27:00", "النتيجة النهائية")), 10, "الفصل ١١")
S[13] = page(ph("epi.jpg", 48, 110, 984, 400, "50% 45%") + ph("ncsc.jpg", 48, 522, 486, 288, "50% 30%") + ph("field.jpg", 546, 522, 486, 288, "50% 60%")
             + text(836, "December", "تعليم وتطوّر", "عمري ما هبطّل أتعلّم، ولا هبطّل أتطوّر.",
                    f"<b>/</b> {EN('ISSA Certified Fitness Trainer (CFT)')}<br><b>/</b> رحلة {EN('EPI NCSC Strength &amp; Conditioning')}: {EN('Phase 1 &amp; 2')}"), 11, "الفصل ١٢")
strip = ["jan2", "feb_mirror", "dips", "lecture", "ifit", "notebook", "ad_face", "beach1", "white2", "ax_finish", "hx_carry", "ncsc"]
cells = ''.join(ph(f"{n}.jpg", 48 + (11 - i) * 82, 110, 74, 120, "50% 35%") for i, n in enumerate(strip))
S[14] = page(cells + f"""
<div class=tx style="top:290px"><div class=q style="font-size:84px;font-weight:700;line-height:1.25"><span class=en style="font-family:Barlow">2026</span>،<br>علّمتيني <span style="color:{B}">كتير.</span></div>
<div class=q style="font-size:36px;margin-top:36px;line-height:1.6;color:#C9D2DE">شهور جابت إنجازات.<br>وشهور جابت تحديات.<br>وشهور سابت ذكريات.<br>وشهور علّمتني دروس عمري ما توقعتها.</div>
<div class=q style="font-size:40px;margin-top:22px;font-weight:700">بس كل فصل فيهم خلّاني أكبر.</div>
<div style="width:120px;height:5px;background:{B};margin:40px 0 0 auto"></div>
<div class=q style="font-size:46px;font-weight:700;line-height:1.4;margin-top:26px">مش هقفل السنة دي بنفس الشخص اللي بدأها.</div>
<div class=lab style="margin-top:16px;color:#C9D2DE;font-size:28px">ولكل اللي جاي.</div></div>""", 12, "رسالة السنة")
files = []
for i, h in S.items():
    p = OUT / f"slide{i:02d}.html"; p.write_text(h); files.append(str(p))
subprocess.run(["node", str(D / "shot.js"), *files], check=True)
