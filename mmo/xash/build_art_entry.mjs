// Build the original authored Blender props, checkpoint arches and aquila reliefs
// into local Studio MDL files. Placements are taken from the actual Hive renderer.
import * as THREE from 'three';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {join} from 'node:path';
import {buildProps,unpackModel} from '../client/props.js';
import {buildAquilas,decodeAquila} from '../client/aquila.js';
import {encodeGoldSrcModel} from '../../src/goldsrc/mdl.mjs';
import {MeshoptSimplifier} from 'meshoptimizer';
const root=process.cwd(),modelRoot=join(root,'mmo/client/models'),out=join(root,'mmo/xash/.build/art');
await mkdir(out,{recursive:true});
const readJson=async path=>JSON.parse(await readFile(path,'utf8'));
const world=await readJson(join(root,'mmo/client/world.json'));
const names=['cargo','generator','kiosk','reliquary','landmark-pier','landmark-arch','landmark-vox'];
const models=Object.fromEntries(await Promise.all(names.map(async name=>[name,await unpackModel(await readJson(join(modelRoot,name+'.json')))])));
const props=buildProps(world,models),aquila=buildAquilas(await decodeAquila(await readJson(join(modelRoot,'aquila.json'))));
const rgba=execFileSync('python3',['-c',"from PIL import Image;import sys;sys.stdout.buffer.write(Image.open(sys.argv[1]).convert('RGBA').resize((256,256)).tobytes())",join(modelRoot,'landmark-albedo.webp')],{maxBuffer:2**20});
const SIZE=256;
function toSRGB(x){return x<=.0031308?12.92*x:1.055*Math.pow(x,1/2.4)-.055;}
function paletteTexture(glow=false){
 const rgba=new Uint8Array(SIZE*SIZE*4);
 for(let y=0;y<SIZE;y++)for(let x=0;x<SIZE;x++){
  const i=(y*SIZE+x)*4,n=Math.min(215,Math.floor(y/16)*16+Math.floor(x/16)),r=Math.floor(n/36),g=Math.floor(n/6)%6,b=n%6;
  rgba.set([Math.round(toSRGB(r/5)*255),Math.round(toSRGB(g/5)*255),Math.round(toSRGB(b/5)*255),255],i);
 }
 return{width:SIZE,height:SIZE,rgba,masked:false,fullbright:glow};
}
function tintedAtlas(color,glow=false){
 const bytes=new Uint8Array(rgba);
 for(let i=0;i<bytes.length;i+=4)for(let k=0;k<3;k++)bytes[i+k]=Math.max(0,Math.min(255,Math.round(bytes[i+k]*toSRGB(color[k]))));
 return{width:256,height:256,rgba:bytes,masked:false,fullbright:glow};
}
const grouped=new Map();
for(const model of [props,aquila])for(const mesh of model.children){
 if(!mesh.isInstancedMesh)continue;
 const family=mesh.name.replace(/ (lights|body)$/,'');
 for(let i=0;i<mesh.count;i++){
  const key=family+':'+i;let instance=grouped.get(key);
  if(!instance){const m=new THREE.Matrix4();mesh.getMatrixAt(i,m);const position=new THREE.Vector3().setFromMatrixPosition(m);instance={key,family,position,matrix:m,meshes:[]};grouped.set(key,instance);}
  instance.meshes.push(mesh);
 }
}
await MeshoptSimplifier.ready;
const manifest=[];
for(const instance of grouped.values()){
 const parts=[],textures=[];const matrix=instance.matrix.clone().setPosition(0,0,0),normalMatrix=new THREE.Matrix3().getNormalMatrix(matrix);
 for(const mesh of instance.meshes){
  const g=mesh.geometry,p=g.attributes.position,n=g.attributes.normal,c=g.attributes.color,uv=g.attributes.uv;
  const glow=mesh.name.endsWith('lights');const textured=instance.family.startsWith('landmark-')&&!!uv&&!glow;
  let indices=new Uint32Array(g.index.array);const source=new Float32Array(p.count*3);
  for(let i=0;i<p.count;i++)source.set([p.getX(i),p.getY(i),p.getZ(i)],i*3);
  if(indices.length>7500){
   const [simplified]=MeshoptSimplifier.simplify(indices,source,3,7500,.04,['Permissive','Sparse']);indices=simplified;
  }
  const position=[],normal=[],uvs=[],idx=[],tmp=new THREE.Vector3();
  const avg=[0,0,0];for(let i=0;i<c.count;i++){avg[0]+=c.getX(i);avg[1]+=c.getY(i);avg[2]+=c.getZ(i);}avg.forEach((v,k)=>avg[k]=v/c.count);
  // Palette-bake untextured Blender vertex colors per triangle. Original
  // landmark albedo uses authored UVs; normal/roughness cannot be preserved in MDL.
  const texture=textures.length;textures.push(textured?tintedAtlas(avg,glow):paletteTexture(glow));
  for(let i=0;i<indices.length;i+=3){
   const ids=[indices[i],indices[i+1],indices[i+2]];
   const color=[0,0,0];for(const id of ids){color[0]+=c.getX(id);color[1]+=c.getY(id);color[2]+=c.getZ(id);}
   const ci=color.map(v=>Math.max(0,Math.min(5,Math.round(v/3*5)))),paletteIndex=ci[0]*36+ci[1]*6+ci[2],
      u=(paletteIndex%16+.5)/16,v=1-(Math.floor(paletteIndex/16)+.5)/16;
   for(const id of ids){
    tmp.fromBufferAttribute(p,id).applyMatrix4(matrix);position.push(tmp.x*36,-tmp.z*36,tmp.y*36);
    tmp.fromBufferAttribute(n,id).applyMatrix3(normalMatrix).normalize();normal.push(tmp.x,-tmp.z,tmp.y);
    uvs.push(textured?uv.getX(id):u,textured?uv.getY(id):v);idx.push(idx.length);
   }
  }
  parts.push({name:instance.family,position:Float32Array.from(position),normal:Float32Array.from(normal),uv:Float32Array.from(uvs),indices:Uint32Array.from(idx),texture});
 }
 const name='art_'+String(manifest.length).padStart(2,'0');
 const result=await encodeGoldSrcModel({version:1,meshes:parts,textures},{animated:false,targetTriangles:10000});
 await writeFile(join(out,name+'.mdl'),result.bytes);manifest.push({name,family:instance.family,x:instance.position.x,y:instance.position.y,z:instance.position.z,triangles:result.stats.triangles});
 console.log(name,instance.family,result.stats.triangles);
}
// Original in-world sign text/positions from gothic.js, preserving the
// authored aquila icon and visible district identities in the native client.
const signs=[
 ['PORTA VII','ADEPTUS / MANUFACTORUM',0,8.3,-17.99,7.1,1.55,0],
 ['MERCATUS VII','NECROMUNDA / IMPERIAL TITHE',0,5.51,.64,8.5,1.65,0],
 ['TRANSITUM','HABITAT / ПРОХОД',0,5.51,-.64,8.5,1.65,Math.PI],
 ['MERCATUS','НИЖНИЙ РЫНОК',-10.7,4.4,11,6.8,1.65,Math.PI/2],
 ['SUMP MARKET','РАЦИОНЫ / ТОПЛИВО',10.7,4.4,11,6.8,1.65,-Math.PI/2],
 ['TRANSIT-07','HABITAT / ВЫХОД',0,8.9,21.7,6.8,1.65,0],
 ['FORGE DISTRICT','МАНУФАКТОРИУМ',0,12.2,-28.3,6.8,1.65,0]
];
const paintSign=String.raw`
from PIL import Image,ImageDraw,ImageFont
import sys
icon,title,subtitle=sys.argv[1:]
im=Image.new('RGBA',(512,128),(41,35,29,255));d=ImageDraw.Draw(im)
d.rectangle((4,4,507,123),outline=(178,144,83,255),width=4);d.rectangle((9,9,502,118),outline=(83,70,52,255),width=2)
g=Image.open(icon).convert('RGBA');g.thumbnail((106,98));im.alpha_composite(g,(12,64-g.height//2))
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
d.text((125,18),title,font=ImageFont.truetype(font,32),fill=(237,218,174,255));d.text((126,67),subtitle,font=ImageFont.truetype(font,20),fill=(184,166,126,255));d.line((125,100,490,100),fill=(126,100,58,255),width=2)
sys.stdout.buffer.write(im.tobytes())
`;
for(const [title,subtitle,x,y,z,w,h,angle] of signs){
 const position=[],normal=[],uv=[],indices=[0,1,2,0,2,3,2,1,0,3,2,0];
 for(const [u,v] of [[0,0],[1,0],[1,1],[0,1]]){
  const X=(u-.5)*w,Y=(v-.5)*h;position.push(X*Math.cos(angle)*36,X*Math.sin(angle)*36,Y*36);normal.push(Math.sin(angle),-Math.cos(angle),0);uv.push(u,v);
 }
 const pixels=execFileSync('python3',['-c',paintSign,join(modelRoot,'aquila.png'),title,subtitle],{maxBuffer:2**20});
 const result=await encodeGoldSrcModel({version:1,meshes:[{name:'sign',position:Float32Array.from(position),normal:Float32Array.from(normal),uv:Float32Array.from(uv),indices:Uint32Array.from(indices),texture:0}],textures:[{width:512,height:128,rgba:pixels,masked:false,fullbright:true}]},{animated:false,targetTriangles:100});
 const name='art_'+String(manifest.length).padStart(2,'0');await writeFile(join(out,name+'.mdl'),result.bytes);manifest.push({name,family:'sign',x,y,z,triangles:result.stats.triangles,label:title});
}
await writeFile(join(out,'manifest.json'),JSON.stringify(manifest,null,2)+'\n');
console.log('Authored instances converted:',manifest.length);
