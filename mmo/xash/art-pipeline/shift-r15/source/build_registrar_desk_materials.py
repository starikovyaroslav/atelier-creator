from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,hashlib,argparse
parser=argparse.ArgumentParser();parser.add_argument('--materials',type=Path,default=Path('../hive-r14/assets/kit'));parser.add_argument('--out',type=Path,default=Path('desk'));args=parser.parse_args();p=args.materials;o=args.out;o.mkdir(exist_ok=True,parents=True);sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
names=[]
for src,name in [('iron','iron'),('bronze','bronze'),('ceramic','dark')]:
 im=Image.open(p/(src+'.png')).convert('RGB').resize((256,256),Image.Resampling.LANCZOS)
 if name=='dark':im=Image.fromarray(np.uint8(np.clip(np.array(im)*.48,0,255)))
 im.save(o/(name+'.png'));names.append(name)
# Original typographic hierarchy: existing wayfinding remains recognizable.
w,h=512,256;yy,xx=np.mgrid[:h,:w];patina=3*np.sin(xx*.09+yy*.05)+2*np.sin(yy*.14-xx*.04);bg=np.uint8(np.clip(np.array([30,35,35])+patina[...,None],0,255));im=Image.fromarray(bg);d=ImageDraw.Draw(im);fg=(212,171,94);outline=(116,92,58);bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
d.rectangle((6,6,w-7,h-7),outline=fg,width=3);d.rectangle((14,14,w-15,h-15),outline=outline,width=2)
d.text((w/2,26),'ОКНО VII',font=ImageFont.truetype(bold,68),anchor='mt',fill=fg)
d.line((38,132,w-38,132),fill=outline,width=2)
d.text((w/2,151),'РЕГИСТРАЦИЯ',font=ImageFont.truetype(bold,31),anchor='mt',fill=(231,219,185))
d.text((w/2,208),'НАРЯДЫ  •  УЧЁТ СМЕНЫ',font=ImageFont.truetype(mono,17),anchor='mt',fill=(184,172,146))
im.save(o/'sign.png');names.append('sign')
# Ledger/paper original ruled archive record, tiny text intentionally functional
# at up-close desktop viewing, not a new readable quest object.
w=h=256;yy,xx=np.mgrid[:h,:w];noise=2*np.sin(xx*.22+yy*.17)+3*np.sin(yy*.07-xx*.13);im=Image.fromarray(np.uint8(np.clip(np.array([173,163,129])+noise[...,None],0,255)));d=ImageDraw.Draw(im)
d.rectangle((7,7,248,248),outline=(93,79,58),width=2);d.text((128,13),'НАРЯД VII',font=ImageFont.truetype(bold,26),anchor='mt',fill=(67,56,41))
for j in range(62,226,19):
 d.line((15,j,241,j),fill=(117,105,80),width=1);d.text((22,j-13),f'0{740+(j-62)//19}',font=ImageFont.truetype(mono,11),fill=(82,73,55))
d.rectangle((168,185,232,232),outline=(132,49,42),width=3);d.text((200,197),'VII',font=ImageFont.truetype(bold,19),anchor='mt',fill=(132,49,42))
im.save(o/'paper.png');names.append('paper')
(o/'material.proof.json').write_text(json.dumps({'status':'original-registrar-typography-and-CC0-derived-materials','source':{n:sha(p/(n+'.png')) for n in ['iron','bronze','ceramic']},'materials':[{'id':n,'sha256':sha(o/(n+'.png'))} for n in names]},indent=2)+'\n')
