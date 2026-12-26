# Loaded isolated base helper functions only, no original calibration loop.
from pathlib import Path
src=Path(__file__).with_name('calibrate_resident.py').read_text();exec(src[:src.index('cfg={};proof=[]')])
basecfg=json.loads(Path(args[2]).read_text());result=json.loads(json.dumps(basecfg));proof=[]
for seq,clip in [(0,'Idle_Loop'),(1,'Rocketbox_Female_Walk_Neutral'),(3,'Idle_Talking_Loop'),(11,'Interact'),(13,'Rocketbox_Female_Turn_90'),(14,'Sitting_Idle_Loop'),(15,'Sitting_Exit'),(16,'Sitting_Enter')]:
 s=m.seqs[seq];gs=[m.globals(m.values(s,f*.5)) for f in range(2*(s['frames']-1)+1)];c=basecfg[clip];leg=(c['legClearance'],c['legClearancePole']);gs=[move(move(g,'L','leg',*leg),'R','leg',*leg) for g in gs];n=s['frames'];loop=seq in [0,1,3]
 for side,key in [('L','left'),('R','right')]:
  pars=c[key];d,p,fw=pars['offset'],pars['pole'],pars['forward'];needed=[]
  if not d and not fw:continue
  for g in gs:
   required=1.
   for f in np.arange(0,1.001,.125):
    z=score(move(g,side,'arm',d*f,p*f,fw*f),side)
    if z[0]+z[1]==0 and z[2]<=30:required=float(f);break
   needed.append(required)
  # Envelope never falls below either adjacent half-frame requirement, with gradual transitions.
  raw=np.array([max(needed[max(0,2*i-1):min(len(needed),2*i+2)]) for i in range(n)]);margin=.125
  raw=np.minimum(1,raw+margin);smooth=raw.copy();period=n-1
  if loop:raw[0]=raw[-1]=max(raw[0],raw[-1])
  for i in range(n):
   candidates=[]
   for j in range(n):
    dist=abs(i-j) if not loop else min(abs(i-j),period-abs(i-j))
    candidates.append(max(0,raw[j]-.125*dist))
   smooth[i]=max(candidates)
  if loop:smooth[0]=smooth[-1]=max(smooth[0],smooth[-1])
  result[clip][key]['frameFactors']=smooth.tolist();proof.append(dict(clip=clip,side=side,unrelaxedNeededHalfFrame=needed,frameEnvelope=smooth.tolist(),meanFactor=float(smooth.mean()),maxFactor=float(smooth.max())));print(clip,side,'mean',round(float(smooth.mean()),3),'max',round(float(smooth.max()),3),flush=True)
 Path(args[1]).write_text(json.dumps(result,indent=2));Path(args[1]).with_suffix('.proof.json').write_text(json.dumps(proof,indent=2))
