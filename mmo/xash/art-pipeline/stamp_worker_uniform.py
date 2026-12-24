"""Original project icon on the actual worker apron texture, a small
administrative badge, not a newly generated outfit or third-party logo.
UV placement checked against the captured chest vertices (u~.20,v~.78).
Texture source retained separately; only the candidate gets the badge."""
from pathlib import Path
import argparse,hashlib,json
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('icon',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
raw=Image.open(a.source).convert('RGBA');assert raw.size==(512,512)
icon=Image.open(a.icon).convert('RGBA');icon.thumbnail((45,24),Image.Resampling.LANCZOS)
# UV in original GL texture: v origin bottom. Upper green bib, not the shirt.
x,y=105,111
patch=Image.new('RGBA',(56,42),(43,49,38,235));d=ImageDraw.Draw(patch);d.rectangle((1,1,54,40),outline=(122,108,71,255),width=1)
patch.alpha_composite(icon,((56-icon.width)//2,3))
d.text((28,31),'VII-042',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',10),fill=(195,177,127,255),anchor='mm')
raw.alpha_composite(patch,(x-28,y-21));raw.save(a.output)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
print(json.dumps({'source':sha(a.source),'icon':sha(a.icon),'output':sha(a.output),'uvCenter':[x/512,1-y/512]}))
