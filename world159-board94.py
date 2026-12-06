"""Contact sheet of actual browser frames; missing captures remain explicit."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

d = Path("residence-qa94")
if not d.exists():
    raise SystemExit(0)
names = [('01_boot_B1','01 B1 / ACTUAL BOOT'),('02_terminal_open','02 TERMINAL / REAL F'),('03_walk_to_car','03 WALK TO CAR'),('04_ride','04 RIDE / REAL CLICK'),('05_connection_start','05 CONNECTION START'),('06_connection_mid','06 CONNECTION MID'),('07_ascent_mid','07 SHAFT ASCENT'),('08_surface','08 SURFACE / SAME WORLD')]
w,h=720,500
canvas=Image.new('RGB',(w*2+30,h*4+80),'#111923');draw=ImageDraw.Draw(canvas)
try:
    title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
    label=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
except OSError:
    title=label=ImageFont.load_default()
draw.text((15,10),'WORLD159 STAGE94 / LIVE START & DEPARTURE',font=title,fill='white')
draw.text((15,43),'Actual WebGL + real keyboard/mouse. Missing frames are not fabricated.',font=label,fill='#bcc8d4')
for i,(name,caption) in enumerate(names):
    x=10+(i%2)*(w+10);y=75+(i//2)*h
    draw.text((x,y),caption,font=label,fill='white');p=d/(name+'.png')
    if p.is_file():
        im=Image.open(p).convert('RGB');im.thumbnail((w,h-30));canvas.paste(im,(x+(w-im.width)//2,y+25))
    else:
        draw.rectangle((x,y+25,x+w,y+h-10),fill='#223040');draw.text((x+20,y+50),'NOT CAPTURED / NOT VERIFIED',font=label,fill='#d0a060')
canvas.save(d/'stage94-actual-start-flow.jpg',quality=93)
