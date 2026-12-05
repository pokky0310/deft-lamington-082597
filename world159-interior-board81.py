from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops
import json
src=Path('residence-qa48')
report=json.loads((src/'interior81-report.json').read_text())['report']['home71']['interior81']
w,h=1120,560
board=Image.new('RGB',(2*w,3*h+110),(17,25,31))
d=ImageDraw.Draw(board)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
d.text((24,18),'WORLD159 / STAGE 81 - ACTUAL INTERIOR QA',font=title,fill='white')
d.text((24,64),'Same scene, camera and resolution. Left: new surface detail OFF | Right: ON',font=font,fill='#b4c8cc')
for i,name in enumerate(['living','study','bedroom']):
 a,b=[Image.open(src/f'interior81_{name}_{suffix}.png').convert('RGB') for suffix in ['before','after']]
 assert a.size==b.size, (name,a.size,b.size)
 diff=ImageChops.difference(a,b)
 print(name,'buffer',a.size,'image difference',diff.getbbox())
 for j,im in enumerate([a,b]):
  original=im.size
  im.thumbnail((w-18,h-54),Image.Resampling.LANCZOS)
  x=j*w;y=110+i*h
  board.paste(im,(x+(w-im.width)//2,y+4))
  d.text((x+12,y+h-40),f'{name.upper()} | {"detail ON" if j else "detail OFF"} | {original[0]}x{original[1]}',font=font,fill='white')
board.save(src/'interior81_comparison.jpg',quality=93,optimize=True)
if Path('_site').is_dir():board.save('_site/world159-interior81.jpg',quality=93,optimize=True)
