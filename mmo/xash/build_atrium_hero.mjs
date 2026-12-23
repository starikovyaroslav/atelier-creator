// Original low-poly native Atrium service fixtures. Baked surface from the
// existing authored weathered steel substrate, no proprietary game assets.
// Run from repository root: node mmo/xash/build_atrium_hero.mjs
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const root=process.cwd();
const THREE=await import(pathToFileURL(join(root,'src/vendor/three.module.js')));
const {encodeGoldSrcModel}=await import(pathToFileURL(join(root,'src/goldsrc/mdl.mjs')));
const layout=JSON.parse(await readFile(resolve(process.env.HIVE_HERO_LAYOUT||join(root,'mmo/xash/view/atrium-layout.json')),'utf8'));
const out=resolve(process.env.HIVE_HERO_OUT||join(root,'mmo/xash/.build/atrium-hero'));
await mkdir(out,{recursive:true});
const substrate=join(root,'mmo/xash/art-source/hive-weathered-steel.jpg');
const hash=b=>createHash('sha256').update(b).digest('hex');
const paint=String.raw`
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageOps
import sys
asset,kind=sys.argv[1:]
base=Image.open(asset).convert('RGB')
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
if kind=='sign':
 im=ImageOps.colorize(ImageOps.grayscale(base).resize((512,128)),(21,26,27),(65,70,69)).convert('RGBA')
 d=ImageDraw.Draw(im);d.rectangle((5,5,506,122),outline=(169,141,86,255),width=4);d.rectangle((12,12,499,115),outline=(83,75,60,255),width=1)
 d.text((24,13),'СЕРВИС VII',font=ImageFont.truetype(font,46),fill=(240,220,174,255))
 d.text((26,77),'МОСТ / ВЕРХНИЙ ЯРУС ↑',font=ImageFont.truetype(mono,21),fill=(213,190,144,255))
elif kind=='screen':
 im=Image.new('RGBA',(256,256),(13,30,30,255));d=ImageDraw.Draw(im)
 for y in range(0,256,5):d.line((0,y,255,y),fill=(15,35,34,255))
 d.rectangle((6,6,249,249),outline=(63,140,124,255),width=2)
 d.text((18,17),'УЗЕЛ VII',font=ImageFont.truetype(font,30),fill=(171,231,198,255))
 d.line((18,57,237,57),fill=(73,165,146,255),width=2)
 f=ImageFont.truetype(mono,20)
 d.text((18,72),'06:00  СИРЕНА',font=f,fill=(139,219,192,255))
 d.text((18,108),'06:03  УЗЕЛ',font=f,fill=(139,219,192,255))
 d.text((18,144),'06:14  РЕЕСТР',font=f,fill=(226,184,100,255))
 d.rectangle((16,189,238,231),outline=(55,114,107,255),width=2)
 d.text((25,201),'СВЕРКА  /  VII',font=ImageFont.truetype(mono,19),fill=(141,202,175,255))
elif kind=='ration-label':
 im=ImageOps.colorize(ImageOps.grayscale(base).resize((256,128)),(24,28,30),(62,71,70)).convert('RGBA')
 d=ImageDraw.Draw(im);d.rectangle((4,4,251,123),outline=(168,143,86,255),width=3)
 d.text((128,24),'ПАЁК VII',font=ImageFont.truetype(font,35),anchor='mt',fill=(240,211,149,255))
 d.text((128,83),'ВЕДОМОСТЬ',font=ImageFont.truetype(mono,19),anchor='mt',fill=(180,216,195,255))
elif kind in ('ration-yes','ration-no'):
 ok=kind=='ration-yes';im=Image.new('RGBA',(256,128),(13,42,30,255) if ok else (45,19,17,255));d=ImageDraw.Draw(im)
 color=(126,231,173,255) if ok else (241,117,84,255)
 d.rectangle((4,4,251,123),outline=color,width=3)
 d.text((128,25),'И. ГРАНТ',font=ImageFont.truetype(mono,26),anchor='mt',fill=color)
 d.text((128,70),'ВЫДАН' if ok else 'УДЕРЖАН',font=ImageFont.truetype(font,29),anchor='mt',fill=color)
elif kind in ('amber','mint','red'):
 colors={'amber':(234,172,78),'mint':(118,222,190),'red':(213,82,62)}
 im=Image.new('RGBA',(32,32),colors[kind]+(255,));d=ImageDraw.Draw(im);d.rectangle((2,2,29,29),outline=(38,38,33,255),width=1)
else:
 palettes={'body':((38,47,49),(113,131,129)),'dark':((24,32,34),(78,91,92)),'brass':((62,43,25),(206,169,95)),'paint':((35,43,42),(100,126,113))}
 low,high=palettes[kind]
 im=ImageOps.colorize(ImageOps.grayscale(base).resize((128,128)),low,high).convert('RGBA')
 d=ImageDraw.Draw(im);d.rectangle((1,1,126,126),outline=tuple(max(0,c-8) for c in low)+(255,),width=2)
sys.stdout.buffer.write(im.tobytes())
`;
function material(kind){
 const size=kind==='sign'?[512,128]:kind==='screen'?[256,256]:kind.startsWith('ration-')?[256,128]:['amber','mint','red'].includes(kind)?[32,32]:[128,128];
 const rgba=execFileSync('python3',['-c',paint,substrate,kind],{maxBuffer:2**20});
 return {width:size[0],height:size[1],rgba:new Uint8Array(rgba),masked:false,fullbright:['screen','sign','amber','mint','red','ration-label','ration-yes','ration-no'].includes(kind)};
}
const materialNames=['body','dark','brass','paint','amber','mint','red','screen','sign','ration-label','ration-yes','ration-no'];
const textures=materialNames.map(material);
function builder(id,facing){
 const meshes=[];
 const yaw=new THREE.Matrix4().makeRotationY(facing);
 const add=(name,g,kind,p=[0,0,0],rot=[0,0,0])=>{
  const model=new THREE.Matrix4().compose(new THREE.Vector3(...p),new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)),new THREE.Vector3(1,1,1));
  model.premultiply(yaw);g.applyMatrix4(model);
  const a=g.attributes.position,n=g.attributes.normal,t=g.attributes.uv,position=[],normal=[],uv=[];
  for(let i=0;i<a.count;i++){position.push(a.getX(i)*36,-a.getZ(i)*36,a.getY(i)*36);normal.push(n.getX(i),-n.getZ(i),n.getY(i));uv.push(t.getX(i),t.getY(i));}
  const indices=g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:a.count},(_,i)=>i);
  meshes.push({name,position:Float32Array.from(position),normal:Float32Array.from(normal),uv:Float32Array.from(uv),indices,texture:materialNames.indexOf(kind)});g.dispose();
 };
 const box=(name,w,h,d,x,y,z,kind,rot)=>add(name,new THREE.BoxGeometry(w,h,d),kind,[x,y,z],rot);
 const cyl=(name,r,h,x,y,z,kind,rot)=>add(name,new THREE.CylinderGeometry(r,r,h,12),kind,[x,y,z],rot);
 const panel=(name,w,h,x,y,z,kind,rot)=>add(name,new THREE.PlaneGeometry(w,h),kind,[x,y,z],rot);
 return {id,meshes,box,cyl,panel};
}
async function bake(b,anchor,foundation=null){
 // Strip unused textures for each MDL; limits are deliberately tight.
 const used=[...new Set(b.meshes.map(m=>m.texture))],remap=new Map(used.map((x,i)=>[x,i]));
 const verticalOffset=foundation?(anchor[1]-foundation.y[0])*36:0;
 const meshes=b.meshes.map(m=>{
  const position=Float32Array.from(m.position);for(let i=2;i<position.length;i+=3)position[i]-=verticalOffset;
  return {...m,position,texture:remap.get(m.texture)};
 });
 const r=await encodeGoldSrcModel({version:1,meshes,textures:used.map(i=>textures[i])},{animated:false,targetTriangles:1800});
 if(r.stats.triangles>1800||r.bytes.length>1024*1024)throw Error('hero asset budget exceeded');
 const file=b.id+'.mdl';await writeFile(join(out,file),r.bytes);
 const dv=new DataView(r.bytes.buffer,r.bytes.byteOffset,r.bytes.byteLength);
 const bounds=[88,100].map(o=>[dv.getFloat32(o,true),dv.getFloat32(o+4,true),dv.getFloat32(o+8,true)]);
 return {id:b.id,file,sha256:hash(r.bytes),bytes:r.bytes.length,triangles:r.stats.triangles,textures:r.stats.textures,anchor,nativeYaw:0,bounds,foundation};
}
const c=builder('atrium_archive_console',-Math.PI/2);
const {box,cyl,panel}=c;
// Main cast-iron console above the BSP pedestal. Layered panel, arched cap,
// angled glowing display, cooling fins, cable conduits and brass fastenings.
box('shoe',1.72,.13,.86,0,.86,0,'brass');
box('cabinet',1.52,.83,.72,0,1.30,0,'body');
box('cap',1.65,.12,.84,0,1.74,0,'dark');
box('hood',1.24,.23,.65,0,1.88,-.04,'body');
box('hood_trim',1.28,.07,.69,0,1.99,-.04,'brass');
box('screen_rim',1.00,.58,.12,-.05,1.53,.39,'brass',[-.10,0,0]);
box('screen_bezel',.90,.48,.07,-.05,1.53,.455,'dark',[-.10,0,0]);
panel('audit_display',.81,.405,-.05,1.53,.502,'screen',[-.10,0,0]);
box('control_strip',1.08,.22,.21,0,1.05,.43,'dark',[-.25,0,0]);
for(let i=0;i<5;i++)cyl('switch'+i,.042,.055,-.36+i*.155,1.09,.55,i===3?'amber':i===4?'red':'mint',[Math.PI/2,0,0]);
for(const x of [-.64,.64]){
 box('rib',.08,.69,.78,x,1.27,0,'brass');
 for(let i=0;i<5;i++)box('cooling_fin',.17,.045,.58,x,1.05+i*.13,-.055,'dark');
 for(const y of [.98,1.62])cyl('bolt',.04,.045,x,y,.39,'brass',[Math.PI/2,0,0]);
}
for(const x of [-.49,.49]){cyl('conduit',.067,.55,x,1.62,-.43,'paint');cyl('collar',.095,.075,x,1.90,-.43,'brass');}
box('bottom_access',.98,.20,.055,0,.96,.37,'paint');
const sign=builder('atrium_service_sign',-Math.PI/2);
sign.box('sign_frame',2.55,.61,.09,0,0,0,'body');
sign.box('sign_bezel',2.47,.54,.035,0,0,.055,'brass');
sign.panel('service_text',2.37,.46,0,0,.078,'sign');
for(const x of [-1.22,1.22])for(const y of [-.23,.23])sign.cyl('bolt',.028,.04,x,y,.074,'brass',[Math.PI/2,0,0]);
// Real wall-side ration counter beyond the native gate. Solid BSP footing
// matches cabinet footprint; green/red issued record is a separate native
// model attached to the front, selected only by the RPG branch.
const ration=builder('atrium_ration_counter',Math.PI/2);
ration.box('foot',1.40,.11,.93,0,.76,0,'brass');
ration.box('cabinet',1.31,.86,.75,0,1.22,0,'body');
ration.box('cap',1.44,.14,.90,0,1.71,0,'dark');
ration.box('bezel',1.12,.51,.10,0,1.91,.37,'brass');
ration.panel('label',.99,.40,0,1.91,.425,'ration-label');
ration.box('status_frame',.99,.40,.09,0,1.33,.39,'dark');
ration.box('tray',1.19,.07,.87,0,.84,0,'brass');
ration.box('reader',.36,.18,.11,-.36,1.08,.41,'dark');
ration.cyl('reader_light',.042,.05,-.36,1.08,.48,'amber',[Math.PI/2,0,0]);
for(const x of [-.61,.61]){
 ration.box('rib',.08,.89,.77,x,1.18,0,'brass');
 for(const y of [.96,1.48])ration.cyl('bolt',.039,.042,x,y,.40,'brass',[Math.PI/2,0,0]);
}
const marker=(id,kind)=>{
 const m=builder(id,Math.PI/2);
 m.box('record_bezel',.90,.35,.035,0,0,0,'dark');
 m.panel('record',.82,.30,0,0,.023,kind);
 return m;
};
const yes=marker('atrium_ration_yes','ration-yes'),no=marker('atrium_ration_no','ration-no');
const hero=layout.heroProps;
if(!hero?.archive?.foundation||!hero.serviceSign?.anchor||!hero.ration?.foundation||!hero.rationStatus?.anchor)throw Error('Missing authored hero prop placement');
const entries=[await bake(c,hero.archive.anchor,hero.archive.foundation),await bake(sign,hero.serviceSign.anchor),await bake(ration,hero.ration.anchor,hero.ration.foundation),await bake(yes,hero.rationStatus.anchor),await bake(no,hero.rationStatus.anchor)];
await writeFile(join(out,'manifest.json'),JSON.stringify({version:1,source:'original native hero kit; authored substrate',substrateSha256:hash(await readFile(substrate)),entries},null,2)+'\n');
console.log(entries.map(x=>({id:x.id,triangles:x.triangles,bytes:x.bytes,bounds:x.bounds,anchor:x.anchor})));
