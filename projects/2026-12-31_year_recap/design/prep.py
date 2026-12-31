"""Year-recap carousel: prepare photos (sRGB, EXIF orientation, no colour change except HLG video -> SDR stills) into work/view.
Run: /home/user/Reel-editor/.venv/bin/python -I design/prep.py"""
import subprocess, io, pathlib, numpy as np, cv2
from PIL import Image, ImageOps, ImageCms
import pillow_heif; pillow_heif.register_heif_opener()
P = pathlib.Path(__file__).resolve().parents[1]; R = P.parents[1]
OUT = P / "work/view"; OUT.mkdir(parents=True, exist_ok=True)
SRGB = ImageCms.createProfile("sRGB")
def save(im, name):
    im = ImageOps.exif_transpose(im)
    icc = im.info.get("icc_profile")
    if icc:
        try: im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB, outputMode="RGB")
        except Exception: pass
    im = im.convert("RGB"); im.thumbnail((2200, 2200), Image.LANCZOS); im.save(OUT / name, quality=95)
PHOTOS = {  # name in work/view : source file
 "jan.jpg": R / "projects/2026-12-24_meet_coach/source/IMG_8282.HEIC",
 "cover.jpg": R / "projects/2026-12-24_meet_coach/source/IMG_8655.HEIC",
 "jan2.jpg": P / "source/IMG_8585.jpeg",   # v2 (Coach Osama: change the first two photos)
 "feb_mirror.jpg": P / "source/IMG_8576.jpeg", "feb_gym.jpg": P / "source/IMG_8428.jpeg",
 "ifit.jpg": P / "source/IMG_0687.jpeg", "ifit_bag.jpg": P / "source/IMG_0684.jpeg",
 "white1.jpg": P / "source/IMG_6584.jpeg", "white2.jpg": P / "source/IMG_2399.jpeg",
 "wood.jpg": P / "source/IMG_1568.jpeg", "resort.jpg": P / "source/IMG_1523.jpeg",
 "cms.jpg": P / "source/IMG_2140b.jpeg", "beach1.jpg": P / "source/IMG_2031.jpeg", "beach2.jpg": P / "source/IMG_2022.jpeg",
 "notebook.jpg": P / "source/IMG_0815.jpeg", "board.jpg": P / "source/whiteboard_ee23.jpeg",
 "epi.jpg": P / "source/IMG_3482.jpeg", "ncsc.jpg": P / "source/IMG_3630.jpeg", "field.jpg": P / "source/IMG_3625.jpeg",
}
for n, f in PHOTOS.items(): save(Image.open(f), n)
def frames(src, t0, t1, name, n=24):
    """sharpest frame between t0 and t1 (Laplacian variance); HLG -> BT.709 only for these SDR stills"""
    tr = subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=color_transfer","-of","csv=p=0",str(src)],capture_output=True,text=True).stdout.strip()
    vf = "zscale=t=linear:npl=325,tonemap=mobius,zscale=t=bt709:p=bt709:m=bt709,format=rgb24" if tr == "arib-std-b67" else "format=rgb24"
    best = None
    for t in np.linspace(t0, t1, n):
        b = subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",str(src),"-frames:v","1","-vf",vf,"-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
        im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
        if im is None: continue
        s = cv2.Laplacian(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
        if best is None or s > best[0]: best = (s, im, t)
    cv2.imwrite(str(OUT / name), best[1], [cv2.IMWRITE_JPEG_QUALITY, 95]); print(name, "t=%.2f" % best[2])
frames(P/"source/IMG_3473.mp4", 0.5, 12.5, "coach.jpg")
frames(P/"source/IMG_3164.mp4", 0.5, 4.0, "dips.jpg", 12)
frames(P/"source/IMG_3335.mov", 0.3, 3.8, "ad_set.jpg", 12)
frames(P/"source/IMG_3351.mov", 0.3, 4.0, "ad_face.jpg", 12)
frames(P/"source/alphax_original.mov", 33.9, 34.4, "ax_ski.jpg", 8)
frames(P/"source/alphax_original.mov", 65.0, 67.5, "ax_finish.jpg", 16)
frames(P/"source/alphax_original.mov", 55.4, 57.0, "ax_wall.jpg", 10)
for i, n in ((1, "hx_finish.jpg"), (5, "hx_carry.jpg"), (7, "hx_line.jpg")):   # photos from the approved HYROX carousel (frame area only)
    Image.open(R / f"deliveries/hyrox_carousel_2026-11-19/Slide 0{i}.png").convert("RGB").crop((40, 40, 1040, 980)).save(OUT / n, quality=95)
frames(P/"source/clip_bf37.mov", 7.0, 9.0, "lecture.jpg", 12)   # frames where he is presenting
Image.open(OUT / "cms.jpg").rotate(90, expand=True).save(OUT / "cms_up.jpg", quality=95)   # certificate upright
# v4 January (Coach Osama: Jan photo not liked) -> IMG_6034 from the Meet-the-coach set; alternatives jan_b..d for him to pick
for n, f in {"jan_a.jpg": R / "projects/2026-12-24_meet_coach/source/IMG_6034.JPG", "jan_b.jpg": R / "projects/2026-12-24_meet_coach/source/IMG_3580.HEIC",
             "jan_c.jpg": P / "source/IMG_8655b.jpeg", "jan_d.jpg": P / "source/IMG_1568.jpeg"}.items(): save(Image.open(f), n)
