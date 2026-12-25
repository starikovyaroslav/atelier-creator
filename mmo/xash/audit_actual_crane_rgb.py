"""Measure actual native matched entry floor RGB, not synthetic images.
This supplements human art review; it does not claim performance or AAA.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent
prior=Path(sys.argv[1]) if len(sys.argv)>1 else P.parent/'witness-facade-r2/actual-negotiated/entry.png'
held=P/'lighting-coordinate-hold/actual-negotiated/entry.png'
new=Path(sys.argv[2]) if len(sys.argv)>2 else P/'actual-negotiated/entry.png'
def im(p):return np.asarray(Image.open(p).convert('RGB'),float)
a,b,c=map(im,(prior,held,new));assert a.shape==b.shape==c.shape and a.shape[:2]==(480,720)
regions=[('west-pool',280,270,350,312),('east-pool',370,270,440,312),('central-task-floor',260,260,460,340),('unchanged-near-floor',200,410,520,475),('west-wide',200,275,350,380),('east-wide',370,275,520,380)]
rows=[]
for name,x0,y0,x1,y1 in regions:
 p,q,r=[x[y0:y1,x0:x1] for x in (a,b,c)];rows.append(dict(name=name,rect=[x0,y0,x1,y1],priorMeanRGB=p.mean((0,1)).tolist(),heldMeanRGB=q.mean((0,1)).tolist(),correctedMeanRGB=r.mean((0,1)).tolist(),correctedDeltaHeld=(r-q).mean((0,1)).tolist(),correctedDeltaPrior=(r-p).mean((0,1)).tolist()))
mean=lambda x:np.mean(x);task=next(x for x in rows if x['name']=='central-task-floor');near=next(x for x in rows if x['name']=='unchanged-near-floor')
out=dict(status='actual-native-entry-local-pool-comparison',sourcePoses='normal unmodified root default start matched prior V42 and all crane candidates, default FOV90',sha={str(p.name)+'-'+k:hashlib.sha256(p.read_bytes()).hexdigest() for p,k in [(prior,'V42'),(held,'V1held'),(new,'final')]},samples=rows,taskMeanDelta=mean(task['correctedDeltaHeld']),nearMeanDelta=mean(near['correctedDeltaHeld']),scope='Native actual image comparison only; inspect actual wide and default entry and upper separately; no image alteration.')
(P/'actual-crane-rgb.proof.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
