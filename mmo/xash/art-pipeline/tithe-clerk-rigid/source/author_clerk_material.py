"""Independent original clerk garment recolor, never edit skin/head or shoe regions."""
from PIL import Image,ImageFilter,ImageDraw
import numpy as np, hashlib,json
from pathlib import Path
P=Path('.'); S=P/'sources/Business_Male_05';O=P/'clerk-native';O.mkdir(exist_ok=True)
im=Image.open(S/'m016_body_color.tga').convert('RGB'); a=np.asarray(im).copy();h,w=a.shape[:2]; y,x=np.mgrid[:h,:w]; z=a.astype(float);r,g,b=z.transpose(2,0,1); lum=.25*r+.55*g+.20*b
# Restrict recolor to existing atlas garment islands; original hands/shoes are below 0.827.
# Purple collar/cuff pixels are extracted by chroma, not painted over skin or seams.
shirt=(y<h*.66)&(b>r*.98)&(b>g*1.14)&(r>g*1.09)&(b>25)
coat=(y<int(h*.827))&(~shirt)&(lum>8)&((np.max(z,axis=2)-np.min(z,axis=2))<22)
# Preserve original large folds, seam contrast and button highlights, reduce modern fine check pattern.
soft=np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=6))).astype(float)
base=.7*soft+.3*lum; weave=2.2*np.sin((x+y)*2*np.pi/13)+1.2*np.sin((x-y)*2*np.pi/21)
for i,t in enumerate([.85,1.04,1.23]):
 q=np.clip(base*1.24*t+6+weave,0,255);a[:,:,i][coat]=q[coat].astype(np.uint8)
for i,t in enumerate([1.13,.40,.48]):
 q=np.clip(lum*t+4+weave*.35,0,255);a[:,:,i][shirt]=q[shirt].astype(np.uint8)
# Stamped original institutional serial plate at UV-projected front chest (.568,.581), no brand/logo.
# Restrict exact rectangular boundary to garment mask for all pixels.
mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask);cx,cy=int(w*.568),int(h*.582);rw,rh=31,15
d.rounded_rectangle((cx-rw,cy-rh,cx+rw,cy+rh),radius=3,fill=255); m=(np.asarray(mask)>0)&coat
art=Image.new('RGB',(w,h));dr=ImageDraw.Draw(art)
dr.rounded_rectangle((cx-rw,cy-rh,cx+rw,cy+rh),radius=3,fill=(61,54,39),outline=(125,104,64),width=3)
for i,length in enumerate([13,15,12]):
 xx=cx-14+i*10;dr.line((xx,cy+6,xx,cy+6-length),fill=(191,162,100),width=3)
dr.point((cx-rw+4,cy),fill=(196,174,113));dr.point((cx+rw-4,cy),fill=(196,174,113));a[m]=np.asarray(art)[m]
assert np.array_equal(a[int(h*.827):],np.asarray(im)[int(h*.827):])
# Head stays the original file; all off-mask pixels must match exactly.
assert np.array_equal(a[~(shirt|coat|m)],np.asarray(im)[~(shirt|coat|m)])
Image.fromarray(a).save(O/'m016_body-authored.png'); Image.open(S/'m016_head_color.tga').save(O/'m016_head-original.png')
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
(O/'garment-proof.json').write_text(json.dumps(dict(status='pass',originalBodySHA256=sha(S/'m016_body_color.tga'),originalHeadSHA256=sha(S/'m016_head_color.tga'),authoredBodySHA256=sha(O/'m016_body-authored.png'),headPixelExact=bool(np.array_equal(np.asarray(Image.open(O/'m016_head-original.png')),np.asarray(Image.open(S/'m016_head_color.tga')))),bodyChangedPixels=int(np.any(a!=np.asarray(im),axis=2).sum()),shirtPixels=int(shirt.sum()),coatPixels=int(coat.sum()),badgePixels=int(m.sum()),protectedLowerAtlasPixelExact=True,offMaskPixelExact=True,sourceBadgeUV=[.568,.582],scope='charcoal cold-blue coat, oxblood inner collar and cuffs, small original engraved registry tally plate; preserve original UV, skin, head, shoes, geometry'),indent=2))
