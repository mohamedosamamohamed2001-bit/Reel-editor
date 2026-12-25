"""Meet Your Coach carousel: writes slide HTMLs (1080x1350) and renders PNGs. Run: python3 design/build.py"""
import subprocess, pathlib, html
D = pathlib.Path(__file__).resolve().parent
N = 11
LOGO = '<img class=logo src=../../../brand/logo/osm-wordmark-780x264.jpg>'
CSS = """
.logo{right:64px;top:64px;z-index:5}
.eyebrow{position:absolute;left:72px;top:76px;font-family:Inter;font-weight:700;font-size:21px;letter-spacing:4px;color:#56A0FB;text-transform:uppercase}
.title{position:absolute;left:72px;top:124px;width:936px;font-size:92px}
.issuer{position:absolute;left:72px;width:936px;line-height:1.35;font-family:Inter;font-weight:500;font-size:26px;color:#8C98AA}
.foot{position:absolute;left:72px;right:72px;bottom:58px;display:flex;justify-content:space-between;font-family:Inter;font-size:19px;letter-spacing:3px;color:#8C98AA;text-transform:uppercase}
.foot b{color:#fff;font-weight:700}
.cert{position:absolute;left:72px;width:936px;border:1px solid #263244;display:block}
.meta{position:absolute;left:72px;width:936px;font-family:Inter;font-size:24px;color:#E5EBF1;line-height:1.55}
.meta span{color:#8C98AA}
.ph{position:absolute;background-size:cover;background-repeat:no-repeat}
.cap{position:absolute;font-family:Inter;font-size:22px;line-height:1.45;color:#E5EBF1}
.cap b{display:block;font-weight:700;color:#56A0FB;font-size:18px;letter-spacing:3px;text-transform:uppercase;margin-bottom:4px}
"""
def page(i, body, extra=""):
    return f"""<!doctype html><html><head><meta charset=utf-8><link rel=stylesheet href=common.css><style>{CSS}{extra}</style></head>
<body><div class=slide>{LOGO}{body}
<div class=foot><span>OSM <b>·</b> Osama Strength Method</span><span><b>{i:02d}</b> / {N:02d}</span></div></div></body></html>"""

def cert_slide(i, eyebrow, title, issuer, img, w, h, meta, iss_lines=1):
    ih = round(936 * h / w)
    top_t = 124; lines = title.count('<br>') + 1
    iss_top = top_t + int(92 * .86 * lines) + 22
    img_top = iss_top + 36 + 36 * iss_lines
    room = 1250 - img_top - (ih + 34 + 40)
    img_top += max(0, room // 2)
    meta_top = img_top + ih + 34
    body = f"""<div class=eyebrow>{eyebrow}</div><div class="h title">{title}</div>
<div class=issuer style="top:{iss_top}px">{issuer}</div>
<img class=cert style="top:{img_top}px;height:{ih}px" src=../work/crop/{img}>
<div class=meta style="top:{meta_top}px">{meta}</div>"""
    return page(i, body)

S = {}
# 02 about
S[2] = page(2, """
<div class=ph style="left:0;top:0;width:1080px;height:690px;background-image:url(../work/view/IMG_8282.jpg);background-position:44% 20%"></div>
<div style="position:absolute;left:0;top:686px;width:1080px;height:8px;background:#56A0FB"></div>
<div class=eyebrow style="top:738px">About me</div>
<div class=h style="position:absolute;left:72px;top:780px;font-size:104px">I'm <span class=blue>Osama</span></div>
<div style="position:absolute;left:72px;top:892px;width:936px;font-family:Inter;font-size:27px;line-height:1.5;color:#E5EBF1">
A Personal Trainer and Strength &amp; Conditioning Coach, with a Bachelor’s Degree in Physical Education and practical experience in the fitness and training industry.</div>
<div class=ar style="position:absolute;left:72px;top:1046px;width:936px;font-size:29px;font-weight:500;line-height:1.65;color:#E5EBF1;text-align:right">
فحبيت أشارككم جزء من رحلتي، وأعرفكم بنفسي أكتر، وأوريكم أهم الشهادات والمؤهلات اللي حصلت عليها خلال السنين اللي فاتت.</div>
""", ".logo{top:64px}")
# 03 education
S[3] = page(3, """
<div class=eyebrow>Education</div>
<div class="h" style="position:absolute;left:72px;top:430px;font-size:150px">Bachelor’s<br>Degree</div>
<div style="position:absolute;left:72px;top:720px;width:120px;height:8px;background:#56A0FB"></div>
<div class=h style="position:absolute;left:72px;top:770px;font-size:84px;color:#56A0FB">in Physical Education</div>
<div class=ar style="position:absolute;right:72px;top:920px;font-size:44px;font-weight:700;color:#E5EBF1">بكالوريوس تربية رياضية</div>
""")
S[6] = cert_slide(6, "Certification · International", "Certified<br>Personal Trainer", "International Sports Sciences Association (ISSA)",
    "issa_cpt.jpg", 990, 770, "<span>Issue date</span> 02-08-2022 &nbsp; <span>Certificate No.</span> 3267725")
S[7] = cert_slide(7, "Certification · International", "Nutritionist", "International Sports Sciences Association (ISSA)",
    "issa_nut.jpg", 1242, 941, "<span>Issue date</span> 05-28-2025 &nbsp; <span>Certificate No.</span> 5860093")
S[8] = cert_slide(8, "Certification", "Personal Trainer", "The International Institution For Development (IATD)",
    "iatd_pt.jpg", 4000, 3000, "<span>64 hours</span> · 25/1/2020 – 10/2/2020 · <span>Grade</span> Excellent (98%)")
S[9] = cert_slide(9, "Certification", "Technician First Aid", "IATD, in collaboration with the Egyptian Ambulance Organization Employee Syndicate, Gharbia",
    "iatd_fa.jpg", 3690, 2580, "<span>Grade</span> Excellent (98%)", iss_lines=2)
# 08 EPI placeholder (replaced when the certificate arrives)
S[5] = cert_slide(5, "Certification · Movement", "Movement<br>Specialist", "Movement Science Academy · ACE Approved, CEUs 5.1",
    "cms.jpg", 2000, 1414, "<span>Certificate date</span> 7/8/2026 &nbsp; <span>Certificate id</span> MS1168")
S[4] = page(4, """<div class=eyebrow>Certification · Strength &amp; Conditioning</div><div class="h title">EPI · NCSC</div>
<div class=issuer style="top:226px">Elite Performance Institute (EPI)</div>
<div style="position:absolute;left:72px;top:300px;width:936px;height:700px;border:2px dashed #263244;display:flex;align-items:center;justify-content:center;font-family:Inter;font-size:28px;color:#8C98AA;letter-spacing:3px">CERTIFICATE GOES HERE</div>""")
# 09 Gold's Gym
S[10] = page(10, """<div class=eyebrow>Recognition · Gold’s Gym Heliopolis</div><div class="h title">Certificates of<br>Appreciation</div>
<div class=ph style="left:72px;top:330px;width:500px;height:700px;background-image:url(../work/view/IMG_0591.jpg);background-position:50% 55%"></div>
<div class=ph style="left:592px;top:330px;width:416px;height:340px;background-image:url(../work/view/IMG_0213.jpg);background-position:60% 70%"></div>
<div class=ph style="left:592px;top:690px;width:416px;height:340px;background-image:url(../work/view/IMG_1189.jpg);background-position:50% 36%"></div>
<div class=cap style="left:72px;top:1060px;width:936px"><b>2023</b>Best Client Transformation in Fitness Department — 1st Quarter 2023<br>Top Seller in Fitness Department — May 2023 · July 2023</div>""")
# 10 DFN + close
S[11] = page(11, """<div class=eyebrow>Recognition · DFN Gym</div><div class="h title">Certificates of<br>Appreciation</div>
<div class=ph style="left:72px;top:330px;width:391px;height:700px;background-image:url(../work/view/IMG_3580.jpg);background-position:50% 50%"></div>
<div class=ph style="left:483px;top:330px;width:525px;height:700px;background-image:url(../work/view/IMG_5131.jpg);background-size:525px 700px"></div>
<div class=cap style="left:72px;top:1052px;width:936px"><b>2024 – 2025</b>Highest Fitness Sales Record 200K · Best Performance of the Year 2024<br>Best Performance of the Third Quarter of 2024 · Top Seller of the Last Quarter of 2024<br>Best Performance of the Second Quarter of 2025</div>
<div class=h style="position:absolute;left:72px;top:1196px;font-size:52px">Always learning. <span class=blue>Always improving.</span></div>""", ".foot{bottom:40px}")

files = []
for i, h in S.items():
    p = D / f"slide{i:02d}.html"; p.write_text(h); files.append(str(p))
subprocess.run(["node", "/tmp/claude-0/s/596653622140/scratchpad/shot.js", *files], check=True)
