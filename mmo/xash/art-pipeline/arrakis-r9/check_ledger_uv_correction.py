#!/usr/bin/env python3
'''Prove only east outward ledger U coordinate bytes changed and real camera orientation is correct.
Actual prior game art showed mirrored letters. No geometry, normal, texture palette or entry model edits.'''
import argparse,struct,hashlib,json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--old',type=Path,required=True);p.add_argument('--new',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();h=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
name='hive_arrakis_r9_water_east.mdl';old=(a.old/name).read_bytes();new=(a.new/name).read_bytes();assert len(old)==len(new);anchor=np.array([-211.68,-954,115.2]);
def triangles(raw):
 out=[];n,o=struct.unpack_from('<2i',raw,204)
 for j in range(n):
  mo=struct.unpack_from('<i',raw,o+j*76+72)[0];meshes,mso,nv=struct.unpack_from('<3i',raw,mo+72);po=struct.unpack_from('<i',raw,mo+88)[0];ps=np.frombuffer(raw[po:po+nv*12],dtype='<f4').reshape(nv,3)+anchor
  for k in range(meshes):
   nt,ptr,mat=struct.unpack_from('<3i',raw,mso+k*20);count=0
   while True:
    ntri=struct.unpack_from('<h',raw,ptr)[0];ptr+=2
    if ntri==0:break
    assert ntri==3;verts=[];uv=[];offset=[]
    for i in range(3):vi,ni,u,v=struct.unpack_from('<4h',raw,ptr);verts.append(ps[vi]);uv.append([u,v]);offset.append(ptr+4);ptr+=8
    out.append(dict(points=np.array(verts),uv=np.array(uv),uOffsets=offset,mat=mat));count+=1
   assert count==nt
 return out
oldT,newT=triangles(old),triangles(new);assert len(oldT)==len(newT)==5584;uOffsets=set();changed=[]
for j,(x,y) in enumerate(zip(oldT,newT)):
 assert np.array_equal(x['points'],y['points']) and np.array_equal(x['uv'][:,1],y['uv'][:,1]) and x['mat']==y['mat'];uOffsets.update(z for o in x['uOffsets'] for z in (o,o+1))
 if not np.array_equal(x['uv'][:,0],y['uv'][:,0]):
  # The changed triangles lie on the ceramic ledger's outward +X face(s).
  assert y['mat']==3 and y['points'][:,0].min()>-210 and y['points'][:,1].min()>-1040 and y['points'][:,1].max()<-995
  # Actual camera looking toward -X has right direction +Y. The old label
  # derivative was negative; corrected native U must increase in +Y.
  P=y['points'];A=np.c_[P[:,1],P[:,2],np.ones(3)]
  if abs(np.linalg.det(A))>1e-4:
   oldSlope=float(np.linalg.solve(A,x['uv'][:,0])[0]);newSlope=float(np.linalg.solve(A,y['uv'][:,0])[0]);assert oldSlope<0 and newSlope>0,(j,oldSlope,newSlope);changed.append(dict(triangle=j,oldUDerivativePerNativeY=oldSlope,newUDerivativePerNativeY=newSlope,coordinateBounds=[P.min(0).tolist(),P.max(0).tolist()]))
changedBytes=np.flatnonzero(np.frombuffer(old,dtype=np.uint8)!=np.frombuffer(new,dtype=np.uint8)).tolist();assert changedBytes and set(changedBytes)<=uOffsets and changed;assert h(a.old/'hive_arrakis_r9_water_entry.mdl')==h(a.new/'hive_arrakis_r9_water_entry.mdl')
for group in ('east','entry'):
 x=np.load(a.old/(group+'_facade.npz'));y=np.load(a.new/(group+'_facade.npz'));assert all(np.array_equal(x[k],y[k]) for k in ('positions','normals','materials'));assert group=='east' or np.array_equal(x['uv'],y['uv'])
proof=dict(status='native-east-ledger-u-orientation-only-pass',oldEastSha256=h(a.old/name),newEastSha256=h(a.new/name),entryModelByteExact=True,sourcePositionsNormalsMaterialsByteExact=True,changedNativeBytes=len(changedBytes),allChangedBytesNativeTriangleUCoordinatesOnly=True,changedTriangles=changed,actualCameraRightNativeYPositive=True,actualArtRecheckPending=True);a.out.write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
