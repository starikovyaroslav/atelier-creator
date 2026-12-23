// Original first-person non-combat presentation: gloved hands holding the
// Sector VII paper permit. Native MDL geometry, not a screen overlay.
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {mkdir,readFile,writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const root=process.cwd();
const THREE=await import(pathToFileURL(join(root,'src/vendor/three.module.js')));
const {encodeGoldSrcModel}=await import(pathToFileURL(join(root,'src/goldsrc/mdl.mjs')));
const out=resolve(process.env.HIVE_PERMIT_OUT||join(root,'mmo/xash/.build/arrival-permit'));
await mkdir(out,{recursive:true});
const substrate=join(root,'mmo/xash/art-source/hive-weathered-steel.jpg');
const hash=b=>createHash('sha256').update(b).digest('hex');
const paint=String.raw`
from PIL import Image,ImageDraw,ImageFont,ImageOps
import sys,random
asset,kind=sys.argv[1:]
rng=random.Random(741)
base=Image.open(asset).convert('L')
if kind=='paper':
 im=ImageOps.colorize(base.resize((512,256)),(115,89,51),(238,219,169)).convert('RGBA')
 d=ImageDraw.Draw(im);d.rectangle((7,7,504,248),outline=(57,43,29,255),width=4)
 d.rectangle((15,15,496,240),outline=(122,89,49,255),width=2)
 bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
 mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
 d.text((24,23),'УЛЕЙ / СЕКТОР VII',font=ImageFont.truetype(mono,25),fill=(59,46,29,255))
 d.line((25,60,487,60),fill=(96,70,39,255),width=2)
 d.text((256,101),'ПРОПУСК',font=ImageFont.truetype(bold,55),anchor='mm',fill=(53,43,29,255))
 d.text((28,152),'СМЕНА · VII–17',font=ImageFont.truetype(mono,23),fill=(61,48,32,255))
 d.text((28,190),'ДОПУСК ПОДТВЕРЖДЁН',font=ImageFont.truetype(mono,19),fill=(61,48,32,255))
 d.ellipse((405,142,478,216),outline=(116,47,37,255),width=5)
 d.text((442,180),'VII',font=ImageFont.truetype(bold,28),anchor='mm',fill=(116,47,37,255))
elif kind=='leather':
 im=ImageOps.colorize(base.resize((128,128)),(22,18,16),(82,64,43)).convert('RGBA')
 d=ImageDraw.Draw(im)
 for y in range(8,120,14):d.line((3,y,125,y+3),fill=(54,43,30,255))
elif kind=='cloth':
 im=ImageOps.colorize(base.resize((128,128)),(18,23,21),(72,83,70)).convert('RGBA')
 d=ImageDraw.Draw(im)
 for x in range(0,128,4):d.line((x,0,x,127),fill=(47+rng.randrange(12),55,46,255))
else:
 im=ImageOps.colorize(base.resize((128,128)),(25,27,24),(96,91,76)).convert('RGBA')
 d=ImageDraw.Draw(im);d.rectangle((4,4,123,123),outline=(116,100,67,255),width=2)
sys.stdout.buffer.write(im.tobytes())
`;
const kinds=['paper','leather','cloth','metal'];
const textures=kinds.map(kind=>{
 const [width,height]=kind==='paper'?[512,256]:[128,128];
 return {width,height,rgba:new Uint8Array(execFileSync('python3',['-c',paint,substrate,kind],{maxBuffer:2**20})),masked:false,fullbright:kind==='paper'};
});
const meshes=[];
function add(name,g,kind,p=[0,0,0],rot=[0,0,0],scale=[1,1,1]){
 const model=new THREE.Matrix4().compose(new THREE.Vector3(...p),new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)),new THREE.Vector3(...scale));g.applyMatrix4(model);
 const a=g.attributes.position,n=g.attributes.normal,t=g.attributes.uv,position=[],normal=[],uv=[];
 // Viewmodel native local axes: X forward, Y viewer-left, Z up.
 for(let i=0;i<a.count;i++){position.push(a.getZ(i)*36,a.getX(i)*36,a.getY(i)*36);normal.push(n.getZ(i),n.getX(i),n.getY(i));uv.push(t.getX(i),t.getY(i));}
 const indices=g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:a.count},(_,i)=>i);
 meshes.push({name,position:Float32Array.from(position),normal:Float32Array.from(normal),uv:Float32Array.from(uv),indices,texture:kinds.indexOf(kind)});g.dispose();
}
const box=(n,w,h,d,p,k,rot)=>add(n,new THREE.BoxGeometry(w,h,d),k,p,rot);
function capsule(name,a,b,r1,r2,kind,segments=8){
 const av=new THREE.Vector3(...a),bv=new THREE.Vector3(...b),v=bv.clone().sub(av),mid=av.clone().add(bv).multiplyScalar(.5);
 const g=new THREE.CylinderGeometry(r2,r1,v.length(),segments);const q=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),v.normalize());
 const e=new THREE.Euler().setFromQuaternion(q);
 add(name,g,kind,mid.toArray(),[e.x,e.y,e.z]);
}
box('permit_card',.40,.245,.016,[0,-.17,.58],'metal');
add('permit_face',new THREE.PlaneGeometry(.389,.235),'paper',[0,-.17,.570],[0,Math.PI,0]);
for(const sign of [-1,1]){
 const hand=[sign*.205,-.215,.54];
 capsule('sleeve_'+sign,[sign*.36,-.48,.13],[sign*.23,-.27,.45],.106,.084,'cloth',10);
 capsule('cuff_'+sign,[sign*.25,-.30,.40],[sign*.215,-.246,.51],.092,.080,'metal',10);
 add('palm_'+sign,new THREE.SphereGeometry(1,10,7),'leather',hand,[0,0,sign*.15],[.084,.108,.060]);
 // Bent thumb and fingers close around the edges of the card.
 capsule('thumb_'+sign,[sign*.226,-.252,.527],[sign*.15,-.218,.55],.031,.024,'leather');
 add('thumbtip_'+sign,new THREE.SphereGeometry(1,8,6),'leather',[sign*.15,-.218,.55],[0,0,0],[.028,.028,.026]);
 for(let i=0;i<3;i++){
  const y=-.255+i*.055;
  capsule('finger_'+sign+'_'+i,[sign*.238,y,.57],[sign*.184,y+.012,.607],.026,.018,'leather',7);
  add('fingertip_'+sign+'_'+i,new THREE.SphereGeometry(1,7,5),'leather',[sign*.184,y+.012,.607],[0,0,0],[.020,.020,.023]);
 }
}
const result=await encodeGoldSrcModel({version:1,meshes,textures},{animated:false,targetTriangles:1800});
if(result.stats.triangles>1800||result.bytes.length>1024*1024)throw Error('permit budget exceeded');
const file='atrium_permit.mdl';await writeFile(join(out,file),result.bytes);
const v=new DataView(result.bytes.buffer,result.bytes.byteOffset,result.bytes.byteLength);
const bounds=[88,100].map(o=>[v.getFloat32(o,true),v.getFloat32(o+4,true),v.getFloat32(o+8,true)]);
const manifest={version:1,file,bytes:result.bytes.length,triangles:result.stats.triangles,sha256:hash(result.bytes),bounds,source:'original industrial gloves and permit'};
await writeFile(join(out,'manifest.json'),JSON.stringify(manifest,null,2)+'\n');console.log(manifest);
