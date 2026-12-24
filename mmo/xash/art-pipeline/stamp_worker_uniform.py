"""Original project icon on the actual worker apron texture, a small
administrative badge, not a newly generated outfit or third-party logo.
UV placement checked against the captured chest vertices (u~.20,v~.78).
Texture source retained separately; only the candidate gets the badge."""
from pathlib import Path
import argparse,hashlib,json
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('icon',type=Path);p.add_argument('output',type=Path);p.add_argument('--serial',default='VII-042');p.add_argument('--back',action='store_true');a=p.parse_args()
raw=Image.open(a.source).convert('RGBA');assert raw.size==(512,512)
icon=Image.open(a.icon).convert('RGBA');icon.thumbnail((45,24),Image.Resampling.LANCZOS)
# UV in original GL texture: v origin bottom. Upper green bib, not the shirt.
x,y=105,111
patch=Image.new('RGBA',(56,42),(43,49,38,235));d=ImageDraw.Draw(patch);d.rectangle((1,1,54,40),outline=(122,108,71,255),width=1)
patch.alpha_composite(icon,((56-icon.width)//2,3))
d.text((28,31),a.serial,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',10),fill=(195,177,127,255),anchor='mm')
raw.alpha_composite(patch,(x-28,y-21))
if a.back:
 # Back is the right-half atlas island. Keep the garment weave, overlay
 # the existing original sign artwork like a worn factory stencil.
 icon2=Image.open(a.icon).convert('RGBA');icon2.thumbnail((78,38),Image.Resampling.LANCZOS)
 mark=Image.new('RGBA',(92,59),(0,0,0,0));draw=ImageDraw.Draw(mark)
 draw.rounded_rectangle((2,2,89,56),radius=3,outline=(172,150,96,210),width=2)
 mark.alpha_composite(icon2,((92-icon2.width)//2,4))
 draw.text((46,45),a.serial,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13),fill=(195,177,127,230),anchor='mm')
 raw.alpha_composite(mark,(388-46,191-29))
raw.save(a.output)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
print(json.dumps({'source':sha(a.source),'icon':sha(a.icon),'output':sha(a.output),'uvCenter':[x/512,1-y/512],'backUvCenter':[388/512,1-191/512] if a.back else None,'serial':a.serial}))
