"""Actual WebGL ascent captures, assembled without generated imagery."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path("residence-qa86")
names=[("lift_low90","01 UNDERGROUND"),("lift_mid90","02 ASCENDING"),("lift_surface90","03 RING / SURFACE"),("lift_exit90","04 OUTSIDE WORLD"),("link90","05 PHYSICAL VEHICLE CONNECTION")]
imgs=[(Image.open(base/(n+".png")).convert("RGB"),label) for n,label in names if (base/(n+".png")).exists()]
if not imgs:raise SystemExit("No actual browser captures")
w,h=imgs[0][0].size;m=20
board=Image.new("RGB",(2*w+3*m,112+((len(imgs)+1)//2)*(h+64)),(21,30,40))
draw=ImageDraw.Draw(board)
font=lambda n:ImageFont.truetype("DejaVuSans.ttf",n)
draw.text((m,22),"WORLD159 / STAGE90  |  ONE WORLD / ACTUAL WEBGL",font=font(29),fill="white")
draw.text((m,65),"Continuous exterior lift and physical tunnel. Actual camera renders.",font=font(20),fill=(180,210,225))
for i,(im,label) in enumerate(imgs):
 x=m+(i%2)*(w+m);y=112+(i//2)*(h+64)
 draw.text((x,y),label,font=font(23),fill="white");board.paste(im,(x,y+33))
board.save(base/"stage90-lift-review.jpg",quality=94,subsampling=0)
