from pathlib import Path
src=Path('calibrate_guide.py').read_text();exec(src[:src.index('cfg={};proof=[]')])
s=m.seqs[int(args[2])];gs=[m.globals(m.values(s,f*.5)) for f in range(2*(s['frames']-1)+1)]
def twist(g,side,deg):
 if deg==0:return g
 t=bi['Bip01 '+side+' Thigh'];c=bi['Bip01 '+side+' Calf'];axis=unit(g[c,:3,3]-g[t,:3,3]);x,y,z=axis;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);a=math.radians(deg);rot=np.eye(3)+K*math.sin(a)+K@K*(1-math.cos(a));gg=g.copy();gg[t,:3,:3]=rot@g[t,:3,:3];return gg
problem=[i for i,g in enumerate(gs) if score_leg(g)];print('problem',problem,flush=True)
cands=sorted([(a,b) for a in range(-24,25,3) for b in range(-24,25,3)],key=lambda ab:sum(abs(x) for x in ab))
for i in problem:
 good=[]
 for a,b in cands:
  if score_leg(twist(twist(gs[i],'L',a),'R',b))==0:good.append([a,b])
  if len(good)>=6:break
 print(i/2,good,flush=True)
