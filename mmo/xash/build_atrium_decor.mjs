// Original narrative art kit: folded cloth standards, caged task lanterns,
// suspended freight carriage. Pure source, reproducible native MDL meshes.
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {mkdir,readFile,writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const root=process.cwd();
const THREE=await import(pathToFileURL(join(root,'src/vendor/three.module.js')));
const {encodeGoldSrcModel}=await import(pathToFileURL(join(root,'src/goldsrc/mdl.mjs')));
const out=resolve(process.env.HIVE_DECOR_OUT||join(root,'mmo/xash/.build/atrium-decor'));
const layout=JSON.parse(await readFile(join(root,'mmo/xash/view/atrium-decor-layout.json'),'utf8'));
await mkdir(out,{recursive:true});
const substrate=join(root,'mmo/xash/art-source/hive-weathered-steel.jpg');
const hash=b=>createHash('sha256').update(b).digest('hex');
const paint=String.raw`
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageChops
import sys,random,math
asset,kind=sys.argv[1:]
rng=random.Random(71392)
steel=Image.open(asset).convert('L')
if kind=='cloth':
 w,h=256,512
 noise=Image.new('L',(64,128));noise.putdata([rng.randrange(80,175) for _ in range(64*128)])
 noise=noise.resize((w,h),Image.Resampling.BICUBIC)
 im=ImageOps.colorize(noise,(40,14,17),(133,55,47)).convert('RGBA')
 d=ImageDraw.Draw(im)
 # Original heraldic sector mark and double sewn gold borders. Distressed
 # pattern has no franchise logos or borrowed images.
 d.rectangle((15,8,240,502),outline=(150,119,76,255),width=3)
 d.rectangle((22,12,233,497),outline=(81,53,39,255),width=2)
 d.line((128,45,128,440),fill=(88,38,34,255),width=2)
 # Abstract eight-point industrial gear enclosing Roman VII.
 cx,cy=128,156
 gear=[]
 for i in range(32):
  a=i*math.pi/16;r=55 if i%4 in (0,1) else 44
  gear.append((cx+math.sin(a)*r,cy+math.cos(a)*r))
 d.polygon(gear,fill=(178,141,94,255))
 d.ellipse((91,119,165,193),fill=(89,32,31,255),outline=(206,168,111,255),width=3)
 font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
 f=ImageFont.truetype(font,43);d.text((128,157),'VII',font=f,anchor='mm',fill=(219,190,126,255))
 d.polygon([(34,340),(128,401),(222,340),(222,482),(128,433),(34,482)],fill=(152,113,70,255))
 for i in range(1050):
  x=rng.randrange(256);y=rng.randrange(512);c=im.getpixel((x,y));tone=rng.randrange(-35,14)
  d.line((x,y,x+rng.randrange(1,5),y),fill=tuple(max(0,min(255,k+tone)) for k in c[:3])+(255,))
 for i in range(70):
  x=rng.choice([rng.randrange(6,23),rng.randrange(233,250)]);y=rng.randrange(20,490)
  d.line((x,y,x,y+rng.randrange(2,15)),fill=(74,43,33,255))
elif kind=='cargo-label':
 im=ImageOps.colorize(steel.resize((256,64)),(24,22,18),(93,76,45)).convert('RGBA')
 d=ImageDraw.Draw(im);d.rectangle((2,2,253,61),outline=(169,135,76,255),width=2)
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28)
 d.text((128,32),'ГРУЗ / VII',font=f,anchor='mm',fill=(214,190,126,255))
elif kind=='warm':
 im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
 for y in range(64):
  glow=max(0,1-abs(y-27)/40)
  d.line((0,y,63,y),fill=(255,int(135+104*glow),int(40+124*glow),255))
elif kind=='amber':
 im=Image.new('RGBA',(32,32),(236,150,52,255));d=ImageDraw.Draw(im);d.rectangle((2,2,29,29),outline=(255,200,94,255),width=2)
else:
 palettes={
  'iron':((13,19,21),(77,86,87)),
  'bronze':((37,28,15),(154,113,59)),
  'cargo':((29,27,24),(118,92,60)),
  'trim':((18,24,27),(104,110,104)),
  'stripe':((25,28,27),(95,88,65))
 }
 lo,hi=palettes[kind]
 im=ImageOps.colorize(steel.resize((128,128)),lo,hi).convert('RGBA')
 d=ImageDraw.Draw(im)
 if kind=='stripe':
  for x in range(-128,256,38):
   d.polygon([(x,0),(x+18,0),(x-110,128),(x-128,128)],fill=(150,109,47,255))
 for corner in [(4,4),(118,4),(4,118),(118,118)]:
  x,y=corner;d.ellipse((x,y,x+5,y+5),fill=(28,27,23,255),outline=(151,120,72,255))
sys.stdout.buffer.write(im.tobytes())
`;
const kinds=['cloth','iron','bronze','warm','amber','cargo','trim','stripe','cargo-label'];
function material(kind){
 const size=kind==='cloth'?[256,512]:kind==='cargo-label'?[256,64]:kind==='warm'?[64,64]:kind==='amber'?[32,32]:[128,128];
 const rgba=execFileSync('python3',['-c',paint,substrate,kind],{maxBuffer:2**20});
 return {width:size[0],height:size[1],rgba:new Uint8Array(rgba),masked:false,fullbright:['warm','amber'].includes(kind)};
}
const textures=kinds.map(material);
function builder(id){
 const meshes=[];
 const add=(name,g,kind,p=[0,0,0],rot=[0,0,0])=>{
  const model=new THREE.Matrix4().compose(new THREE.Vector3(...p),new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)),new THREE.Vector3(1,1,1));g.applyMatrix4(model);
  const a=g.attributes.position,n=g.attributes.normal,t=g.attributes.uv,position=[],normal=[],uv=[];
  for(let i=0;i<a.count;i++){position.push(a.getX(i)*36,-a.getZ(i)*36,a.getY(i)*36);normal.push(n.getX(i),-n.getZ(i),n.getY(i));uv.push(t.getX(i),t.getY(i));}
  const indices=g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:a.count},(_,i)=>i);
  meshes.push({name,position:Float32Array.from(position),normal:Float32Array.from(normal),uv:Float32Array.from(uv),indices,texture:kinds.indexOf(kind)});g.dispose();
 };
 const box=(n,w,h,d,x,y,z,k,r)=>add(n,new THREE.BoxGeometry(w,h,d),k,[x,y,z],r);
 const cyl=(n,rt,rb,h,x,y,z,k,r,segments=12)=>add(n,new THREE.CylinderGeometry(rt,rb,h,segments),k,[x,y,z],r);
 return {id,meshes,add,box,cyl};
}
const banner=builder('atrium_banner');
// Folded, double-sided cloth mesh with swallowtail hem. Real shape with
// vertex drape; not a rectangle painted onto the masonry.
function clothGeometry(back=false){
 const cols=12,rows=18,positions=[],uv=[],indices=[];
 for(let j=0;j<=rows;j++)for(let i=0;i<=cols;i++){
  const u=i/cols,v=j/rows,x=(u-.5)*2.1;
  const bottom=-3.05+.68*(1-Math.abs(2*u-1));
  const y=3.0+(bottom-3.0)*v;
  const z=.045*Math.sin(u*Math.PI*8)+.065*Math.sin(u*Math.PI*3+v*1.1)*(.35+v*.65)+(back?-.018:.018);
  positions.push(x,y,z);uv.push(u,1-v);
 }
 for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
  const a=j*(cols+1)+i,b=a+1,c=a+cols+1,d=c+1;
  if(back)indices.push(a,b,c,b,d,c);else indices.push(a,c,b,b,c,d);
 }
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(indices);g.computeVertexNormals();return g;
}
banner.add('cloth_front',clothGeometry(false),'cloth');
banner.add('cloth_reverse',clothGeometry(true),'cloth');
banner.cyl('crossbar',.065,.065,2.38,0,3.10,0,'bronze',[0,0,Math.PI/2]);
for(const x of [-1.12,1.12]){
 banner.cyl('bar_end',.105,.105,.15,x,3.10,0,'iron',[0,0,Math.PI/2]);
 banner.box('wall_mount',.13,.34,.22,x,3.05,-.13,'iron');
}
const lantern=builder('atrium_lantern');
const {box:lb,cyl:lc}=lantern;
lc('outer_base',.27,.20,.14,0,-.45,0,'iron');lc('bronze_base',.25,.25,.055,0,-.375,0,'bronze');
lc('warm_glass',.185,.18,.65,0,-.02,0,'warm',undefined,16);
lc('roof',.11,.29,.27,0,.42,0,'iron');lc('roof_trim',.29,.29,.045,0,.28,0,'bronze');
lc('top_knob',.075,.075,.09,0,.58,0,'bronze');
for(let i=0;i<8;i++){
 const a=i*Math.PI/4;lc('cage_'+i,.021,.021,.73,Math.cos(a)*.222,-.035,Math.sin(a)*.222,'iron',undefined,6);
}
for(const y of [-.21,.13])lc('cage_ring',.238,.238,.037,0,y,0,'bronze',undefined,16);
lb('backplate',.25,.64,.06,0,.15,-.32,'iron');lb('bracket',.075,.08,.32,0,.5,-.2,'bronze');
// Wall-fed conduit, separate from the warm glass. Original bronze collars
// and black insulated pipe run vertically along the pilaster.
for(const x of [-.25,.25]){
 lc('conduit',.038,.038,1.56,x,.11,-.29,'iron',undefined,8);
 for(const y of [-.49,.62])lc('collar',.063,.063,.085,x,y,-.29,'bronze',undefined,8);
}

const carriage=builder('atrium_carriage');
const {box:cb,cyl:cc}=carriage;
cb('body',4.15,1.68,1.62,0,0,0,'cargo');cb('top',4.45,.18,1.88,0,.91,0,'iron');cb('under',4.38,.17,1.85,0,-.94,0,'iron');
for(const x of [-1.95,-.64,.64,1.95]){
 cb('side_column',.14,1.75,1.78,x,0,0,'trim');
 for(const z of [-.84,.84])cb('brace',.12,1.7,.09,x,0,z,'bronze');
}
for(const z of [-.84,.84]){
 for(const x of [-1.31,0,1.31]){
  cb('recess_panel',1.04,1.10,.055,x,.06,z,'iron');
  cb('cargo_plate',.91,.89,.075,x,.06,z*1.04,'cargo');
 }
 for(const x of [-1.68,1.68])cb('marker',.25,.25,.13,x,-.56,z*1.09,'amber');
 cb('hazard_sill',3.88,.18,.09,0,-.69,z*1.045,'stripe');
// Mounted registry plaque reads as a distinct cargo unit, not generic box.
carriage.add('cargo_plaque',new THREE.PlaneGeometry(1.05,.26),'cargo-label',[0,.36,z*1.10],z<0?[0,Math.PI,0]:[0,0,0]);

}
for(const x of [-1.43,1.43]){
 cb('suspension',.24,.70,.27,x,1.22,0,'trim');
 cb('bogie',.84,.24,.93,x,1.58,0,'iron');
 for(const z of [-.41,.41])cc('roller',.17,.17,.12,x,1.60,z,'bronze',[Math.PI/2,0,0],10);
}
cb('front_frame',.10,1.52,1.67,-2.16,0,0,'iron');cb('rear_frame',.10,1.52,1.67,2.16,0,0,'iron');
for(const x of [-2.22,2.22]){
 cb('end_panel',.055,1.07,1.16,x,0,0,'cargo');
 cb('grille',.08,.24,1.0,x,-.47,0,'trim');
 for(const z of [-.51,.51])cb('end_light',.09,.20,.18,x,.44,z,'amber');
}
async function bake(b){
 const used=[...new Set(b.meshes.map(m=>m.texture))],remap=new Map(used.map((x,i)=>[x,i]));
 const r=await encodeGoldSrcModel({version:1,meshes:b.meshes.map(m=>({...m,texture:remap.get(m.texture)})),textures:used.map(i=>textures[i])},{animated:false,targetTriangles:1800});
 if(r.stats.triangles>1800||r.bytes.length>1024*1024)throw Error('decor mesh budget exceeded: '+b.id);
 const file=b.id+'.mdl';await writeFile(join(out,file),r.bytes);
 const d=new DataView(r.bytes.buffer,r.bytes.byteOffset,r.bytes.byteLength);
 const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
 return {id:b.id,file,sha256:hash(r.bytes),bytes:r.bytes.length,triangles:r.stats.triangles,bounds};
}
const entries=[await bake(banner),await bake(lantern),await bake(carriage)];
await writeFile(join(out,'manifest.json'),JSON.stringify({version:1,source:'original authored native decor kit',substrateSha256:hash(await readFile(substrate)),entries,placements:layout.placements},null,2)+'\n');
console.log(entries.map(x=>({id:x.id,triangles:x.triangles,bytes:x.bytes,bounds:x.bounds})));
