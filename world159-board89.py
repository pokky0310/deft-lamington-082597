"""Combine actual browser captures; no generated/synthetic image content."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

base=Path('residence-qa86')
paths=[base/'terrace_before89.png',base/'terrace_after89.png']
images=[Image.open(p).convert('RGB') for p in paths]
width=max(im.width for im in images)
height=max(im.height for im in images)
margin=24
board=Image.new('RGB',(2*width+3*margin,height+132),(18,27,35))
draw=ImageDraw.Draw(board)
def font(size):
    try:return ImageFont.truetype('DejaVuSans.ttf',size)
    except OSError:return ImageFont.load_default()
draw.text((margin,20),'WORLD159 / STAGE89  |  ACTUAL WEBGL CAMERA REVIEW',font=font(28),fill='white')
draw.text((margin,58),'Same avatar, position and camera. Original leaves only; no generated imagery.',font=font(18),fill=(158,193,214))
for i,(im,label) in enumerate(zip(images,['BEFORE: ORIGINAL FOLIAGE','AFTER: CAMERA-ONLY LEAF FADE'])):
    x=margin+i*(width+margin)
    draw.text((x,92),label,font=font(22),fill='white')
    board.paste(im,(x,122))
board.save(base/'stage89-camera-review.jpg',quality=94,subsampling=0)
