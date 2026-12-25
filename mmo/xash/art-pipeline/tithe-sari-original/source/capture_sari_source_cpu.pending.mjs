// Capture the actual original clothed Atelier worker mesh, morphology and
// barycentric clothing references for offline standard rig/animation tools.
// Source geometry only; does not create a movement curve or runtime export.
import {chromium} from '/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
import {mkdir,writeFile} from 'node:fs/promises';
const out=process.env.HIVE_ART_SOURCE_OUT,url=process.env.HIVE_ASSET_URL,style=process.env.HIVE_NPC_STYLE||'felinid';
if(style!=='felinid')throw Error('Unknown approved cast style');
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--disable-gpu','--disable-webgl','--disable-webgl2','--no-sandbox']});
try{
 const p=await b.newPage({viewport:{width:640,height:480}});
 const captureUrl=new URL('/sari-source-capture',url).href;
 await p.route(captureUrl,r=>r.fulfill({contentType:'text/html',body:'<!doctype html><meta charset=utf-8><script type=importmap>{"imports":{"three":"/atelier/v10/src/vendor/three.module.js"}}</script><title>Source capture only</title>'}));
 await p.addInitScript(()=>{const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){if(/^webgl/i.test(k)||k==='experimental-webgl')throw Error('WebGL deliberately disabled for source capture');return original.call(this,k,...a);};});
 await p.goto(captureUrl);
 const data=await p.evaluate(async(style)=>{
  const [THREE,{CharacterScene},{gameAppearance},{captureGoldSrcSnapshot},{npcAppearance,NPC_APPEARANCES},{equipNPCCostume}]=await Promise.all([
   import('/atelier/v10/src/vendor/three.module.js'),import('/atelier/v10/src/scene.mjs'),import('/atelier/v10/src/state.mjs'),import('/atelier/v10/src/goldsrc/snapshot.mjs'),import('/assets/v10/npc-appearance.js'),import('/assets/v10/npc-costumes.js')]);
  if(!Object.hasOwn(NPC_APPEARANCES,style))throw Error('Stale source preset for '+style+'; refusing fallback worker');
  const state=npcAppearance(style,gameAppearance);if(state.head!=='felinid'||state.bodyType!=='female'||state.felineEarType!=='pointed'||state.tailLength!==112)throw Error('Incorrect original Sari felinid preset');
  const renderer={capabilities:{getMaxAnisotropy:()=>1}},model=new CharacterScene(null,null,{renderer,parent:new THREE.Group()});
  let costume;
  try{
   await model.load(state);costume=equipNPCCostume(model,state.kit);
   const shot=captureGoldSrcSnapshot(model,{textureSize:512});if(!model.tailData||!model.tailMesh||!model.felineTail?.visible||!model.tailRest||!model.tailFlex)throw Error('Absent original felinid tail');const tm=shot.meshes.filter(m=>m.name==='felinid-tail');if(tm.length!==1||tm[0].indices.length!==2688||tm[0].position.length!==664*3||model.tailRest.length!==664*3||model.tailFlex.length!==664)throw Error('Original feline tail topology changed');
   const refs={};
   refs['MakeHuman adult avatar']={type:'body',refs:model.data.refs,earFur:model.data.felinid.earFur};
   for(const [n,d] of Object.entries(model.garmentData))refs[n]={type:'attachment',refs:d.refs,rows:d.fit.rows};
   for(const [n,d] of Object.entries(model.hairData))refs['hair-'+n]={type:'head'};
   refs.eyes={type:'head'};refs['felinid-tail']={type:'felinid-tail',refs:model.tailData.refs,rows:model.tailData.fit.rows,rest:Array.from(model.tailRest),flex:Array.from(model.tailFlex),attribution:model.tailData.source};
   return {
    version:1,style,state,sourceCaptureMode:'Exact worldAvatar geometry/2D texture bake only, WebGL hard disabled',sourceRevision:model.data.source,felinidAttribution:model.data.felinid?.sources??null,source:Array.from(model.source),scale:model.scale,floor:model.floor,
    meshes:shot.meshes.map(m=>({name:m.name,position:Array.from(m.position),normal:Array.from(m.normal),uv:Array.from(m.uv),indices:Array.from(m.indices),texture:m.texture})),
    textures:shot.textures.map(t=>({name:t.name,width:t.width,height:t.height,rgba:Array.from(t.rgba),masked:t.masked,fullbright:t.fullbright})),
    refs:Object.fromEntries([...new Set(shot.meshes.map(m=>m.name))].map(n=>[n,refs[n]??{type:'rigid',name:n}]))
   };
  }finally{costume?.dispose();model.dispose();}
 },style);
 await writeFile(out+'/sari-original-source.json',JSON.stringify(data));
 console.log('Captured',data.meshes.length,'mesh groups',data.textures.length,'textures',data.sourceRevision,Object.keys(data.refs));
}finally{await b.close();}
