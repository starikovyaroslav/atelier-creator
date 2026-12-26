"""Slot-safe isolated V66 overlay. Never writes to source tree supplied as input."""
import json,hashlib,shutil,subprocess
from pathlib import Path
src=Path('baseline/mmo/xash/view')
out=Path('candidate/mmo/xash/view');out.mkdir(exist_ok=True,parents=True)
proof=json.load(open('proof/github-blobs.json'))
def patch(f,*changes):
 b=(src/f).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==proof[f]
 s=b.decode()
 for a,c in changes:
  assert s.count(a)==1,a
  s=s.replace(a,c)
 (out/f).write_text(s)
patch('loader.mjs',("import {loadShiftGallery,","import {loadWeighHall,activateWeighHall} from './shift-weigh-hall.mjs';\nimport {loadShiftGallery,"),('shiftR19Kit=[];', 'shiftR19Kit=[],weighKit=[];'),('shiftR19Kit]=await Promise.all','shiftR19Kit,weighKit]=await Promise.all'),('loadShiftRecordsKit(fs)]','loadShiftRecordsKit(fs),loadWeighHall(fs)]'),('activateShiftRecordsKit(engine,shiftR19Kit);','activateShiftRecordsKit(engine,shiftR19Kit);activateWeighHall(engine,weighKit);'),('activateShiftIndustrial(engine);','activateShiftIndustrial(engine,weighKit.length===5);'),('activateShiftGallery(engine);','activateShiftGallery(engine,weighKit.length===5);'),('r14Service:shiftR14Kit.length===3,','r14Service:shiftR14Kit.length===3,weighHall:weighKit.length===5,'))
patch('shift-industrial-runtime.mjs',('activateShiftIndustrial(engine){','activateShiftIndustrial(engine,weighHall=false){'),('([id,x,y,z,yaw],i)=>engine.em.command','([id,x,y,z,yaw],i)=>{\n  if(weighHall&&[41,42,45,46].includes(38+i))return;\n  engine.em.command'),("yaw,0].join(' ')));","yaw,0].join(' '));\n });"),('String(SHIFT_INDUSTRIAL_PLACEMENTS.length)','String(SHIFT_INDUSTRIAL_PLACEMENTS.length-(weighHall?4:0))'))
patch('shift-gallery-runtime.mjs',('activateShiftGallery(engine){','activateShiftGallery(engine,weighHall=false){'),('GALLERY_PLACEMENTS.forEach','GALLERY_PLACEMENTS.filter(([slot])=>!weighHall||slot!==37).forEach'),('String(GALLERY_PLACEMENTS.length)','String(GALLERY_PLACEMENTS.length-(weighHall?1:0))'))
patch('shift-vii-runtime.mjs',('import {setShiftServiceLighting,',"import {weighHallLight} from './shift-weigh-hall.mjs';\nimport {setShiftServiceLighting,"),('r14Service=false}={})','r14Service=false,weighHall=false}={})'),("let serviceLighting=false","let hallLight=false,serviceLighting=false"),("if(r14Service&&position){const active=", "if(weighHall&&position)hallLight=weighHallLight(engine,position,hallLight);\n  if(r14Service&&position){const active="))
rows=json.load(open('output/weigh-kit/manifest.json'))['entries'];sites=[[e[k] for k in ['id','slot','anchorNative','triangles','uniqueNativeVertices','bytes','sha256','textures','parts','bounds']] for e in rows]
f='shift-r14-service-kit.mjs';s=(src/f).read_text();s="""// Weigh Hall. Stockroom decoration leases 37, 41, 42, 45, 46 in the complete Shift package.
import {CHAPTER_LIGHTS} from './hive-chapter-lights.mjs';
"""+s[s.index('const ROOT='):]
s=s[:s.index('const SITES=')]+'const SITES='+json.dumps(sites,separators=(',',':'))+';\n'+s[s.index('const hash='):]
s=s.replace('service-kit','weigh-kit').replace('ShiftServiceKit','WeighHall').replace('shiftR14KitCount','weighHallCount').replace('сигнальной галереи','зала распределения').replace('модели галереи','модели зала').replace('архитектуры','архитектуры').replace('e.textures!==textures)', 'e.textures!==textures||e.parts!==parts||!Array.isArray(e.bounds)||e.bounds.length!==2||e.bounds.some((v,j)=>!eq(v,exactBounds[j])))')
s+="""
// Lamps at the desk and two cool return piers. Leave slots 3–7 to existing
// queue, threshold and machine-room logic. Restore the entry bay on return.
const practicals=[[-5.075,1.91,-15.08,246,159,78,122],[-4.19,2.64,-25.99,107,192,212,177],[4.19,2.64,-25.99,107,192,212,177]];
export function weighHallLight(engine,p,active){
 if(!p||![p.x,p.y,p.z].every(Number.isFinite))return active;
 const inside=p.z<(active?-7.1:-8.55)&&Math.abs(p.x)<18.2;
 if(inside!==active){
  document.body.dataset.weighHallLighting=inside?'hall':'original';\n  const items=inside?practicals:CHAPTER_LIGHTS['shift-reconstruction'];
  for(let i=0;i<3;i++){
   const [x,y,z,r,g,b,rad]=items[i];
   engine.em.command('hive_chapter_light '+[i,(x*36).toFixed(2),(-z*36).toFixed(2),(y*36).toFixed(2),r,g,b,rad].join(' '));
  }
 }
 return inside;
}
"""
s=s.replace('document.body.dataset.weighHallCount=String(entries.length);','document.body.dataset.weighHallCount=String(entries.length);\n document.body.dataset.weighHallLighting=\'original\';')
(out/'shift-weigh-hall.mjs').write_text(s)
# Baseline remains byte-exact. Build a self-contained patch with canonical source paths.
small=Path('overlay/mmo/xash/view');small.mkdir(parents=True,exist_ok=True)
for n in ['loader.mjs','shift-vii-runtime.mjs','shift-industrial-runtime.mjs','shift-gallery-runtime.mjs','shift-weigh-hall.mjs']:shutil.copyfile(out/n,small/n)
shutil.copytree(src,out,dirs_exist_ok=True,ignore=shutil.ignore_patterns(*[f.name for f in small.iterdir()]))
with open('output/weigh-hall.patch','w') as p:
 for f in sorted(small.glob('*.mjs')):
  orig=src/f.name;rel=f.relative_to('overlay').as_posix()
  r=subprocess.run(['diff','-u','--label','a/'+rel if orig.exists() else '/dev/null','--label','b/'+rel,orig if orig.exists() else '/dev/null',f],stdout=p)
  assert r.returncode==1
for d in ['src','mmo/xash/design','mmo/client']:
 shutil.copytree('baseline/'+d,'candidate/'+d,dirs_exist_ok=True)
