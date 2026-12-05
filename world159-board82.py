from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import json
p=Path("residence-qa48")
names=[("passage82_entry_out","01  ENTRY / OUT"),("passage82_entry_in","02  ENTRY / IN"),("passage82_terrace_out","03  TERRACE / OUT"),("passage82_terrace_in","04  TERRACE / IN"),("motion_running_jump","05  RUNNING JUMP"),("interior81_living_after","06  RESIDENCE MATERIALS"),("lift82_0","07  LIFT / START"),("lift82_2","08  LIFT / TRAVEL")]
found=[(p/(n+".png"),label) for n,label in names if (p/(n+".png")).is_file()]
if not found: raise SystemExit("No actual rendered frames")
w,h=1280,720
out=Image.new("RGB",(2*w+48,96+((len(found)+1)//2)*(h+64)), "#101821")
d=ImageDraw.Draw(out)
try: font=ImageFont.truetype("DejaVuSans.ttf",30); small=ImageFont.truetype("DejaVuSans.ttf",23)
except OSError: font=small=ImageFont.load_default()
d.text((16,20),"WORLD159 / STAGE 82 — ACTUAL WEBGL CAPTURE",font=font,fill="#e6edf5")
for i,(path,label) in enumerate(found):
 x=16+(i%2)*(w+16); y=76+(i//2)*(h+64)
 src=Image.open(path).convert("RGB")
 frame=ImageOps.contain(src,(w,h))
 out.paste(frame,(x+(w-frame.width)//2,y+(h-frame.height)//2))
 d.text((x,y+h+10),label,font=small,fill="#e6edf5")
out.save(p/"WORLD159_Stage82_actual_review.jpg",quality=94,subsampling=0)
