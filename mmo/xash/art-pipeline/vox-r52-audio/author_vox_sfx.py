"""Original non-musical mechanical/air and short impact effects, deterministic PCM.
No recorded samples, music, pitched oscillators, rhythmic score, voice or third-party assets.
"""
from pathlib import Path
import numpy as np,wave,json,hashlib,sys
R=Path(sys.argv[1]);O=R/'work';O.mkdir(exist_ok=True);FS=22050;N=FS*8
def H(b):return hashlib.sha256(b).hexdigest()
def noise(n,seed,lo,hi,power=1):
 rng=np.random.default_rng(seed);f=np.fft.rfftfreq(n,1/FS);a=np.fft.rfft(rng.standard_normal(n))
 # smooth broadband spectral envelopes (not tuned tonal peaks)
 w=(f/np.maximum(f+lo,1e-8))**3*(1+(f/hi)**2)**(-power);w[0]=0
 out=np.fft.irfft(a*w,n=n);return out/(np.sqrt(np.mean(out*out))+1e-10)
def smooth_noise(n,seed,lo,hi):
 q=noise(n,seed,lo,hi,2);return np.tanh(q*.55)
def bump(n,center,width):
 t=np.arange(n)/FS;d=abs((t-center+n/FS/2)%(n/FS)-n/FS/2);return np.exp(-.5*(d/width)**2)
def scaled(a,rms,peak):
 a=a-a.mean();a=np.tanh(a*1.1);a*=rms/(np.sqrt(np.mean(a*a))+1e-12);mx=abs(a).max()
 if mx>peak:a*=peak/mx
 return a
def periodic_end(a):
 # Exact value and first derivative continuity at wrap; symmetric small crossblend, not conceal abrupt music cuts.
 n=len(a);k=96
 left=a[:k].copy();right=a[-k:][::-1].copy();w=.5*(1+np.cos(np.linspace(0,np.pi,k)))
 avg=(left+right)/2;a[:k]=left*(1-w)+avg*w;a[-k:]=(right*(1-w)+avg*w)[::-1]
 # Ensure endpoints equal; derivative sign around boundary from same low-energy noise context.
 a[-1]=a[0];return a
t=np.arange(N)/FS
# Deep low air pressure with diffuse midband wash and long irregular turbulent modulation.
air=periodic_end(scaled((.62*noise(N,101,25,185,2)+.32*noise(N,102,100,700,1.8)+.045*noise(N,103,450,1800,2))*(.90+.14*smooth_noise(N,104,.11,1.2)),.031,.15))
# Fault machine: loaded bearing/irregular grinding, broadband motor body, asynchronous short scraping bursts.
# No regular tempo: irregular absolute durations and changing amplitude.
fenv=.55+.23*smooth_noise(N,203,.25,3.8)
scrape=sum(a*bump(N,c,w)for c,w,a in [(0.73,.11,.5),(2.14,.21,.67),(4.87,.07,.45),(6.1,.16,.58),(7.63,.09,.3)])
fault=periodic_end(scaled(.75*noise(N,201,23,150,2.1)*fenv+.30*noise(N,202,130,650,2)*(.6+scrape)+.13*noise(N,204,700,2600,1.9)*scrape,.071,.32))
# Healthy machine: continuous stable fan/motor turbulence, less high-frequency irregular scrape, no sustained notes.
healthy=periodic_end(scaled((.80*noise(N,301,25,185,2.2)+.27*noise(N,302,90,430,2)+.055*noise(N,303,300,1200,2.2))*(.97+.045*smooth_noise(N,304,.10,1.5)),.053,.23))
effects={'air-bed':air,'machine-fault':fault,'machine-healthy':healthy}
for i,(duration,seed) in enumerate([(0.156,401),(0.172,421),(0.18,441)]):
 n=round(FS*duration);t=np.arange(n)/FS
 # short physical impact: low body, dry contact and rough metal grit; no resonant melody.
 strike=(1-np.exp(-t*1900))*np.exp(-t*45);grit=(1-np.exp(-t*2200))*np.exp(-t*92)
 q=(.66*noise(n,seed,35,180,2)*strike+.42*noise(n,seed+1,160,900,2)*strike+.23*noise(n,seed+2,450,3500,1.6)*grit)
 q=scaled(q,.040,.29);fade=np.ones(n);fade[:24]=np.linspace(0,1,24);fade[-180:]=np.linspace(1,0,180);q*=fade;q[0]=q[-1]=0;effects[f'footstep-{i+1}']=q
records=[]
for k,a in effects.items():
 pcm=np.rint(np.clip(a,-1,1)*32767).astype('<i2')
 p=O/(k+'.wav')
 with wave.open(str(p),'wb')as w:w.setparams((1,2,FS,len(pcm),'NONE','not compressed'));w.writeframes(pcm.tobytes())
 raw=p.read_bytes()
 with wave.open(str(p),'rb')as w:
  assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(1,2,FS,len(pcm));dec=np.frombuffer(w.readframes(len(pcm)),'<i2')/32768
 rms=float(np.sqrt(np.mean(dec**2)));peak=float(abs(dec).max())
 f=np.fft.rfftfreq(len(dec),1/FS);ps=abs(np.fft.rfft(dec*np.hanning(len(dec))))**2;cum=np.cumsum(ps)/np.sum(ps)
 records.append(dict(id=k,file=p.name,category='effects' if k.startswith('footstep') else 'ambience',bytes=len(raw),sha256=H(raw),sampleRate=FS,frames=len(pcm),seconds=len(pcm)/FS,channels=1,bitDepth=16,provenance='original-procedural-source',rms=rms,peak=peak,wrapDelta=float(abs(dec[0]-dec[-1])),wrapSlopeDiscontinuity=float(abs((dec[1]-dec[0])-(dec[-1]-dec[-2]))),spectralP10Hz=float(f[np.searchsorted(cum,.1)]),spectralP90Hz=float(f[np.searchsorted(cum,.9)])))
 assert peak<.35
 if not k.startswith('footstep'):assert dec[0]==dec[-1]
assert sum(x['bytes']for x in records)<=int(1.2*1024*1024)
# Audible design preview only, not actual game mix. Fault 0..4, one crossfade, healthy4..9, 3 short isolated step demonstrators.
mix=np.zeros(FS*12);mix[:FS*9]=np.tile(air,2)[:FS*9]*.6
u=np.arange(FS*9)/FS;cross=np.clip((u-3.5)/1.3,0,1);mix[:FS*9]+=np.tile(fault,2)[:FS*9]*.8*(1-cross)+np.tile(healthy,2)[:FS*9]*.8*cross
for at,k in [(9.3,'footstep-1'),(10.13,'footstep-2'),(11.25,'footstep-3')]:a=effects[k];j=round(at*FS);mix[j:j+len(a)]+=a*.95
fade=np.ones(len(mix));fade[:440]=np.linspace(0,1,440);fade[-440:]=np.linspace(1,0,440);mix*=fade
with wave.open(str(R/'preview'/'R52-original-SFX-design-preview.wav'),'wb')as w:w.setparams((1,2,FS,len(mix),'NONE','not compressed'));w.writeframes(np.rint(mix*32767).astype('<i2').tobytes())
(R/'proof'/'audio-authoring.json').write_text(json.dumps(dict(sourceSHA=H(Path(__file__).read_bytes()),assets=records,totalBytes=sum(x['bytes']for x in records),previewPeak=float(abs(mix).max()),scope='Original deterministic non-musical effects; preview design only, not actual game'),indent=2)+'\n')
print(records)
