"""Ivo-specific knee-plane vs planted foot-width clearance search.
Prioritize source toe trajectory-preserving smaller offsets over widening gait."""
from pathlib import Path
src=Path('../hive-r15/calibrate_registrar.py').resolve().read_text();exec(src[:src.index('cfg={};proof=[]')].replace("Path(__file__).parent", "Path('../hive-r15').resolve()"))
rr=[]
for si,clip in [(1,'Rocketbox_Female_Walk_Neutral'),(13,'Rocketbox_Female_Turn_90')]:
 s=m.seqs[si];gs=[m.globals(m.values(s,f*.5)) for f in range(2*(s['frames']-1)+1)];cands=[]
 for d in [.005,.015,.025,.035,.045,.055,.065,.075,.085,.100]:
  for p in [.02,.05,.08,.11,.14,.18,.22]:
   vals=[score_leg(move(move(g,'L','leg',d,p),'R','leg',d,p)) for g in gs];cands.append(dict(offset=d,pole=p,max=max(vals),total=sum(vals)));print(clip,d,p,max(vals),flush=True)
   if max(vals)==0:break
  if cands[-1]['max']==0:break
 best=min(cands,key=lambda a:(a['max'],a['total'],a['offset'],a['pole']));rr.append(dict(clip=clip,best=best,candidates=cands));Path(args[1]).write_text(json.dumps(rr,indent=2));print('BEST',clip,best,flush=True)
