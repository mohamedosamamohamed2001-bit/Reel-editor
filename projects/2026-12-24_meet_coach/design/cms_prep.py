"""Straighten the Movement Specialist certificate photo (perspective to A4) -> work/crop/cms_warp.png; then run cms_fix.py (hand + thumb shadow removed from the blank margin only)."""
import cv2, numpy as np
from PIL import Image, ImageOps
im=np.array(ImageOps.exif_transpose(Image.open('source/IMG_2140.jpeg')).convert('RGB'))
src=np.float32([[185,401],[1501,402],[1552,2265],[190,2365]])   # paper corners (measured)
M=cv2.getPerspectiveTransform(src,np.float32([[0,0],[1414,0],[1414,2000],[0,2000]]))
Image.fromarray(cv2.warpPerspective(im,M,(1414,2000),flags=cv2.INTER_LANCZOS4)).save('work/crop/cms_warp.png')
