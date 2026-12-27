"""Original deterministic organic sandstone megafauna material maps. No external art."""
from pathlib import Path
from PIL import Image
import numpy as np
D=Path(__file__).resolve().parents[1]/'maps';D.mkdir(exist_ok=True)
for mode,name,size in [(0,'hide',(512,512)),(1,'scute',(512,512)),(2,'collar',(512,256)),(3,'throat',(512,512)),(4,'lip',(512,256)),(5,'tooth',(128,256)),(6,'jaw',(512,512))]:
 w,h=size; y,x=np.mgrid[:h,:w];u=x/w;v=y/h;a=u*np.pi*2;r=np.random.default_rng(57003+mode)
 def noise(n):
  g=r.normal(0,1,(n,n)).astype('f');g=np.pad(g,((1,1),(1,1)),mode='wrap');return np.array(Image.fromarray(g).resize((w,h),Image.Resampling.BICUBIC))
 coarse=noise(6);medium=noise(21);fine=noise(79);micro=r.normal(0,1,(h,w));long=np.sin(a*17+np.sin(v*23)*1.65+coarse*.8);scar=np.sin(a*71+np.sin(v*8)*2.3+medium*.3)
 if mode in (0,1,2):
  # Intermittent branching grooves, long folded scarring; avoid perfect periodic bands.
  wave=np.sin(a*(19 if mode!=2 else 27)+np.sin(v*15+a*3)*1.6+.35*medium)
  grooves=np.exp(-((wave)/(.25 if mode==2 else .19))**2)*(.48+.52*np.clip(medium+.6,0,1))
  bands=np.sin(v*(31 if mode==2 else 17)+.84*np.sin(a*5)+coarse*.7)
  pock=np.maximum(0,fine-1.16)**1.3
  if mode==0:base=np.array([135,95,64]);tone=8*coarse+8*medium+6*fine+2.5*micro+7*bands+3.5*long-28*grooves-5*pock
  if mode==1:base=np.array([153,109,70]);tone=9*coarse+9*medium+5*fine+2*micro+6*bands+3.5*scar-36*grooves-4*pock
  if mode==2:base=np.array([106,69,45]);tone=7*coarse+8*medium+3*fine+2*micro+7*bands-30*grooves
  rgb=base+tone[...,None]*[1,.83,.64];height=np.clip(144+tone*2,0,255)
 elif mode==3:
  # Subtle damp folds and fine radial veins, deep toward lower gullet.
  c=13*coarse+7*medium+3*fine+2*micro+7*np.sin(v*49+np.sin(a*8)*1.0)-11*np.exp(-(np.sin(a*14+v*7)/.20)**2)
  rgb=np.array([115,60,43])+c[...,None]*[1,.58,.47];rgb*= (1-.30*v)[...,None];height=145+c*2
 elif mode==4:
  wound=np.exp(-((np.sin(v*24+1.15*np.sin(a*11)+coarse*.5))/.25)**2)
  c=10*coarse+9*medium+5*fine+2*micro+13*np.sin(v*24+np.sin(a*11))-30*wound
  rgb=np.array([111,58,37])+c[...,None]*[1,.62,.50];height=140+c*2
 elif mode==6:
  # Weathered jaw armor: alternating thick concentric ridges, branching
  # erosion scars and deep microfissures; same warm mineral hue as body.
  ring=np.sin(v*43+1.2*np.sin(a*7)+.75*coarse);fiss=np.exp(-((np.sin(a*25+v*11+medium*.65))/.18)**2);deep=np.exp(-(ring/.22)**2);mottle=np.maximum(0,medium-.2);tone=15*coarse+12*medium+6*fine+2.6*micro+10*ring-37*deep-22*fiss+8*mottle
  rgb=np.array([131,88,53])+tone[...,None]*[1,.78,.56];height=145+tone*2
 else:
  # Ivory teeth with edge enamel streaks and amber root discoloration.
  c=5*coarse+4*medium+2*fine+1.4*micro+5*np.sin(a*15+v*4)+27*(1-v)**1.4
  rgb=np.array([196,159,106])+c[...,None]*[1,.88,.66];height=150+c*1.2
 Image.fromarray(np.clip(rgb,0,255).astype('u1')).save(D/(name+'.png'))
 Image.fromarray(np.clip(height,0,255).astype('u1')).save(D/(name+'_height.png'))
print('authored six textured material families')
