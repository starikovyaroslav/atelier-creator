"""Offline diagnostic of actual inner trouser seam shape, not MDL patching.
Only bounded original cloth vertices at inner upper thigh; choose source Blender
shape that prevents crossed cloth without excessive planted foot width."""
from pathlib import Path
src=Path('../../hive-r15/calibrate_registrar.py').resolve().read_text();exec(src[:src.index('cfg={};proof=[]')].replace("Path(__file__).parent", "Path('../../hive-r15').resolve()"))
base0=v0.copy();names=[b['name'] for b in m.bones];left=set(i for i,n in enumerate(names) if n.startswith('Bip01 L ') and ('Thigh' in n or 'Calf' in n));right=set(i for i,n in enumerate(names) if n.startswith('Bip01 R ') and ('Thigh' in n or 'Calf' in n));lw=np.sum(np.isin(ip,list(left))*w,axis=1);rw=np.sum(np.isin(ip,list(right))*w,axis=1)
def smooth(a,b,x):q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
# Native bind coordinates exact correspond to Blender meter source before export.
q=base0[:,:3]/36;x,y,z=q.T;fact=smooth(.61,.70,z)*(1-smooth(.79,.86,z))*(1-smooth(.035,.085,abs(x)));sign=np.sign(lw-rw);fact*=smooth(.28,.60,abs(lw-rw));print('shape points',np.sum(fact>1e-5),flush=True)
rr=[]
for d in [.012,.018,.024,.030,.036]:
 v0[:]=base0;v0[:,0]+=36*sign*fact*d
 for si,clip in [(1,'Walk_Loop'),(13,'CMU_Turn_90')]:
  s=m.seqs[si];gs=[m.globals(m.values(s,f*.5)) for f in range(2*(s['frames']-1)+1)]
  cands=[(.035,.08),(.045,.08),(.055,.10),(.065,.12),(.075,.14),(.085,.16),(.095,.18)] if si==1 else [(.045,.12),(.055,.14),(.065,.16),(.075,.18),(.085,.20),(.095,.22)]
  for off,pole in cands:
   vals=[score_leg(move(move(g,'L','leg',off,pole),'R','leg',off,pole)) for g in gs];r=dict(displacement=d,clip=clip,offset=off,pole=pole,max=max(vals),total=sum(vals));rr.append(r);print(r,flush=True)
   if max(vals)==0:break
  Path(args[1]).write_text(json.dumps(rr,indent=2))
