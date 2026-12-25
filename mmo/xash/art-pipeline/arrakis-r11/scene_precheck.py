#!/usr/bin/env python3
"""All native worm model vertices, exact 621 source poses and accepted eyes:
conservative X intersections at proposed station Y region. No model authored yet."""
from pathlib import Path
import numpy as np,math,json,struct,hashlib,argparse
p=argparse.ArgumentParser();p.add_argument('--worm',type=Path,required=True);p.add_argument('--poses',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.worm
M=json.loads((W/'manifest.json').read_text());poses=json.loads(a.poses.read_text());data={}
for m in M['models']:
 b=(W/m['file']).read_bytes();assert hashlib.sha256(b).hexdigest()==m['sha256'];i=lambda o:struct.unpack_from('<i',b,o)[0];points=[]
 for n in range(i(204)):
  mod=i(i(208)+n*76+72);nv=i(mod+80);points.extend(struct.unpack_from('<3f',b,i(mod+88)+k*12) for k in range(nv))
 data[m['id']]=np.unique(np.array(points,dtype=np.float64),axis=0)
eyes=np.array([(21.75,190.59,64.03),(-31.97,209.22,64.03),(0,187.2,64.03),(7.22,169.81,64.03)])
maxX={str(y):-1e20 for y in [380,396,432,500,576,648,660]};maxAt={};count=0;minY=1e20
for scene in poses:
 for s in scene['segments']:
  yaw=math.radians(s['yaw']);pitch=-math.radians(s['pitch']);f=[math.cos(yaw)*math.cos(pitch),math.sin(yaw)*math.cos(pitch),math.sin(pitch)];l=[-math.sin(yaw),math.cos(yaw),0];u=[-math.cos(yaw)*math.sin(pitch),-math.sin(yaw)*math.sin(pitch),math.cos(pitch)];w=data[s['model']]@np.array([f,l,u])+np.array([s['x'],s['y'],s['z']]);minY=min(minY,w[:,1].min());count+=len(w)
  for e in eyes:
   for y in maxX:
    y0=float(y);a=(y0-e[1])/(w[:,1]-e[1]);px=e[0]+a*(w[:,0]-e[0]);i=np.argmax(px);v=float(px[i])
    if v>maxX[y]:maxX[y]=v;maxAt[y]={'t':scene['t'],'slot':s['slot'],'target':w[i].tolist(),'eye':e.tolist()}
proof={'status':'all-native-vertices-ray-x-precheck','poseSamples':len(poses),'actualNativeWormVertices':count,'minNativeWormY':minY,'stationRayMaxXByY':maxX,'examples':maxAt}
print(json.dumps(proof,indent=2));a.out.write_text(json.dumps(proof,indent=2)+'\n')
