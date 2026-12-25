from pathlib import Path
src=Path('calibrate_worker.py').read_text();exec(src[:src.index('cfg={};proof=[]')])
s=m.seqs[13];gs=[m.globals(m.values(s,f*.5)) for f in range(2*(s['frames']-1)+1)]
def twist(g,side,deg):
 if deg==0:return g
 t=bi['Bip01 '+side+' Thigh'];c=bi['Bip01 '+side+' Calf'];axis=unit(g[c,:3,3]-g[t,:3,3]);x,y,z=axis;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);a=math.radians(deg);rot=np.eye(3)+K*math.sin(a)+K@K*(1-math.cos(a));gg=g.copy();gg[t,:3,:3]=rot@g[t,:3,:3];return gg
for a,b in [(0,0),(-3,0),(3,0),(0,-3),(0,3),(-5,5),(5,-5),(-8,8),(8,-8),(-12,12),(12,-12),(-5,-5),(5,5),(0,-8),(0,8),(-8,0),(8,0)]:
 v=[score_leg(twist(twist(g,'L',a),'R',b)) for g in gs]
 print(a,b,max(v),sum(v),flush=True)
