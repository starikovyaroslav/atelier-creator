// GoldSrc Studio Model v10 writer. Format fields follow the published HL SDK
// studio.h structures; triangles use legal one-triangle strips. No SDK code.
import {MeshoptSimplifier} from 'meshoptimizer';
import {createRig} from './rig.mjs';

const LIMITS={verts:1800,parts:32,textures:100,triangles:16000};
const align4=n=>(n+3)&~3;
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
class Binary {
  constructor(){this.buf=new Uint8Array(2**24);this.dv=new DataView(this.buf.buffer);this.pos=0;}
  reserve(n){const o=this.pos;this.pos=align4(o+n);if(this.pos>this.buf.length)throw new Error('MDL слишком велик');return o;}
  i(o,v){this.dv.setInt32(o,v,true)}
  s(o,v){this.dv.setInt16(o,v,true)}
  u(o,v){this.dv.setUint16(o,v,true)}
  f(o,v){this.dv.setFloat32(o,v,true)}
  str(o,value,n){const bytes=new TextEncoder().encode(value);if(bytes.length>=n)throw new Error('Имя MDL слишком длинное');this.buf.set(bytes,o);}
  vec(o,values){for(let i=0;i<3;i++)this.f(o+i*4,values[i]);}
  finish(){return this.buf.slice(0,this.pos)}
}
// Quantize into a 256-color adaptive palette. 255 is reserved for alpha-tested
// pixels; the color of visible pixels never aliases the transparent index.
export function quantizeTexture(texture) {
  const {width,height,rgba,masked}=texture;
  if(width<1||height<1||width>512||height>512||rgba.length!==width*height*4)throw new Error('Некорректная текстура');
  const bins=new Map(),pixelKeys=new Int32Array(width*height);
  for(let i=0;i<pixelKeys.length;i++){
    const j=i*4;if(masked&&rgba[j+3]<128){pixelKeys[i]=-1;continue;}
    const r=rgba[j],g=rgba[j+1],b=rgba[j+2],key=(r>>3)*1024+(g>>3)*32+(b>>3);pixelKeys[i]=key;
    let h=bins.get(key);if(!h){h={key,r:0,g:0,b:0,n:0};bins.set(key,h);}h.r+=r;h.g+=g;h.b+=b;h.n++;
  }
  const items=[...bins.values()].map(h=>({...h,r:h.r/h.n,g:h.g/h.n,b:h.b/h.n}));
  function cluster(points){
    const ranges=['r','g','b'].map(k=>{let lo=Infinity,hi=-Infinity;for(const p of points){lo=Math.min(lo,p[k]);hi=Math.max(hi,p[k]);}return hi-lo;});
    const axis=['r','g','b'][ranges.indexOf(Math.max(...ranges))];return{points,axis,score:points.length>1?Math.max(...ranges)*Math.sqrt(points.reduce((s,p)=>s+p.n,0)):0};
  }
  const groups=items.length?[cluster(items)]:[];
  while(groups.length<(masked?255:256)){
    let best=0;for(let i=1;i<groups.length;i++)if(groups[i].score>groups[best].score)best=i;
    const g=groups[best];if(!g||g.score<=0)break;const list=g.points.sort((a,b)=>a[g.axis]-b[g.axis]);
    const half=list.reduce((s,p)=>s+p.n,0)/2;let total=0,split=0;while(split<list.length-1&&total<half)total+=list[split++].n;
    groups.splice(best,1,cluster(list.slice(0,Math.max(1,split))),cluster(list.slice(Math.max(1,split))));
  }
  const palette=new Uint8Array(768),mapping=new Map(),indexed=new Uint8Array(pixelKeys.length);
  groups.forEach((g,i)=>{let sum=0;const color=[0,0,0];for(const p of g.points){sum+=p.n;color[0]+=p.r*p.n;color[1]+=p.g*p.n;color[2]+=p.b*p.n;mapping.set(p.key,i);}if(sum)palette.set(color.map(c=>Math.round(c/sum)),i*3);});
  if(masked)palette.set([0,0,255],765);
  for(let i=0;i<indexed.length;i++)indexed[i]=pixelKeys[i]<0?255:mapping.get(pixelKeys[i])??0;
  return{...texture,indexed,palette};
}
function validateSnapshot(snapshot) {
  if(snapshot.version!==1||!snapshot.meshes?.length||!snapshot.textures?.length||snapshot.textures.length>LIMITS.textures)throw new Error('Некорректный снимок Atelier');
  for(const m of snapshot.meshes){
    const n=m.position.length/3;
    if(!Number.isInteger(n)||m.normal.length!==n*3||m.uv.length!==n*2||m.indices.length%3||m.texture<0||m.texture>=snapshot.textures.length)throw new Error('Некорректный меш');
    for(const x of m.position)if(!Number.isFinite(x))throw new Error('Неконечная координата');
    for(const x of m.indices)if(x>=n)throw new Error('Индекс за диапазоном');
  }
}
async function reduce(snapshot,targetTriangles) {
  await MeshoptSimplifier.ready;if(!MeshoptSimplifier.supported)throw new Error('Meshoptimizer WASM недоступен');
  const count=snapshot.meshes.reduce((s,m)=>s+m.indices.length/3,0);
  const ratio=Math.min(1,targetTriangles/count);
  return snapshot.meshes.map(m=>{
    const target=Math.min(m.indices.length,Math.max(12,Math.floor(m.indices.length*ratio/3)*3));
    let idx=m.indices;
    if(target<m.indices.length){
      const n=m.position.length/3,attributes=new Float32Array(n*5);
      for(let i=0;i<n;i++)attributes.set([m.normal[i*3],m.normal[i*3+1],m.normal[i*3+2],m.uv[i*2],m.uv[i*2+1]],i*5);
      [idx]=MeshoptSimplifier.simplifyWithAttributes(m.indices,m.position,3,attributes,5,[.2,.2,.2,1,1],null,target,.05,['Permissive','Sparse']);
      if(idx.length>target*2&&idx.length>2400) [idx]=MeshoptSimplifier.simplify(m.indices,m.position,3,target,.1,['Permissive','Sparse']);
    }
    return{...m,indices:idx};
  });
}
function splitParts(meshes) {
  const parts=[];let part;
  function fresh(){part={positions:[],normals:[],uv:[],textureGroups:new Map(),vertexMap:new Map(),meshNames:[],triangles:0};}
  function flush(){if(part.triangles)parts.push(part);fresh();}
  fresh();
  for(let mi=0;mi<meshes.length;mi++){
    const m=meshes[mi];
    for(let i=0;i<m.indices.length;i+=3){
      const ids=[m.indices[i],m.indices[i+1],m.indices[i+2]],keys=ids.map(v=>mi+':'+v);
      const added=keys.filter(k=>!part.vertexMap.has(k)).length;
      if(part.positions.length/3+added>LIMITS.verts)flush();
      let faces=part.textureGroups.get(m.texture);
      if(!faces){faces=[];part.textureGroups.set(m.texture,faces);}
      const local=ids.map((v,k)=>{
        const key=keys[k];let j=part.vertexMap.get(key);
        if(j===undefined){j=part.positions.length/3;part.vertexMap.set(key,j);
          part.meshNames.push(m.name);part.positions.push(...m.position.subarray(v*3,v*3+3));part.normals.push(...m.normal.subarray(v*3,v*3+3));part.uv.push(...m.uv.subarray(v*2,v*2+2));}
        return j;
      });
      if(new Set(local).size===3){faces.push(local);part.triangles++;}
    }
  }
  flush();const n=parts.reduce((s,p)=>s+p.triangles,0);
  if(parts.length>LIMITS.parts||n>LIMITS.triangles)throw new Error('Модель превышает бюджет GoldSrc: '+n+' треугольников, '+parts.length+' частей');
  if(!parts.length)throw new Error('После упрощения нет треугольников');
  return{parts,triangles:n};
}
export async function encodeGoldSrcModel(snapshot,{targetTriangles=6000,animated=true,extendedAnimations=false}={}) {
  validateSnapshot(snapshot);
  if(!Number.isInteger(targetTriangles)||targetTriangles<100||targetTriangles>LIMITS.triangles)throw new Error('Некорректный бюджет полигонов');
  const textures=snapshot.textures.map(quantizeTexture);
  const {parts,triangles}=splitParts(await reduce(snapshot,targetTriangles));
  const w=new Binary(),h=w.reserve(244);
  w.str(h,'IDST',8);w.i(4,10);w.str(8,'atelier_live.mdl',64);
  const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
  for(const p of parts)for(let i=0;i<p.positions.length;i++){const k=i%3;lo[k]=Math.min(lo[k],p.positions[i]);hi[k]=Math.max(hi[k],p.positions[i]);}
  w.vec(76,[0,0,hi[2]*.9]);w.vec(88,lo);w.vec(100,hi);w.vec(112,lo);w.vec(124,hi);
  const rig=animated?createRig(parts,{extended:extendedAnimations}):null;
  const bones=rig?.bones??[{name:'root',parent:-1,local:[0,0,0],world:[0,0,0],scale:[.01,.01,.01,.001,.001,.001]}];
  const sequences=rig?.sequences??[{name:'idle',fps:1,frames:2,activity:1}];
  const bone=w.reserve(bones.length*112);w.i(140,bones.length);w.i(144,bone);
  bones.forEach((b,i)=>{const o=bone+i*112;w.str(o,b.name,32);w.i(o+32,b.parent);for(let j=0;j<6;j++){w.i(o+40+j*4,-1);w.f(o+64+j*4,b.local[j]??0);w.f(o+88+j*4,b.scale[j]);}});
  const hit=w.reserve(32);w.i(156,1);w.i(160,hit);w.vec(hit+8,lo.map((x,i)=>x-bones[0].world[i]));w.vec(hit+20,hi.map((x,i)=>x-bones[0].world[i]));
  const seq=w.reserve(sequences.length*176),group=w.reserve(104);
  w.i(164,sequences.length);w.i(168,seq);w.i(172,1);w.i(176,group);w.str(group,'default',32);
  for (let si=0;si<sequences.length;si++){
    const s=sequences[si],o=seq+si*176,anim=w.reserve(bones.length*12);
    w.str(o,s.name,32);w.f(o+32,s.fps);w.i(o+36,1);w.i(o+40,s.activity);w.i(o+44,1);w.i(o+56,s.frames);
    w.vec(o+96,lo.map(x=>x-8));w.vec(o+108,hi.map(x=>x+8));w.i(o+120,1);w.i(o+124,anim);w.f(o+144,1);
    if(rig)for(let bi=0;bi<bones.length;bi++)for(let ch=0;ch<6;ch++){
      const values=rig.encodedChannel(s,bi,ch);if(!values.some(Boolean))continue;
      const start=w.reserve(2+values.length*2),entry=anim+bi*12,relative=start-entry;
      if(relative>65535)throw new Error('Слишком длинные данные анимации');
      w.u(entry+ch*2,relative);w.buf[start]=values.length;w.buf[start+1]=values.length;values.forEach((v,i)=>w.s(start+2+i*2,v));
    }
  }
  const bp=w.reserve(parts.length*76),model=w.reserve(parts.length*112);
  w.i(204,parts.length);w.i(208,bp);
  parts.forEach((p,i)=>{
    const b=bp+i*76,m=model+i*112,n=p.positions.length/3;
    w.str(b,'part_'+i,64);w.i(b+64,1);w.i(b+68,1);w.i(b+72,m);
    w.str(m,'part_'+i,64);
    const vi=w.reserve(n),ni=w.reserve(n),vp=w.reserve(n*12),np=w.reserve(n*12);
    w.i(m+80,n);w.i(m+84,vi);w.i(m+88,vp);w.i(m+92,n);w.i(m+96,ni);w.i(m+100,np);
    for(let j=0;j<n;j++){
      const position=p.positions.slice(j*3,j*3+3),b=rig?.assign(...position,p.meshNames[j])??0;
      w.buf[vi+j]=b;w.buf[ni+j]=b;
      w.vec(vp+j*12,rig?rig.localVertex(position,b):position);w.vec(np+j*12,p.normals.slice(j*3,j*3+3));
    }
    const mesh=w.reserve(p.textureGroups.size*20);w.i(m+72,p.textureGroups.size);w.i(m+76,mesh);
    let j=0;for(const [tex,faces] of p.textureGroups){
      const descriptor=mesh+(j++)*20, commands=w.reserve(faces.length*26+2),{width,height}=textures[tex];
      w.i(descriptor,faces.length);w.i(descriptor+4,commands);w.i(descriptor+8,tex);w.i(descriptor+12,n);
      let ptr=commands;for(const tri of faces){w.s(ptr,3);ptr+=2;for(const id of [tri[2],tri[1],tri[0]]){w.s(ptr,id);w.s(ptr+2,id);w.s(ptr+4,clamp(Math.round(p.uv[id*2]*width),0,width-1));w.s(ptr+6,clamp(Math.round((1-p.uv[id*2+1])*height),0,height-1));ptr+=8;}}
      w.s(ptr,0);
    }
  });
  const texIndex=w.reserve(textures.length*80),skin=w.reserve(textures.length*2);
  w.i(180,textures.length);w.i(184,texIndex);w.i(192,textures.length);w.i(196,1);w.i(200,skin);
  w.i(188,w.pos);
  textures.forEach((t,i)=>{
    const o=texIndex+i*80,data=w.reserve(t.indexed.length+768);w.str(o,'atelier_'+i+'.bmp',64);w.i(o+64,(t.masked?64:0)|(t.fullbright?4:0));w.i(o+68,t.width);w.i(o+72,t.height);w.i(o+76,data);
    w.buf.set(t.indexed,data);w.buf.set(t.palette,data+t.indexed.length);w.s(skin+i*2,i);
  });
  w.i(72,w.pos);return {bytes:w.finish(),stats:{triangles,parts:parts.length,vertices:parts.reduce((s,p)=>s+p.positions.length/3,0),textures:textures.length,bones:bones.length,sequences:sequences.length}};
}
