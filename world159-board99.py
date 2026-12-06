from pathlib import Path
from PIL import Image,ImageDraw
root=Path('residence-qa99')
shots=sorted(root.glob('*.png'))
if shots:
    w,h=720,490
    im=Image.new('RGB',(w*3,70+h*((len(shots)+2)//3)),('#14212b'));d=ImageDraw.Draw(im)
    d.text((18,24),'WORLD159 STAGE100 | ACTUAL WEBGL LOCATION + CONTROL SURVEY | NO GENERATED IMAGERY',fill='white')
    for i,p in enumerate(shots):
        x=i%3*w;y=70+i//3*h;d.text((x+12,y+12),p.stem,fill='white')
        source=Image.open(p).convert('RGB');source.thumbnail((w-24,h-48));im.paste(source,(x+12,y+35))
    im.save(root/'stage100-actual-location-review.jpg',quality=92)
