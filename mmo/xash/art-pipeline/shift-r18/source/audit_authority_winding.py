import bpy,sys,json,numpy as np
from pathlib import Path
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();src={a['face']:a for a in json.load(open(R/'authority-axis-source.json'))['faces']};bpy.ops.wm.open_mainfile(filepath=str(R/'kit/authority-axis.blend'))
rows=[]
for ob in bpy.data.objects:
 i=ob.get('sourceFace')
 if not isinstance(i,int) or i<0:continue
 n=np.array(src[i]['normal']);m=ob.data;top=m.polygons[-1];back=m.polygons[0];a=float(np.dot(np.array(top.normal),n));b=float(np.dot(np.array(back.normal),n));rows.append(dict(face=i,object=ob.name,frontDot=a,backDot=b,pass_=a>.98 and b<-.98))
bad=[x for x in rows if not x['pass_']];print('source face winding',len(rows),'bad',bad);(R/'kit/authority-winding.proof.json').write_text(json.dumps({'status':'PASS' if not bad else 'HOLD','rows':rows,'bad':bad},indent=2)+'\n')
