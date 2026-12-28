"""Reopen and evaluate the edited Blender action stack for Studio. No Blender source writes."""
from pathlib import Path
import bpy,numpy as np,json
from mathutils import Euler
for file in sorted(Path('kit').glob('*.blend')):
 name=file.stem
 bpy.ops.wm.open_mainfile(filepath=str(file.resolve()))
 data=np.load('work/'+name+'-base.npz');names=data['names'].tolist();parents=data['parent'];rest=data['rest'];scales=data['scales']
 arm=bpy.data.objects['Bip01'];clips=json.load(open(file.with_suffix('.json')))
 out={}
 for idx,c in clips.items():
  act=bpy.data.actions['R37B | '+c['name']];arm.animation_data.action=act;frames=[]
  assert act['sequence']==int(idx) and len(act['distance_m'])==c['frames']
  for k in range(c['frames']):
   bpy.context.scene.frame_set(1+k)
   m=[arm.pose.bones[n].matrix.copy() for n in names]
   loc=rest.copy()
   for i,p in enumerate(parents):
    L=m[p].inverted()@m[i] if p>=0 else m[i]
    A=L.to_quaternion().to_euler('XYZ',Euler(rest[i,3:]))
    loc[i,3:]=list(A)
    if p<0:loc[i,:3]=np.array(L.translation)*36
    else:assert abs(np.array(L.translation)*36-rest[i,:3]).max()<.0015,(name,names[i],L.translation,rest[i,:3])
   frames.append(loc)
  vals=np.array(frames)
  out[idx]=vals;R=abs((vals-rest)/scales);peak=R.max();k,i,ch=np.unravel_index(R.argmax(),R.shape)
  print('PEAK',name,idx,int(peak),names[i],k,ch,'over',[(names[b],round(R[:,b,:].max())) for b in range(80) if round(R[:,b,:].max())>32767],flush=True)
 np.savez('kit/'+name+'.npz',**out)
