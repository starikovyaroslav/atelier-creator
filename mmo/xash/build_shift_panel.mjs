// Original native panel cladding. The BSP foundation remains collision truth;
// visual variant is a physically mounted indicator, not a new collision hull.
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import * as THREE from '../../src/vendor/three.module.js';
import {encodeGoldSrcModel} from '../../src/goldsrc/mdl.mjs';
const out=resolve(process.env.HIVE_SHIFT_PANEL_OUT||'mmo/xash/.build/shift-panel');
const layout=JSON.parse(await readFile('mmo/xash/view/shift-vii-layout.json','utf8')),f=layout.heroProps.panel.foundation;
const anchor=[(f.x[0]+f.x[1])/2,f.y[1]+.13,(f.z[0]+f.z[1])/2],depth=f.z[1]-f.z[0],entries=[];
await mkdir(out,{recursive:true});
const paint=String.raw`
from PIL import Image,ImageDraw,ImageFont
import sys
label,scheme=sys.argv[1:]
fg={'idle':(238,182,88,255),'mismatch':(250,99,77,255),'matched':(126,238,173,255)}[scheme]
im=Image.new('RGBA',(256,128),(18,28,30,255));d=ImageDraw.Draw(im)
d.rectangle((4,4,251,123),outline=fg,width=3)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
d.text((128,17),'СЧЁТЧИК VII',font=ImageFont.truetype(font,26),fill=fg,anchor='mt')
d.line((15,56,241,56),fill=fg,width=2)
d.text((128,68),label,font=ImageFont.truetype(font,23),fill=fg,anchor='mt')
sys.stdout.buffer.write(im.tobytes())
`;
const tex=(rgb)=>({width:16,height:16,rgba:new Uint8Array(Array.from({length:256},()=>[...rgb,255]).flat()),masked:false});
for(const [mode,label] of [['idle','ОЖИДАНИЕ'],['mismatch','ОШИБКА'],['matched','ПОДТВЕРЖДЕНО']]){
 const textures=[tex([43,52,54]),tex([142,113,66]),{width:256,height:128,rgba:new Uint8Array(execFileSync('python3',['-c',paint,label,mode],{maxBuffer:262144})),masked:false,fullbright:true}];
 const meshes=[];
 function add(name,g,p,texture){g.translate(...p);const a=g.attributes.position,n=g.attributes.normal,t=g.attributes.uv,position=[],normal=[],uv=[];for(let i=0;i<a.count;i++){position.push(a.getX(i)*36,-a.getZ(i)*36,a.getY(i)*36);normal.push(n.getX(i),-n.getZ(i),n.getY(i));uv.push(t.getX(i),t.getY(i));}meshes.push({name,position:Float32Array.from(position),normal:Float32Array.from(normal),uv:Float32Array.from(uv),indices:g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:a.count},(_,i)=>i),texture});g.dispose();}
 const box=(name,w,h,d,p,t)=>add(name,new THREE.BoxGeometry(w,h,d),p,t);
 box('indicator',1.45,.72,.23,[0,.36,depth/2-.12],0);
 box('frame',1.38,.62,.035,[0,.36,depth/2+.012],1);
 add('display',new THREE.PlaneGeometry(1.30,.58),[0,.36,depth/2+.032],2);
 for(const x of [-.60,.60])box('fastener',.065,.065,.05,[x,.08,depth/2+.035],1);
 const model=await encodeGoldSrcModel({version:1,meshes,textures},{animated:false,targetTriangles:500});
 const id='shift_panel_'+mode,file=id+'.mdl';
 await writeFile(join(out,file),model.bytes);
 entries.push({id,mode,file,anchor,bytes:model.bytes.length,sha256:createHash('sha256').update(model.bytes).digest('hex')});
}
await writeFile(join(out,'manifest.json'),JSON.stringify({version:1,entries},null,2)+'\n');
