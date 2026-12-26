"""Combine full integer/half and prior 4 extra native diagnostic phases. No omitted cases."""
from pathlib import Path
import json,numpy as np,hashlib
R=Path(__file__).resolve().parent;A=R/'native-contact-model-v5.proof.json';B=R/'native-contact-model-v5-fractional.proof.json';a=json.loads(A.read_text());b=json.loads(B.read_text());assert a['status']==b['status']=='complete decoded comparison';assert a['candidate']==b['candidate']=='5399e67aed6233e65977a0a1e4143469309e9136fd7e5debe0920732175b3742';assert a['frames']==1749 and b['frames']==68 and len(a['rows'])==len(b['rows'])==17
for x,y in zip(a['rows'],b['rows']):
 assert x['name']==y['name'];frames=sorted(x['frames']+y['frames'],key=lambda f:f['frame']);assert len({f['frame'] for f in frames})==len(frames);x['frames']=frames;x['samples']=len(frames)
 for k,l in [('oldMax','old'),('newMax','new'),('addedMax','added'),('deltaMax','delta')]:x[k]=np.array([f[l] for f in frames]).max(0).tolist()
 x['maxClothDisplacementM']=max(x['maxClothDisplacementM'],y['maxClothDisplacementM'])
a['frames']=sum(x['samples'] for x in a['rows']);a['integerHalfSamples']=1749;a['historicalDiagnosticPhaseSamples']=68;a['rawProofs']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (A,B)};assert a['frames']==1817;assert all(not any(x['addedMax']) for x in a['rows']),[(x['name'],x['addedMax']) for x in a['rows'] if any(x['addedMax'])];O=R/'native-contact-model-v5-combined.proof.json';O.write_text(json.dumps(a,indent=2));print('PASS',a['frames'],a['candidate'],hashlib.sha256(O.read_bytes()).hexdigest())
