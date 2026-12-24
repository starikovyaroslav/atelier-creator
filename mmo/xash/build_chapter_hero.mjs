// Authored functional prop cladding and readable signs. Each cabinet has
// a solid BSP foundation; native MDL detailing hugs that footprint.
import {join,resolve} from 'node:path';
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import * as THREE from '../../src/vendor/three.module.js';
import {encodeGoldSrcModel} from '../../src/goldsrc/mdl.mjs';
const root=process.cwd(),out=resolve(process.env.HIVE_CHAPTER_HERO_OUT||join(root,'mmo/xash/.build/chapter-hero'));
const signs={
 tithe:{westBox:['А–17','ПРОВИЗИЯ','amber'],eastBox:['Б–04','ФИЛЬТРЫ','mint'],ledger:['РЕЕСТР','ДЕСЯТИНА VII','mint']},
 vox:{diagnostic:['18 / 24 В','ДИАГНОСТИКА','amber'],reserve:['РЕЗЕРВ','МОДУЛЬ 24 В','mint'],filter:['ФИЛЬТР','ВОЗДУХ','mint'],distribution:['ПИТАНИЕ','СТАБИЛИЗАЦИЯ','amber'],relay:['VII–24','ВОКС / СИГНАЛ','mint']},
 verdict:{docket:['ДЕЛО VII','ЛИЧНЫЙ АРХИВ','mint'],stock:['120 / 86 / 34','РЕЗЕРВ ПАЙКОВ','amber'],council:['СОВЕТ','РАСПРЕДЕЛЕНИЕ','amber']},
 epilogue:{notice:['СМЕНА VII','ВЕДОМОСТЬ','mint']},
 basin:{waterRack:['ВОДА','ДВЕ МЕРЫ','mint'],station:['РЕЗЕРВ','КОНДЕНСАТОР','amber']}
};
const paint=String.raw`
from PIL import Image,ImageDraw,ImageFont
import sys
a,b,scheme=sys.argv[1:]
fg=(235,185,116,255) if scheme=='amber' else (157,220,191,255)
im=Image.new('RGBA',(256,128),(19,29,30,255));d=ImageDraw.Draw(im)
d.rectangle((3,3,252,124),outline=fg,width=3);d.rectangle((11,12,244,116),outline=(67,89,87,255),width=1)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
size=36
while ImageFont.truetype(font,size).getlength(a)>218:size-=1
d.text((128,24),a,anchor='mt',font=ImageFont.truetype(font,size),fill=fg)
d.line((20,74,236,74),fill=(91,115,107,255),width=2)
size=20
while ImageFont.truetype(mono,size).getlength(b)>215:size-=1
d.text((128,85),b,anchor='mt',font=ImageFont.truetype(mono,size),fill=(206,211,191,255))
sys.stdout.buffer.write(im.tobytes())
`;
function texture(rgb){const rgba=new Uint8Array(32*32*4);for(let i=0;i<32*32;i++){const x=i%32,y=i>>5,m=(x===0||x===31||y===0||y===31)?-.22:0;for(let c=0;c<3;c++)rgba[i*4+c]=Math.max(0,Math.min(255,rgb[c]+m*rgb[c]));rgba[i*4+3]=255;}return{width:32,height:32,rgba,masked:false};}
const plate=texture([43,54,55]),brass=texture([162,126,71]),dark=texture([23,29,29]);
for(const [zone,labels] of Object.entries(signs)){
 const layout=JSON.parse(await readFile(join(root,'mmo/xash/view/'+(zone==='basin'?'arrakis':zone)+'-layout.json'),'utf8')),dest=join(out,zone);await mkdir(dest,{recursive:true});const manifest=[];
 const variants=zone==='epilogue'?[['notice',['ПОРЯДОК','ВЕДОМСТВО','amber'],'order'],['notice',['ДВЕ ПЕЧАТИ','СОВЕТ И ЖИТЕЛИ','mint'],'compromise'],['notice',['ОБЩИНА','ОТКРЫТЫЙ РЕЗЕРВ','mint'],'residents']]:Object.entries(labels).map(([key,label])=>[key,label,null]);
 for(const [key,label,condition] of variants){
  const f=layout.heroProps[key].foundation,x=(f.x[0]+f.x[1])/2,z=(f.z[0]+f.z[1])/2,y=f.y[0],width=f.x[1]-f.x[0],depth=f.z[1]-f.z[0],height=f.y[1]-y;
  const id='hive_'+zone+'_'+key.toLowerCase()+(condition?'_'+condition:''),meshes=[],anchorOffset=height+.12;
  const tex={width:256,height:128,rgba:new Uint8Array(execFileSync('python3',['-c',paint,...label],{maxBuffer:262144})),masked:false,fullbright:true};
  function add(name,g,p,texture){g.translate(p[0],p[1]-anchorOffset,p[2]);const a=g.attributes.position,n=g.attributes.normal,t=g.attributes.uv,position=[],normal=[],uv=[];for(let i=0;i<a.count;i++){position.push(a.getX(i)*36,-a.getZ(i)*36,a.getY(i)*36);normal.push(n.getX(i),-n.getZ(i),n.getY(i));uv.push(t.getX(i),t.getY(i));}meshes.push({name,position:Float32Array.from(position),normal:Float32Array.from(normal),uv:Float32Array.from(uv),indices:g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:a.count},(_,i)=>i),texture});g.dispose();}
  const box=(name,w,h,d,p,tex)=>add(name,new THREE.BoxGeometry(w,h,d),p,tex);
  // 2cm surface-mounted rail and panel, not a walk-through freestanding prop.
  for(const sign of [-1,1]){
   box('side-rail',.10,height*.80,.08,[sign*(width/2-.15),height*.49,depth/2+.025],1);
   box('crossbar',width-.12,.075,.06,[0,sign>0?height-.13:.19,depth/2+.026],1);
   for(let i=0;i<3;i++){const g=new THREE.CylinderGeometry(.035,.035,.035,8);g.rotateX(Math.PI/2);add('bolt',g,[sign*(width/2-.15),height*(.22+i*.28),depth/2+.077],2);}
  }
  const w=Math.min(width*.78,1.85),h=Math.min(height*.52,.75),sy=height*.58;
  box('plate',w+.08,h+.08,.08,[0,sy,depth/2+.045],0);
  box('bezel',w+.025,h+.025,.025,[0,sy,depth/2+.091],1);
  add('inscription',new THREE.PlaneGeometry(w,h),[0,sy,depth/2+.107],3);
  for(let i=0;i<5;i++)box('vent',w*.65,.043,.065,[0,.29+i*.054,depth/2+.036],2);
  const encoded=await encodeGoldSrcModel({version:1,meshes,textures:[plate,brass,dark,tex]},{animated:false,targetTriangles:1400});
  const file=id+'.mdl';await writeFile(join(dest,file),encoded.bytes);
  manifest.push({id,key,condition,file,anchor:[x,y+anchorOffset,z],bytes:encoded.bytes.length,sha256:createHash('sha256').update(encoded.bytes).digest('hex'),triangles:encoded.stats.triangles});
 }
 await writeFile(join(dest,'manifest.json'),JSON.stringify({version:1,zone,entries:manifest},null,2)+'\n');
}
