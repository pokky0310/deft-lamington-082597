from PIL import Image,ImageDraw,ImageFont
import json,math,sys
from pathlib import Path
base=Path('U06-native-work')
d=json.loads((base/'unity/Assets/Resources/World159/U06/traffic.json').read_text())
oracle=json.loads((base/'oracle.json').read_text())
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
bold='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def F(n,b=False):return ImageFont.truetype(bold if b else font,n,index=0)
W,H=1600,970
im=Image.new('RGB',(W,H),'#0d1920');g=ImageDraw.Draw(im)
g.text((40,27),'WORLD159  /  U06',font=F(31,True),fill='#eff7f3')
g.text((40,72),'元の市街地データ・交通ルートの検証',font=F(22),fill='#b4cbbb')
g.text((1560,36),'STAGE 207  →  UNITY',font=F(18,True),fill='#86d6bc',anchor='ra')
g.text((1560,76),'実データ可視化（Unity実機の画面ではありません）',font=F(16),fill='#9bb4bc',anchor='ra')
def panel(rect,title,bounds,west=False):
 x,y,w,h=rect
 g.rounded_rectangle((x,y,x+w,y+h),radius=12,fill='#172b32',outline='#3b5157',width=2)
 g.text((x+18,y+12),title,font=F(21,True),fill='#e4f4f2')
 l,t,r,b=bounds
 ww,hh=w-30,h-63
 scale=min(ww/(r-l),hh/(b-t));ox=(l+r)/2;oz=(t+b)/2
 tile=Image.new('RGB',(ww,hh),'#263b3e');dr=ImageDraw.Draw(tile)
 def P(a,z):return (ww/2+(a-ox)*scale,hh/2+(z-oz)*scale)
 shore=[P(p['x'],p['z']) for p in d['map']['shore']]
 if shore:dr.polygon([(shore[0][0],hh),*shore,(shore[-1][0],hh)],fill='#1a324d');dr.line(shore,fill='#6fa4ab',width=2)
 colors={'house':'#788a81','shop':'#b28e58','park':'#577b61','parking':'#5f6f79','factory':'#a87862','store':'#55a886'}
 for p in d['map']['plots']:
  if p['w']<=0 or p['d']<=0:continue
  a=P(p['x']-p['w']/2,p['z']-p['d']/2);b=P(p['x']+p['w']/2,p['z']+p['d']/2)
  dr.rectangle([a,b],fill=colors.get(p.get('kind'),'#71817a'))
 for road in d['map']['roads']:
  ps=[P(p['x'],p['z']) for p in road['points']]
  if len(ps)>1:dr.line(ps,fill='#c2d0cb',width=max(1,round(road['width']*scale*.59)),joint='curve')
 if west:
  for route in d['routes'][:12]:
   dr.line([P(p['x'],p['z']) for p in route['points']],fill='#4fe1c3',width=2,joint='curve')
  for route in d['routes'][:12]:
   for stop in route['stops']:
    for a,b in zip(route['points'],route['points'][1:]):
     if a['s']<=stop['s']<=b['s']:
      f=(stop['s']-a['s'])/(b['s']-a['s']);q=P(a['x']+(b['x']-a['x'])*f,a['z']+(b['z']-a['z'])*f)
      dr.ellipse((q[0]-3,q[1]-3,q[0]+3,q[1]+3),fill='#f4ad52');break
 # Real JS simulation snapshot at 12.1 sec (18-car oracle)
 if west:
  frame=next(f for f in oracle[0]['frames'] if f['i']==120)
  for i,car in enumerate(frame['cars']):
   q=P(car[2],car[3]);a=car[4];dx=math.sin(a)*5;dy=math.cos(a)*5
   dr.line((q[0]-dx,q[1]-dy,q[0]+dx,q[1]+dy),fill='#ffe68f',width=5)
   dr.ellipse((q[0]-2,q[1]-2,q[0]+2,q[1]+2),fill='white')
 for signal in d['signals']:
  q=P(signal['x'],signal['z'])
  if not (8<q[0]<ww-8 and 8<q[1]<hh-8):continue
  dr.ellipse((q[0]-6,q[1]-6,q[0]+6,q[1]+6),fill='#f46d5b',outline='#ffffff',width=1)
  if west:dr.text((q[0]+8,q[1]-13),str(signal['id']+1),font=F(15,True),fill='white',stroke_width=2,stroke_fill='#263b3e')
 if not west:
  for m in d['map']['markers']:
   if m['id'] not in ['cliff-residence','store','factory','opera','cave','inferno-city']:continue
   q=P(m['x'],m['z']);dr.ellipse((q[0]-7,q[1]-7,q[0]+7,q[1]+7),fill='#ace7df',outline='#152d33',width=2)
   dr.text((q[0]+9,q[1]-9),m.get('label',''),font=F(15,True),fill='#dcfff8',stroke_width=2,stroke_fill='#263b3e')
 dr.text((12,7),'N ↑',font=F(17,True),fill='white')
 im.paste(tile,(x+15,y+48))
panel((40,130,850,681),'全体マップ  ·  原本道路 283本',(-2600,-1870,3250,1800))
panel((910,130,650,681),'西地区  ·  走行ルートと信号',(-710,-125,-255,495),True)
# bottom data tiles
items=[('16','走行ルート'),('150','車両枠 / 既定18台'),('10','信号 / 28方向'),('19','補修した停止線接続')]
for i,(value,caption) in enumerate(items):
 x=40+i*385
 g.rounded_rectangle((x,833,x+365,927),radius=10,fill='#162930',outline='#314851')
 g.text((x+16,842),value,font=F(34,True),fill='#91e5ca')
 g.text((x+116,864),caption,font=F(17),fill='#e0eceb')
g.text((40,940),'凡例：白＝道路　水色＝車両ルート　赤＝信号　橙＝補修した停止線　黄＝元のJS走行結果（12.1秒時点）',font=F(15),fill='#a8c2c3')
im.save('/mnt/data/WORLD159_U06_TRAFFIC_MAP_QA.png',optimize=True)
