// Reuse the project's original cast heraldry, reliquary, cargo and generator
// models. Only the local story-specific decree and cloth graphic are new art;
// use the existing native MDL encoder, not a proprietary asset extractor.
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {encodeGoldSrcModel} from '../../../src/goldsrc/mdl.mjs';
const [art,materials,out]=process.argv.slice(2).map(resolveArg);
function resolveArg(s){return resolve(s);}
if(!out)throw Error('usage: node build_shift_lore.mjs ORIGINAL_NATIVE_ART MATERIALS OUTPUT');
await mkdir(out,{recursive:true});
const sha=b=>createHash('sha256').update(b).digest('hex');
const entries=[];
async function add(id,bytes,source){const file=id+'.mdl';await writeFile(join(out,file),bytes);entries.push({id,file,source,bytes:bytes.length,sha256:sha(bytes)});}
const original=[
 ['hive_aquila_large','art_25'],['hive_aquila_gantry','art_24'],['hive_reliquary','art_12'],['hive_cargo','art_00'],['hive_generator','art_06']
];
for(const [id,name] of original){
 const b=await readFile(join(art,name+'.mdl'));await add(id,b,{kind:'original-native-art',file:name+'.mdl',sha256:sha(b)});
}
const icon=resolve('mmo/client/models/aquila.png'),cloth=join(materials,'AT_FABRIC.tga');
const paint=String.raw`
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageEnhance
import sys
mode,src,icon=sys.argv[1:]
g=Image.open(icon).convert('RGBA')
font='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def text(d,x,y,s,size,fill):
 f=ImageFont.truetype(font,size);d.text((x,y),s,font=f,fill=fill,anchor='mm',stroke_width=0)
if mode=='banner':
 W,H=256,512;cloth=Image.open(src).convert('L').resize((W,H),Image.Resampling.BICUBIC)
 cloth=ImageOps.autocontrast(cloth,cutoff=3)
 im=ImageOps.colorize(cloth,(32,11,12),(105,39,29)).convert('RGBA');d=ImageDraw.Draw(im)
 gold=(160,123,67,255);light=(219,173,97,255);d.rectangle((5,6,250,505),outline=gold,width=3);d.rectangle((12,13,243,498),outline=(105,74,38),width=2)
 for y in (28,381,437,480):d.line((22,y,234,y),fill=gold,width=2)
 g.thumbnail((216,140));im.alpha_composite(g,((W-g.width)//2,105))
 text(d,128,64,'IMPERIUM',22,light);text(d,128,241,'VII',86,light)
 text(d,128,313,'OFFICIUM',25,light);text(d,128,348,'ET FIDES',24,light)
 text(d,128,404,'SECTOR VII',22,light);text(d,128,459,'ДОЛГ',25,light)
else:
 W,H=512,128;im=Image.new('RGBA',(W,H),(31,25,19,255));d=ImageDraw.Draw(im);gold=(178,139,75,255)
 d.rectangle((5,5,W-6,H-6),outline=gold,width=4);d.rectangle((12,12,W-13,H-13),outline=(92,69,39),width=2)
 g.thumbnail((105,85));im.alpha_composite(g,(21,40));d.text((142,29),'ADEPTUS ADMINISTRATUM',font=ImageFont.truetype(font,23),fill=(244,221,169),anchor='lt')
 d.line((142,59,482,59),fill=gold,width=2);d.text((142,70),'ОТДЕЛ ДЕСЯТИНЫ · VII',font=ImageFont.truetype(font,20),fill=(227,193,126),anchor='lt')
sys.stdout.buffer.write(im.tobytes())`;
async function surface(id,w,h,width,height,mode){
 const rgba=execFileSync('python3',['-c',paint,mode,cloth,icon],{maxBuffer:2*1024*1024});
 const position=[],normal=[],uv=[],indices=[];
 // A shallow folded cloth panel facing +global z, not a fullbright overlay;
 // actual face normal in native coordinates looks towards entry (negative Y).
 const folds=mode==='banner'?8:1;
 for(let i=0;i<=folds;i++){
  const u=i/folds,depth=mode==='banner'?Math.cos(i*Math.PI)*.038:0;
  for(const v of [0,1]){position.push((u-.5)*w*36,-depth*36,v*h*36);normal.push(0,-1,0);uv.push(u,v);}
  if(i<folds){const k=2*i;indices.push(k,k+2,k+3,k,k+3,k+1,k+3,k+2,k,k+1,k+3,k);}
 }
 const result=await encodeGoldSrcModel({version:1,meshes:[{name:id,position:Float32Array.from(position),normal:Float32Array.from(normal),uv:Float32Array.from(uv),indices:Uint32Array.from(indices),texture:0}],textures:[{width,height,rgba,masked:false,fullbright:false}]},{animated:false,targetTriangles:100});
 await add(id,result.bytes,{kind:'original-story-graphic',icon:'mmo/client/models/aquila.png',iconSha256:sha(await readFile(icon)),clothSha256:sha(await readFile(cloth)),mode});
}
await surface('hive_banner',1.68,3.65,256,512,'banner');
await surface('hive_decree',5.40,.86,512,128,'decree');
await writeFile(join(out,'manifest.json'),JSON.stringify({version:1,entries},null,2)+'\n');
console.log('Original native lore pack',entries.map(e=>[e.id,e.bytes]));
