// Original segmented desert creature, noncombat spectacle. Meshes point
// along local +X; the client renderer supplies yaw/pitch from the path.
import * as THREE from '../../src/vendor/three.module.js';
import {encodeGoldSrcModel} from '../../src/goldsrc/mdl.mjs';
import {mkdir,writeFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {createHash} from 'node:crypto';
const out=resolve(process.env.ARRAKIS_WORM_OUT||'mmo/xash/.build/arrakis/worm');await mkdir(out,{recursive:true});
const colors=[[145,96,57],[55,37,30],[189,145,88],[107,67,43]];
function tex(rgb,i){const w=128,h=128,rgba=new Uint8Array(w*h*4);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const k=(y*w+x)*4,t=Math.sin(y*Math.PI/16)*7+Math.sin(x*.29+y*.12)*5+((x*313+y*71)%17-8);for(let c=0;c<3;c++)rgba[k+c]=Math.max(0,Math.min(255,rgb[c]+t));rgba[k+3]=255;}return{width:w,height:h,rgba,masked:false};}
const textures=colors.map(tex).map(t=>({...t,fullbright:true}));
function mesh(g,name,texture){const a=g.attributes.position,n=g.attributes.normal,uv=g.attributes.uv,p=[],norm=[],t=[];for(let i=0;i<a.count;i++){p.push(a.getX(i)*36,-a.getZ(i)*36,a.getY(i)*36);norm.push(n.getX(i),-n.getZ(i),n.getY(i));t.push(uv.getX(i),uv.getY(i));}const indices=g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:a.count},(_,i)=>i);g.dispose();return{name,position:Float32Array.from(p),normal:Float32Array.from(norm),uv:Float32Array.from(t),indices,texture};}
// Tube includes narrow overlapping ridges, not isolated balls. Geometry
// tapered into adjoining rings; the path solver aligns all segment axes.
function tube(profile,side=28,inside=false){const p=[],uv=[],idx=[];for(let i=0;i<profile.length;i++){let [x,r]=profile[i];for(let j=0;j<=side;j++){const a=j/side*Math.PI*2,fold=1+.04*Math.cos(a*3)+.025*Math.sin(a*9);p.push(x,Math.cos(a)*r*fold,Math.sin(a)*r*fold);uv.push(j/side,i/(profile.length-1));}}
 for(let i=0;i<profile.length-1;i++)for(let j=0;j<side;j++){const a=i*(side+1)+j,b=a+side+1;idx.push(...(inside?[a,b,a+1,a+1,b,b+1]:[a,a+1,b,a+1,b+1,b]));}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();return g;
}
const models=[];
async function save(id,meshes,limit){const result=await encodeGoldSrcModel({version:1,meshes,textures},{animated:false,targetTriangles:limit});const file=id+'.mdl';await writeFile(join(out,file),result.bytes);models.push({id,file,sha256:createHash('sha256').update(result.bytes).digest('hex'),bytes:result.bytes.length,triangles:result.stats.triangles});}
const body=[];for(let i=0;i<=20;i++){let x=-3.9+i*.39,r=3.75+(.25*Math.cos(i*Math.PI/2))-.22*Math.cos(x*Math.PI/7.8);body.push([x,r]);}
await save('arrakis_worm_body',[mesh(tube(body),'annular plates',0)],2000);
const head=[mesh(tube([[-3.8,3.5],[-3.0,3.8],[-2,4.1],[-1,4.2],[0,4.45],[1,4.7],[2,4.75],[2.6,4.55],[3.1,4.2]]),'armoured hood',0),mesh(tube([[3.1,4.2],[2.8,3.6],[1.8,3.1],[.4,2.2],[-1,1.1],[-2,.1]],28,true),'shadow mouth',1)];
// Closed muscular gullet behind the open three-lobed hood. The inward
// dark disk prevents sky showing through the mouth when seen from the side.
const gullet=new THREE.CircleGeometry(2.8,28);gullet.rotateY(Math.PI/2);gullet.translate(.5,0,0);head.push(mesh(gullet,'gullet shadow',1));
for(let j=0;j<30;j++){const a=j/30*Math.PI*2,r=3.6;const g=new THREE.ConeGeometry(.15,.95,5);g.rotateZ(-Math.PI/2);g.rotateX(a);g.translate(2.7,Math.cos(a)*r,Math.sin(a)*r);head.push(mesh(g,'mouth rib',2));}
for(let j=0;j<3;j++){const a=j/3*Math.PI*2;const g=new THREE.ConeGeometry(.47,2.0,7);g.rotateZ(-Math.PI/2);g.rotateX(a);g.translate(2.8,Math.cos(a)*3.3,Math.sin(a)*3.3);head.push(mesh(g,'inner mouth plate',3));}
await save('arrakis_worm_head',head,2600);
await writeFile(join(out,'manifest.json'),JSON.stringify({version:1,segmentLength:7.8,models},null,2)+'\n');
