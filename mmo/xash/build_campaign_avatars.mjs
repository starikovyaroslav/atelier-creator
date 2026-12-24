// Bake the default and canonical NPCs once before packaging, using original
// Atelier presets, Studio encoder, and the same texture/rig pipeline as runtime.
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {GOLD_SRC_RIG_REVISION} from '../../src/goldsrc/rig.mjs';
import {CAMPAIGN_DEFAULT} from './view/campaign-content.mjs';
const dest=process.env.HIVE_AVATAR_OUTPUT||'mmo/xash/.build/avatars';
const url=process.env.HIVE_ASSET_URL||'http://127.0.0.1:18766/xash/?solo=1&campaign=1';
await mkdir(dest,{recursive:true});
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const page=await browser.newPage({viewport:{width:640,height:480}});
const manifest=[];
try{
 await page.goto(url);
 for(const style of (process.env.HIVE_AVATAR_STYLES?.split(',')??['default','prefect','merchant','guard','enginseer','felinid','worker','arrakis-guide','arrakis-waterkeeper','arrakis-surveyor'])){
  const result=await page.evaluate(async ({style,defaultAppearance})=>{
   const [THREE,{CharacterScene},{gameAppearance},{captureGoldSrcSnapshot},{encodeGoldSrcModel},{npcAppearance},{equipNPCCostume}]=await Promise.all([
    import('/atelier/v10/src/vendor/three.module.js'),import('/atelier/v10/src/scene.mjs'),import('/atelier/v10/src/state.mjs'),import('/atelier/v10/src/goldsrc/snapshot.mjs'),import('/xash/runtime/model-export.js'),import('/assets/v10/npc-appearance.js'),import('/assets/v10/npc-costumes.js')
   ]);
   const normalized=gameAppearance(style==='default'?gameAppearance(defaultAppearance):npcAppearance(style,gameAppearance));
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(normalized)))),x=>x.toString(16).padStart(2,'0')).join('').slice(0,20);
   const renderer=new THREE.WebGLRenderer({antialias:false,alpha:true}),model=new CharacterScene(null,null,{renderer,parent:new THREE.Group()});let costume;
   try{
    await model.load(normalized);if(normalized.kit!=='none')costume=equipNPCCostume(model,normalized.kit);
    const shot=captureGoldSrcSnapshot(model,{textureSize:128}),result=await encodeGoldSrcModel(shot,{targetTriangles:4000});
    const bytes=result.bytes;let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
    return {hash,base64:btoa(binary)};
   }finally{costume?.dispose();model.dispose();renderer.dispose();renderer.forceContextLoss();}
  },{style,defaultAppearance:CAMPAIGN_DEFAULT});
  const bytes=Buffer.from(result.base64,'base64'),file='a_'+result.hash+'.mdl';
  if(bytes.subarray(0,4).toString()!=='IDST'||bytes.readInt32LE(4)!==10)throw Error('Invalid Studio output for '+style);
  await writeFile(join(dest,file),bytes);manifest.push({style,hash:result.hash,file,sha:createHash('sha256').update(bytes).digest('hex')});
  console.log('Baked',style,file,bytes.length);
 }
 await writeFile(join(dest,'manifest.json'),JSON.stringify(manifest,null,2)+'\n');console.log('Prebaked canonical avatars:',manifest.length);
}finally{await browser.close();}
