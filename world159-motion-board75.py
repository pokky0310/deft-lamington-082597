from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import json
src=Path('residence-qa48')
report=json.loads((src/'report.json').read_text())['report']
rows={r['name']:r for r in report['motion72']}
names=['motion_hud','motion_idle','motion_walk_1','motion_walk_2','motion_run_1','motion_run_2','motion_jump_1','motion_jump_2','motion_land','motion_running_jump','motion_running_land','motion_running_crouch','motion_running_recover','motion_crouch','motion_crouch_walk','motion_crouch_stop','motion_stand','motion_prone','motion_crawl_1','motion_crawl_2','motion_crawl_stop','motion_recover']
labels=['Live mobile HUD','Idle','Walk / A','Walk / B','Run / A','Run / B','Jump / takeoff','Jump / air','Landing','Running jump','Running landing','Running crouch','Running recovery','Crouch','Crouch walk','Crouch stop','Stand','Prone','Crawl / A','Crawl / B','Crawl stop','Recover']
w,h=640,320
cols=3
board=Image.new('RGB',(cols*w,110+((len(names)+cols-1)//cols)*h),(16,24,31))
d=ImageDraw.Draw(board)
try:
 title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',33)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
except OSError: title=font=ImageFont.load_default()
d.text((24,16),'WORLD159 / STAGE 75  -  LIVE 3D MOTION',font=title,fill='white')
d.text((25,61),'Actual browser WebGL + gameplay step, 60 Hz test input. Not generated concept art.',font=font,fill='#a9c9c8')
for i,(name,label) in enumerate(zip(names,labels)):
 im=Image.open(src/(name+'.png')).convert('RGB')
 x=(i%cols)*w;y=110+(i//cols)*h
 im.thumbnail((w-16,h-50),Image.Resampling.LANCZOS)
 board.paste(im,(x+(w-im.width)//2,y+3))
 r=rows.get(name)
 suffix=(' | %.2f m/s | height %.2f m'%(r['speed'],r['height'])) if r else ''
 d.text((x+12,y+h-39),label+suffix,font=font,fill='white')
board.save(src/'motion75_board.jpg',quality=91,optimize=True)
out=Path('_site/world159-motion75.jpg')
board.save(out,quality=91,optimize=True)
