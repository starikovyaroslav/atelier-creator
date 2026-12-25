"""One independent native role candidate, no runtime or main mutation."""
import json,shutil,hashlib,struct
from pathlib import Path
import numpy as np
from audit_native_skin import Mdl
P=Path('.');D=P/'mara-r6-final';O=P/'final-candidate-r6';O.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
raw=(D/'worker-weighted.mdl').read_bytes();digest=sha(D/'worker-weighted.mdl');m=Mdl(D/'worker-weighted.mdl');old=Mdl(P/'final-candidate/a_4343a978eaa985a149ce.mdl')
assert len(raw)<2*1024*1024 and m.n==80 and len(m.seqs)==17 and len(m.parts)==3
for a,b in zip(m.parts,old.parts):
 for key in ['pos','w','idx','tri','uv']:assert np.array_equal(a[key],b[key]),(a['name'],key)
weights=json.loads((D/'weight-normalization-proof.json').read_text());assert weights['status']=='pass'
for k in range(m.i(180)):
 p=m.i(184)+80*k;q=old.i(184)+80*k;w,h,idx=m.i(p+68),m.i(p+72),m.i(p+76);oldidx=old.i(q+76);assert raw[idx:idx+w*h+768]==old.b[oldidx:oldidx+w*h+768]
assert sum(len(p['tri']) for p in m.parts)==8662
allframes=json.loads((P/'all-native-final-r6.proof.json').read_text())[0];assert allframes['sha256']==digest and allframes['framesTested']==1817 and max(x['maxSegmentDeviationUnits'] for x in allframes['sequences'])<1e-6
over=json.loads((P/'native-overlap-final-r6.proof.json').read_text())[0];assert all(max(r['max'][i] for i in [0,1,3,4,6])==0 for r in over['sequences'])
contacts=json.loads((P/'native-contact-final-r6.proof.json').read_text());w=contacts['Walk_Loop'];t=contacts['CMU_Turn_90'];assert max(c['driftM'] for c in w['coreContact'].values())<.006 and w['toeCycleEndpointM']<.002 and w['nativeSourceToeMaxErrorM']<.001 and t['nativeSourceToeMaxErrorM']<.001
name='a_'+digest[:20]+'.mdl';shutil.copy2(D/'worker-weighted.mdl',O/name);row=json.loads((P/'final-candidate/mara-candidate-manifest-entry.json').read_text());row.update(hash=digest[:20],file=name,sha=digest,bytes=len(raw),provenance='Microsoft Rocketbox Construction_Female_01 MIT pinned 0943055db6ec570bcef9f2c8b41c9e5467c808f9; original warehouse workwear preserved; actual Quaternius UAL CC0 and CMU captured 07_04/69_17 absolute source phase rebased; rigid bone locals and geometry-measured bounded anatomy clearance, native all-frame skin and stance checked; actual Xash art gate pending')
(O/'mara-candidate-manifest-entry.json').write_text(json.dumps(row,indent=2))
for n in ['LICENSE-Microsoft-Rocketbox-MIT.md','source-provenance.json','f101_body-native-palette.png','f101_head-native-palette.png','f101_helmet-native-palette.png']:shutil.copy2(P/'final-candidate'/n,O/n)
out=dict(status='technical native pose gate PASS; actual game art pending',model=row,unchangedGeometryVsR5=True,unchangedWeightsVsR5=True,byteExactTexturesVsR5=True,nativeAllPoseCount=allframes['framesTested'],maxNonPelvisSegmentDeviationUnits=max(x['maxSegmentDeviationUnits'] for x in allframes['sequences']),activeSequenceEdges=[x for x in allframes['sequences'] if x['index'] in [0,1,3,11,12,13]],nativeOverlap=[{k:v for k,v in x.items() if k!='allFrames'} for x in over['sequences']],nativeContacts={k:{a:b for a,b in v.items() if a!='rows'} for k,v in contacts.items()},independentlyCheckedWeightRows=weights['weightRows'],triangles=8662)
(O/'mara-offline-native-proof.json').write_text(json.dumps(out,indent=2))
(O/'README.md').write_text('''# Mara R6 technical candidate — actual game art pending

Mara is the exact MIT Microsoft Rocketbox Construction_Female_01 source with independently authored Tithe warehouse workwear. R5 native geometry and weights and native texture palette bytes are identical. Rebuild uses licensed/captured original retargeted clips from clean original verified GLBs (not contaminated R5 poses).

Root cause: R5 unkeyed nonunit Blender bone scale and frame export translation contamination. R6 explicitly rigid joint transforms, exact bind local translation except original captured pelvis. Original source CMU absolute 0.5416667..2.0 and 0.625..2.375 timelines correctly rebased; gait/turn retained with native 36/43 frames. Measured anatomy correction reduces glove/torso/lower and leg crossing to zero in all active native integer poses. Bounded wrist rotations preserve finger local shapes. Native Studio decoded 1817 poses (every integer and midpoint, plus actual reported failure phases): zero nonpelvis local bind segment deviations. Same model skin, weights, material and geometry, actual engine visual still pending. Some sleeve/torso intersections remain, reported explicitly. No runtime, other actor or main edits. No audio.
''')
print(json.dumps({k:out[k] for k in ['status','model','nativeAllPoseCount','maxNonPelvisSegmentDeviationUnits','independentlyCheckedWeightRows','triangles']},indent=2))
