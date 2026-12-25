from pathlib import Path
src=Path('calibrate_watchman.py').read_text();exec(src[:src.index('cfg={};proof=[]')])
def twist(g,side,deg):
 if not deg:return g
 t=bi['Bip01 '+side+' Thigh'];c=bi['Bip01 '+side+' Calf'];axis=unit(g[c,:3,3]-g[t,:3,3]);x,y,z=axis;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);a=math.radians(deg);rot=np.eye(3)+K*math.sin(a)+K@K*(1-math.cos(a));q=g.copy();q[t,:3,:3]=rot@g[t,:3,:3];return q
for seq,clip in [(1,'Walk_Loop'),(13,'CMU_Turn_90')]:
 s=m.seqs[seq];gs=[m.globals(m.values(s,f*.5)) for f in range(2*(s['frames']-1)+1)];winner=None
 for d,p in [(.10,.08),(.12,.06),(.12,.10),(.13,.08),(.14,.08),(.14,.10),(.15,.10),(.16,.10),(.17,.11)]:
  for a in [0,5,-5,8,-8]:
   ns=[twist(twist(move(move(g,'L','leg',d,p),'R','leg',d,p),'L',a),'R',-a) for g in gs];v=[score_leg(g) for g in ns];print(clip,'leg',d,p,a,max(v),sum(v),flush=True)
   if max(v)==0:
    winner=(d,p,a,ns);break
  if winner:break
 if not winner:winner=(.14,.1,0,[move(move(g,'L','leg',.14,.1),'R','leg',.14,.1) for g in gs])
 d,p,a,ns=winner;print(clip,'leg winner',d,p,a,flush=True)
 for side in ['L','R']:
  for pars in [(0,0,0),(.025,.025,0),(.045,.025,0),(.065,.035,0),(.065,.035,-.05),(.085,.035,0),(.105,.045,0),(.125,.055,0),(.145,.055,0),(.145,.045,-.05),(.165,.06,0),(.185,.06,0),(.205,.065,0),(.225,.07,0)]:
   v=np.array([score(move(g,side,'arm',*pars),side) for g in ns]);print(clip,side,pars,'max',v.max(0).tolist(),'sum',v.sum(0).tolist(),flush=True)
