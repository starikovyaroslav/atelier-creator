"""Produce the static verified native loader plus scoped patch for either
original V58 source or parent R18 source. Never mutates its input."""
import argparse,json,hashlib,re
from pathlib import Path
R=Path(__file__).resolve().parents[1];D=R/'runtime';D.mkdir(exist_ok=True)
manifest=json.load(open(R/'kit/native/manifest.json'));rows=manifest['entries'];assert {a['slot'] for a in rows}=={36,18,17}
sites=[[e[k] for k in ['id','slot','anchorNative','triangles','uniqueNativeVertices','textures','bytes','sha256']] for e in rows]
names=[a['name'] for a in json.load(open(R/'material.proof.json'))['materials']]
assert len(names)==10
mjs="""// Original Blender records gallery. Only replace stock archive cabinet/commode overlays.
const ROOT='/xash/shift/records-kit/';
const BSP='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0';
const SITES=@@SITES@@;
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const eq=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
export async function loadShiftRecordsKit(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет набора публичного архива');return r.json();});
 if(m.version!==1||m.prototype!==false||!Array.isArray(m.entries)||m.entries.length!==SITES.length)throw Error('Некорректный набор публичного архива');
 const rows=await Promise.all(m.entries.map(async(e,i)=>{
  const [id,slot,anchor,tri,verts,textures,bytes,sha]=SITES[i];
  if(e.id!==id||e.file!==id+'.mdl'||e.slot!==slot||!eq(e.anchorNative,anchor)||e.bspSha256!==BSP||e.bytes!==bytes||e.triangles!==tri||e.uniqueNativeVertices!==verts||e.textures!==textures||e.sha256!==sha)throw Error('Неверные метаданные публичного архива');
  const raw=new Uint8Array(await fetcher(ROOT+e.file).then(r=>{if(!r.ok)throw Error('Нет модели архива');return r.arrayBuffer();})),d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
  if(raw.length!==bytes||String.fromCharCode(...raw.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes||await hash(raw)!==sha||d.getInt32(140,true)!==1||d.getInt32(164,true)!==1||d.getInt32(180,true)!==textures||d.getInt32(204,true)<1||d.getInt32(204,true)>12)throw Error('Неверные байты модели архива');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
  if(bounds.flat().some(v=>!Number.isFinite(v)||Math.abs(v)>270)||bounds[0].some((v,j)=>bounds[1][j]-v<=.001))throw Error('Неверные границы набора архива');
  return {e,raw};
 }));
 fs.mkdirTree('/rodir/valve/models/hive');for(const {e,raw} of rows)fs.writeFile('/rodir/valve/models/hive/'+e.file,raw);
 return rows.map(x=>x.e);
}
export function activateShiftRecordsKit(engine,entries){
 if(!entries||entries.length!==SITES.length)throw Error('Публичный архив не готов');
 for(const e of entries)engine.em.command('hive_static '+[e.slot,e.id,...e.anchorNative.map(v=>v.toFixed(3)),0,0].join(' '));
 document.body.dataset.shiftR19RecordsCount=String(entries.length);
}
""".replace('@@SITES@@',json.dumps(sites,separators=(',',':')))
(D/'shift-r19-records-kit.mjs').write_text(mjs)
def replace_once(s,o,n):
 assert s.count(o)==1,(o,s.count(o));return s.replace(o,n)
def patch(path,out):
 old=path.read_text();s=old;assert 'shiftR19Kit' not in s
 marker="import {loadShiftServiceKit,activateShiftServiceKit} from './shift-r14-service-kit.mjs';"
 s=replace_once(s,marker,marker+"\nimport {loadShiftRecordsKit,activateShiftRecordsKit} from './shift-r19-records-kit.mjs';")
 if 'shiftR18Kit' in old:
  s=replace_once(s,'let shiftHero=[],shiftR14Kit=[],shiftR18Kit=[];','let shiftHero=[],shiftR14Kit=[],shiftR18Kit=[],shiftR19Kit=[];')
  s=replace_once(s,'activateShiftAuthorityKit(engine,shiftR18Kit);','activateShiftAuthorityKit(engine,shiftR18Kit);activateShiftRecordsKit(engine,shiftR19Kit);')
  s=replace_once(s,'[shiftR14Kit,shiftR18Kit]=await Promise.all([loadShiftServiceKit(fs),loadShiftAuthorityKit(fs)]);','[shiftR14Kit,shiftR18Kit,shiftR19Kit]=await Promise.all([loadShiftServiceKit(fs),loadShiftAuthorityKit(fs),loadShiftRecordsKit(fs)]);')
  end="'R18_BRASS']"
 else:
  s=replace_once(s,'let shiftHero=[],shiftR14Kit=[];','let shiftHero=[],shiftR14Kit=[],shiftR19Kit=[];')
  s=replace_once(s,'activateShiftServiceKit(engine,shiftR14Kit);','activateShiftServiceKit(engine,shiftR14Kit);activateShiftRecordsKit(engine,shiftR19Kit);')
  s=replace_once(s,'shiftR14Kit=await loadShiftServiceKit(fs);','[shiftR14Kit,shiftR19Kit]=await Promise.all([loadShiftServiceKit(fs),loadShiftRecordsKit(fs)]);')
  end="'R17_BRASS']"
 s,nsub=re.subn(r'(\[\.\.\.SHIFT_MATERIALS,[^\]]+)\]',lambda m:m[1]+','+','.join("'"+n+"'" for n in names)+']',s);assert nsub==2
 out.write_text(s)
 return dict(inputSha256=hashlib.sha256(old.encode()).hexdigest(),outputSha256=hashlib.sha256(s.encode()).hexdigest(),priorR18='shiftR18Kit' in old)
p=argparse.ArgumentParser();p.add_argument('--base',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
if a.base:assert a.out;print(patch(a.base,a.out))
else:
 v58=R.parent/'hive-r17/source-commit/mmo/xash/view/loader.mjs';r18=R.parent/'hive-r18/work/source/mmo/xash/view/loader.mjs'
 result={'v58':patch(v58,D/'loader-v58plus-r19.mjs'),'r18':patch(r18,D/'loader-r18plus-r19.mjs'),'materials':names,'slotScope':[36,18,17],'workerLogicOnlyUnchanged':True}
 (D/'loader.proof.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
