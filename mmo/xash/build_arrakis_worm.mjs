// Original native creature: annular armour, three lobed hood, recessed maw
// and two curved rings of teeth. Generated hide source is owned project art.
// Runtime follows the same bounded noncombat spline as before.
import * as THREE from '../../src/vendor/three.module.js';
import {encodeGoldSrcModel} from '../../src/goldsrc/mdl.mjs';
import {mkdir,writeFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
const out=resolve(process.env.ARRAKIS_WORM_OUT||'mmo/xash/.build/arrakis/worm');await mkdir(out,{recursive:true});
const hide=resolve('mmo/xash/art-source/arrakis-worm-hide.jpg');
const paint=String.raw`from PIL import Image,ImageOps,ImageEnhance
import sys, math
source=Image.open(sys.argv[1]).convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
kind=sys.argv[2]
if kind=='hide':
 im=source
elif kind=='maw':
 im=ImageOps.colorize(ImageOps.grayscale(source),(12,7,8),(111,46,33))
elif kind=='teeth':
 im=ImageOps.colorize(ImageOps.grayscale(source),(66,45,26),(233,205,148)).resize((128,128))
else:
 im=ImageOps.colorize(ImageOps.grayscale(source),(18,10,7),(148,88,52)).resize((256,256))
sys.stdout.buffer.write(im.convert('RGBA').tobytes())`;
function tex(kind,size){const rgba=new Uint8Array(execFileSync('python3',['-c',paint,hide,kind],{maxBuffer:3*1024*1024}));return {width:size,height:size,rgba,masked:false,fullbright:false};}
const textures=[tex('hide',512),tex('maw',512),tex('teeth',128),tex('lip',256)];
function mesh(g,name,texture){const a=g.attributes.position,n=g.attributes.normal,uv=g.attributes.uv,p=[],norm=[],t=[];for(let i=0;i<a.count;i++){p.push(a.getX(i)*36,-a.getZ(i)*36,a.getY(i)*36);norm.push(n.getX(i),-n.getZ(i),n.getY(i));t.push(uv.getX(i),uv.getY(i));}const indices=g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:a.count},(_,i)=>i);g.dispose();return{name,position:Float32Array.from(p),normal:Float32Array.from(norm),uv:Float32Array.from(t),indices,texture};}
// Ring vertices include matching seam, fluting, asymmetrical lobes. The rim
// bends in X rather than three separate artificial-looking spikes.
function tube(profile,side=44,inside=false){const p=[],uv=[],idx=[];const min=profile[0][0],span=profile.at(-1)[0]-min;for(let i=0;i<profile.length;i++){const [x,r,lobe=0,rim=0]=profile[i];for(let j=0;j<=side;j++){const a=j/side*Math.PI*2,petal=Math.cos(a*3+.15),fold=1+.035*Math.sin(a*13+x*.4)+.024*Math.cos(a*7-x*.6)+lobe*petal;const y=Math.cos(a)*r*fold,z=Math.sin(a)*r*fold;p.push(x+rim*petal,y,z);uv.push(j/side,(x-min)/(span||1));}}
 for(let i=0;i<profile.length-1;i++)for(let j=0;j<side;j++){const a=i*(side+1)+j,b=a+side+1;const flip=inside===(span>0);idx.push(...(flip?[a,b,a+1,a+1,b,b+1]:[a,a+1,b,a+1,b+1,b]));}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();return g;
}
// Teeth follow the curved maw wall, and taper to an asymmetric inward tip.
function fang(x,angle,r,len,base,seed){const p=[],uv=[],idx=[],sides=6,steps=5;for(let i=0;i<=steps;i++){const t=i/steps,rr=r-len*.62*t*t,xx=x+len*(.8*t-.24*t*t),radius=base*Math.pow(1-t,.72)+.012;for(let j=0;j<=sides;j++){let b=j/sides*Math.PI*2;const y=Math.cos(angle)*rr+Math.cos(angle)*Math.cos(b)*radius-Math.sin(angle)*Math.sin(b)*radius,z=Math.sin(angle)*rr+Math.sin(angle)*Math.cos(b)*radius+Math.cos(angle)*Math.sin(b)*radius;p.push(xx,y,z);uv.push(j/sides,t);}}for(let i=0;i<steps;i++)for(let j=0;j<sides;j++){const a=i*(sides+1)+j,b=a+sides+1;idx.push(a,a+1,b,a+1,b+1,b);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();return g;}
const models=[];
async function save(id,meshes,limit){const used=[...new Set(meshes.map(m=>m.texture))],selected=used.map(i=>textures[i]);for(const m of meshes)m.texture=used.indexOf(m.texture);const result=await encodeGoldSrcModel({version:1,meshes,textures:selected},{animated:false,targetTriangles:limit});const file=id+'.mdl';await writeFile(join(out,file),result.bytes);models.push({id,file,sha256:createHash('sha256').update(result.bytes).digest('hex'),bytes:result.bytes.length,triangles:result.stats.triangles});}
const body=[[-4.85,.05],[-4.65,1.3],[-4.35,2.25],[-4.0,2.95],[-3.5,3.35]];for(let i=0;i<=24;i++){const x=-3.05+i*6.1/24,t=i/24,edge=Math.pow(Math.abs(t*2-1),5),ridge=.13*Math.sin(i*Math.PI/2)+.06*Math.cos(i*Math.PI/3);body.push([x,3.7-.12*edge+ridge]);}body.push([3.5,3.35],[4.0,2.95],[4.35,2.25],[4.65,1.3],[4.85,.05]);await save('arrakis_worm_body',[mesh(tube(body),'layered annuli',0)],2700);
const head=[mesh(tube([[-4.85,.05],[-4.65,1.3],[-4.35,2.25],[-4.0,3.05],[-3.6,3.4],[-3.2,3.6],[-2.5,3.8],[-1.5,4.1],[-.5,4.3,.025],[.6,4.45,.04],[1.4,4.8,.08,.12],[2.2,4.85,.15,.28],[3.1,4.68,.18,.55],[3.55,4.35,.20,.7]],48),'three-lobed armored hood',0),
 mesh(tube([[3.55,4.35,.2,.7],[3.62,4.0,.19,.66],[3.0,3.6,.16,.45],[2.6,3.15,.14,.33]],48,true),'dark scalloped lip',3),
 mesh(tube([[2.6,3.15,.14,.33],[1.55,2.85,.09,.12],[.1,2.2,.06],[-1.4,1.55,.03],[-2.6,.15]],48,true),'recessed gullet',1)];
// Point deep inside dark mouth prevents visible background; annular dental rows.
const gullet=new THREE.CircleGeometry(.4,24);gullet.rotateY(Math.PI/2);gullet.translate(-2.55,0,0);head.push(mesh(gullet,'gullet cap',1));
for(let layer=0;layer<2;layer++)for(let j=0;j<(layer===0?33:26);j++){const n=layer===0?33:26,a=(j+.5*layer)/n*Math.PI*2,r=(layer===0?3.55:2.62)*(1+.13*Math.cos(a*3+.15));const length=(layer===0?1.05:.74)*(1+.24*Math.sin(j*2.4+layer));head.push(mesh(fang(layer===0?2.65:1.2,a,r,length,layer===0?.17:.135,j),'curved tooth',2));}
await save('arrakis_worm_head',head,6500);
await writeFile(join(out,'manifest.json'),JSON.stringify({version:1,segmentLength:7.8,models},null,2)+'\n');
