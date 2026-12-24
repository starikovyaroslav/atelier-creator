// R3 native hero prop cladding: original geometry and authored signage,
// mounted tightly on existing BSP foundations; no new player collision.
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';import {execFileSync} from 'node:child_process';import {createHash} from 'node:crypto';
import * as THREE from '../../src/vendor/three.module.js';import {encodeGoldSrcModel} from '../../src/goldsrc/mdl.mjs';
const out=resolve(process.env.HIVE_SHIFT_HERO_OUT||'mmo/xash/.build/shift-hero');
const layout=JSON.parse(await readFile('mmo/xash/view/shift-vii-layout.json','utf8'));
const clerk={x:[-2.4,2.4],z:[-.8,.2],y:[0,1.15]},props=[
 ['clerk',clerk,'ОКНО VII','РЕГИСТРАЦИЯ','amber'],
 ['panel',layout.heroProps.panel.foundation,'УЗЕЛ VII','ДИАГНОСТИКА','mint'],
 ['ration',layout.heroProps.ration.foundation,'ПАЙКИ VII','РАСПРЕДЕЛЕНИЕ','amber'],
 ['regulation',layout.heroProps.regulation.foundation,'ПОРЯДОК','РЕГЛАМЕНТ VII','mint'],
 ['registry',layout.heroProps.registry.foundation,'РЕЕСТР','ЛИЧНОЕ ДЕЛО','amber'],
 ['archive',layout.heroProps.archive.foundation,'АРХИВ','КОПИИ СМЕНЫ','mint']
];
await mkdir(out,{recursive:true});
const paint=String.raw`
from PIL import Image,ImageDraw,ImageFont,ImageOps
import sys
a,b,scheme=sys.argv[1:]
fg=(232,193,119,255) if scheme=='amber' else (158,219,197,255)
im=Image.new('RGBA',(256,128),(26,37,39,255));d=ImageDraw.Draw(im)
d.rectangle((4,4,251,123),outline=fg,width=3)
d.rectangle((11,11,244,116),outline=(89,100,87,255),width=1)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
size=32
while ImageFont.truetype(font,size).getlength(a)>215:size-=1
d.text((128,20),a,font=ImageFont.truetype(font,size),anchor='mt',fill=fg)
d.line((18,68,238,68),fill=(118,126,103,255),width=2)
size=18
while ImageFont.truetype(mono,size).getlength(b)>220:size-=1
d.text((128,82),b,font=ImageFont.truetype(mono,size),anchor='mt',fill=(220,224,199,255))
sys.stdout.buffer.write(im.tobytes())
`;
const material=String.raw`
from PIL import Image,ImageOps
import sys
im=Image.open(sys.argv[1]).convert('L').resize((128,128))
im=ImageOps.autocontrast(im,cutoff=1)
lo=tuple(map(int,sys.argv[2].split(','))); hi=tuple(map(int,sys.argv[3].split(',')))
sys.stdout.buffer.write(ImageOps.colorize(im,lo,hi).convert('RGBA').tobytes())
`;
const tex=(lo,hi)=>({width:128,height:128,rgba:new Uint8Array(execFileSync('python3',['-c',material,'mmo/xash/art-source/shift-steel-v2.jpg',lo,hi],{maxBuffer:65536*2})),masked:false});
const entries=[];
for(const [key,f,title,sub,scheme] of props){
 const width=f.x[1]-f.x[0],depth=f.z[1]-f.z[0],height=f.y[1]-f.y[0],anchor=[(f.x[0]+f.x[1])/2,f.y[1]+.15,(f.z[0]+f.z[1])/2];
 const textures=[tex('28,36,39','108,126,126'),tex('47,32,19','157,121,69'),tex('15,20,22','65,77,75'),{width:256,height:128,rgba:new Uint8Array(execFileSync('python3',['-c',paint,title,sub,scheme],{maxBuffer:262144})),masked:false,fullbright:true}];
 const meshes=[];
 function add(name,g,p,texture){g.translate(p[0],p[1]-height-.15,p[2]);const a=g.attributes.position,n=g.attributes.normal,t=g.attributes.uv,position=[],normal=[],uv=[];for(let i=0;i<a.count;i++){position.push(a.getX(i)*36,-a.getZ(i)*36,a.getY(i)*36);normal.push(n.getX(i),-n.getZ(i),n.getY(i));uv.push(t.getX(i),t.getY(i));}meshes.push({name,position:Float32Array.from(position),normal:Float32Array.from(normal),uv:Float32Array.from(uv),indices:g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:a.count},(_,i)=>i),texture});g.dispose();}
 const box=(name,w,h,d,p,t)=>add(name,new THREE.BoxGeometry(w,h,d),p,t),front=depth/2;
 // Original beveled structural impression with nested stepped bands, all
 // outside the solid foundation by no more than 8cm.
 for(const side of [-1,1]){
  const x=side*(width/2-.13);
  box('pilaster',.15,height*.88,.08,[x,height*.48,front+.02],0);box('pilaster-trim',.06,height*.78,.04,[x,height*.48,front+.07],1);
  box('base-band',.24,.10,.09,[x,.12,front+.024],1);box('capital',.24,.10,.09,[x,height-.13,front+.024],1);
  for(let j=0;j<3;j++){const g=new THREE.CylinderGeometry(.025,.025,.035,8);g.rotateX(Math.PI/2);add('fastener',g,[x,height*(.27+j*.23),front+.065],1);}
 }
 box('lower-fascia',width-.1,.08,.07,[0,.12,front+.015],2);box('upper-fascia',width-.1,.12,.08,[0,height-.10,front+.02],1);
 const w=Math.min(width*.76,key==='clerk'?2.7:1.6),h=Math.min(height*.55,.58);
 box('inset-frame',w+.1,h+.12,.06,[0,height*.58,front+.02],2);
 box('bezel',w+.05,h+.05,.025,[0,height*.58,front+.058],1);
 add('sign',new THREE.PlaneGeometry(w,h),[0,height*.58,front+.075],3);
 for(let i=0;i<5;i++)box('vent',w*.56,.035,.035,[0,.24+i*.045,front+.025],2);
 if(key==='clerk'||key==='ration'){const signWidth=key==='clerk'?2.7:1.9,signY=key==='clerk'?3.05:2.65;box('upper-sign-frame',signWidth+.17,.76,.12,[0,signY,front+.02],1);box('upper-sign-back',signWidth+.08,.67,.035,[0,signY,front+.084],2);add('upper-inscription',new THREE.PlaneGeometry(signWidth,.61),[0,signY,front+.11],3);box('counter-rim',width-.08,.055,depth-.04,[0,height+.035,0],1);for(const x of [-width*.34,width*.34])for(let i=0;i<3;i++)box('record-stack',.22,.035,.19,[x,height+.07+i*.035,-depth*.15],2);}
 const model=await encodeGoldSrcModel({version:1,meshes,textures},{animated:false,targetTriangles:1600});
 const id='shift_hero_'+key,file=id+'.mdl';await writeFile(join(out,file),model.bytes);entries.push({id,key,file,anchor,bytes:model.bytes.length,triangles:model.stats.triangles,sha256:createHash('sha256').update(model.bytes).digest('hex')});
}
await writeFile(join(out,'manifest.json'),JSON.stringify({version:1,entries},null,2)+'\n');
