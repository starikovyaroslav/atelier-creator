"""Original source-integrated V4 atlas. Native palette only. Exact original skin RGB.
No imported game art; MIT base source texture, newly authored foundry motifs."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent;O=R/'model-v4';O.mkdir(exist_ok=True);S=R.parent/'hive-r16/ivo/native';rng=np.random.default_rng(242);src=np.array(Image.open(S/'m103_body.png').convert('RGB'));y,x=np.mgrid[:512,:512];a=src.astype(float);lum=a@np.array([.299,.587,.114]);valid=lum>26
skin=((x<138)|(x>374))&(y>=310);mask=valid&~skin
red=(a[:,:,0]-a[:,:,1]>7)&(a[:,:,0]-a[:,:,2]>8)&mask
shirt=mask&~red&(y<410)&(lum>65)
# Deep slate greasy canvas lower, oxide-brown visible bib. Existing folds retained.
bib=red&(x>=165)&(x<=353)&((y>=295)&(y<=412)|(y>=15)&(y<140));trouser=red&~bib
for selected,mean,base,contrast in [(trouser,55,[48,55,52],.78),(bib,55,[83,57,42],.9),(shirt,110,[77,87,82],.72)]:a[selected]=np.array(base)+(lum[selected]-mean)[:,None]*contrast
weave=(np.sin(x*2.4+y*.2)+np.sin(y*2.1))*1.15+rng.normal(0,.9,(512,512));a[red|shirt]+=weave[red|shirt,None]
# Toe and heel leather source islands, never hand/skin: dark worn material preserves all folds.
boots=mask&(y>=425)&(x>138)&(x<375)&(lum>42);a[boots]=[49,54,51]+(lum[boots]-100)[:,None]*.72
# Foreman-style protective shoulder yokes, rough leather-grey with worn oxide safety hems. Each sleeve island is identified from source UV/3D triangles.
shoulder=((x<140)|(x>374))&(y>=222)&(y<=265)&shirt
cuff=((x<140)|(x>374))&(y>=297)&(y<=307)&shirt
for selected,base,mean in [(shoulder,[51,61,59],110),(cuff,[133,100,56],110)]:a[selected]=np.array(base)+(lum[selected]-mean)[:,None]*.65+weave[selected,None]
# Actual shoe side islands include inner edge bands x138-183 and x296-375, y>415. Dark leather and toe cap.
shoe=mask&(y>=430)&(((x>=138)&(x<=183))|((x>=297)&(x<=373)))&(lum>42);a[shoe]=[43,49,46]+(lum[shoe]-100)[:,None]*.76
out=np.clip(a,0,255).astype('uint8');im=Image.fromarray(out);d=ImageDraw.Draw(im);f=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
# Front bib is x190..323 y330..400 per native source triangulation. Purposeful foundry coat:
# stamped brass service tab above existing pouch, seam reinforcement, contrast woven central closure.
d.rounded_rectangle((226,329,287,354),radius=2,fill=(38,43,40),outline=(122,105,75),width=2);d.text((232,331),'VII - F07',font=f(10),fill=(186,155,96))
d.line((210,352,209,387),fill=(122,94,59),width=2);d.line((304,352,304,387),fill=(122,94,59),width=2)
d.line((214,389,299,389),fill=(134,101,64),width=2)
for xx in range(216,300,5):d.line((xx,392,xx+2,392),fill=(164,130,83),width=1)
# Wide back upper torso is x170–341 y26–137, source garment. Large identifier and safety stripe.
badge=Image.new('RGB',(73,52),(49,52,43));bd=ImageDraw.Draw(badge);bd.rounded_rectangle((0,0,72,51),radius=3,fill=(49,52,43),outline=(132,109,73),width=2);bd.text((17,2),'VII',font=f(22),fill=(181,150,96));bd.text((8,29),'FOUNDRY',font=f(11),fill=(171,145,95));im.paste(badge.rotate(180),(220,54));d.line((202,114,307,114),fill=(126,89,49),width=3)
# Source straps are near center torso x186/322, only apply texture via existing garment mask.
a=np.array(im).astype(float);new=(np.abs(a-out.astype(float)).sum(2)>0)&red;a[~new]=out[~new];a[new]+=rng.normal(0,1.6,(512,512))[new,None];a=np.clip(a,0,255).astype('uint8');assert np.array_equal(a[skin],src[skin]);Image.fromarray(a).save(O/'m103_body.png')
s=np.array(Image.open(S/'m103_helmet.png').convert('RGB'));h,w=s.shape[:2];yy,xx=np.mgrid[:h,:w];f0=s.astype(float);l=f0@np.array([.299,.587,.114]);metal=l>48;f0[metal]=[57,70,68]+(l[metal]-95)[:,None]*.72;stripe=metal&(xx>303)&(xx<355);f0[stripe]=[112,83,48]+(l[stripe]-95)[:,None]*.78
# Narrow worn edge highlights on existing stripe. Preserve original dark underside.
rim=metal&(yy>int(h*.78))&~stripe;f0[rim]=[85,64,42]+(l[rim]-95)[:,None]*.68;f0[metal]+=rng.normal(0,1.1,l.shape)[metal,None];Image.fromarray(np.clip(f0,0,255).astype('uint8')).save(O/'m103_helmet.png')
# Dark waxed tool harness, remove old Rocketbox printed ruler label in favor of neutral original foundry stencil.
s=np.array(Image.open(S/'m103_tools.png').convert('RGB'));a=s.astype(float);l=a@np.array([.299,.587,.114]);valid=l>28;a[valid]=[61,62,52]+(l[valid]-70)[:,None]*.8;a[valid]+=rng.normal(0,1.2,l.shape)[valid,None];im=Image.fromarray(np.clip(a,0,255).astype('uint8'));d=ImageDraw.Draw(im);d.rectangle((50,389,141,427),fill=(82,79,62));d.text((58,391),'FOUNDRY',font=f(10),fill=(165,142,91));d.text((59,407),'VII / 07',font=f(12),fill=(163,143,94));im.save(O/'m103_tools.png')

# Original cap fittings: forged brass badge, dark side cooling vent ribs, scratched metal. Each plate uses separate native atlas zone.
y,x=np.mgrid[:256,:256];n=rng.normal(0,2.5,(256,256));a=np.zeros((256,256,3))+np.array([78,68,48]);a+=n[...,None];im=Image.fromarray(np.clip(a,0,255).astype('uint8'));d=ImageDraw.Draw(im);d.rounded_rectangle((13,16,120,240),radius=10,fill=(93,75,46),outline=(154,126,77),width=6);d.rounded_rectangle((25,42,108,213),radius=7,fill=(50,56,51),outline=(35,39,36),width=4);d.text((37,66),'VII',font=f(42),fill=(191,158,92));d.text((35,120),'F-07',font=f(22),fill=(175,145,83));d.line((38,164,94,164),fill=(121,104,67),width=3);d.rounded_rectangle((140,16,242,240),radius=8,fill=(60,68,62),outline=(133,111,69),width=5);
for yy in (55,96,137,178):
 d.rounded_rectangle((154,yy,228,yy+22),radius=3,fill=(28,36,34),outline=(111,102,69),width=3)
for X in (21,112,149,233):
 for Y in (27,229):d.ellipse((X-4,Y-4,X+4,Y+4),fill=(167,139,82),outline=(60,51,35))
a=np.array(im).astype(float);a+=rng.normal(0,2.1,(256,256))[...,None];Image.fromarray(np.clip(a,0,255).astype('uint8')).save(O/'r24_ivo_capfit.png')
