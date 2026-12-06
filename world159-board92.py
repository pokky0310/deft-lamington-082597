"""Actual browser output only: stage91 lift and pointer review."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
base=Path('residence-qa86')
names=[('lift_low90','01 B1'),('lift_mid90','02 ASCENT'),('lift_surface90','03 SURFACE'),('lift_exit90','04 CITY'),('link90','05 CONNECTION'),('garageVehicle91_before','06 GARAGE / BEFORE'),('garageVehicle91_after','07 GARAGE / DRAG'),('liftControl91_before','08 SHAFT / BEFORE'),('liftControl91_after','09 SHAFT / DRAG')]
w,h,m=1000,650,24
board=Image.new('RGB',(3*w+4*m,3*(h+53)+136),'#151d28');d=ImageDraw.Draw(board)
font=lambda n:ImageFont.truetype('DejaVuSans.ttf',n)
d.text((m,18),'WORLD159 / STAGE92   |   ACTUAL WEBGL AND REAL POINTER INPUT',font=font(34),fill='white')
d.text((m,65),'Actual terrain geometry aperture and vehicle sightline. Missing captures marked.',font=font(24),fill='#b0ccdc')
for i,(name,label) in enumerate(names):
 x=m+(i%3)*(w+m);y=110+(i//3)*(h+53)
 d.text((x,y),label,font=font(24),fill='white')
 p=base/(name+'.png')
 if p.exists():board.paste(ImageOps.contain(Image.open(p).convert('RGB'),(w,h)),(x,y+36))
 else:d.text((x+30,y+180),'NOT CAPTURED',font=font(36),fill='#ef9d72')
board.save(base/'stage92-actual-aperture-review.jpg',quality=93,subsampling=0)
