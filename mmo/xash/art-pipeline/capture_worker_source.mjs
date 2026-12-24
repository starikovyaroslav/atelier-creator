// Capture the actual original clothed Atelier worker mesh, morphology and
// barycentric clothing references for offline standard rig/animation tools.
// Source geometry only; does not create a movement curve or runtime export.
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
const out=process.env.HIVE_ART_SOURCE_OUT,url=process.env.HIVE_ASSET_URL,style=process.env.HIVE_NPC_STYLE||'shift-ivo';
if(!['shift-clerk','shift-ivo','shift-witness','shift-rem','shift-guard','shift-resident','shift-ration'].includes(style))throw Error('Unknown approved cast style');
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
try{
 const p=await b.newPage({viewport:{width:640,height:480}});
 await p.goto(url);
 const data=await p.evaluate(async(style)=>{
  const [THREE,{CharacterScene},{gameAppearance},{captureGoldSrcSnapshot},{npcAppearance,NPC_APPEARANCES},{equipNPCCostume}]=await Promise.all([
   import('/atelier/v10/src/vendor/three.module.js'),import('/atelier/v10/src/scene.mjs'),import('/atelier/v10/src/state.mjs'),import('/atelier/v10/src/goldsrc/snapshot.mjs'),import('/assets/v10/npc-appearance.js'),import('/assets/v10/npc-costumes.js')]);
  if(!Object.hasOwn(NPC_APPEARANCES,style))throw Error('Stale source preset for '+style+'; refusing fallback worker');
  const state=npcAppearance(style,gameAppearance);
  const renderer=new THREE.WebGLRenderer({antialias:false,alpha:true}),model=new CharacterScene(null,null,{renderer,parent:new THREE.Group()});
  let costume;
  try{
   await model.load(state);costume=equipNPCCostume(model,state.kit);
   const shot=captureGoldSrcSnapshot(model,{textureSize:512});
   const refs={};
   refs['MakeHuman adult avatar']={type:'body',refs:model.data.refs};
   for(const [n,d] of Object.entries(model.garmentData))refs[n]={type:'attachment',refs:d.refs,rows:d.fit.rows};
   for(const [n,d] of Object.entries(model.hairData))refs['hair-'+n]={type:'head'};
   refs.eyes={type:'head'};
   return {
    version:1,style,state,sourceRevision:model.data.source,source:Array.from(model.source),scale:model.scale,floor:model.floor,
    meshes:shot.meshes.map(m=>({name:m.name,position:Array.from(m.position),normal:Array.from(m.normal),uv:Array.from(m.uv),indices:Array.from(m.indices),texture:m.texture})),
    textures:shot.textures.map(t=>({name:t.name,width:t.width,height:t.height,rgba:Array.from(t.rgba),masked:t.masked,fullbright:t.fullbright})),
    refs:Object.fromEntries([...new Set(shot.meshes.map(m=>m.name))].map(n=>[n,refs[n]??{type:'rigid',name:n}]))
   };
  }finally{costume?.dispose();model.dispose();renderer.dispose();renderer.forceContextLoss();}
 },style);
 await writeFile(out+'/worker-source.json',JSON.stringify(data));
 console.log('Captured',data.meshes.length,'mesh groups',data.textures.length,'textures',data.sourceRevision,Object.keys(data.refs));
}finally{await b.close();}
