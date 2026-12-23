import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
try{
 const page=await browser.newPage({viewport:{width:1120,height:800}});
 await page.goto('http://127.0.0.1:8765/index.html');
 await page.waitForSelector('body[data-ready="true"]',{timeout:60000});
 const report=await page.evaluate(async()=>{
  const {CharacterScene}=await import('/src/scene.mjs');
  const {initialState,applyOutfit,applyFacePreset}=await import('/src/state.mjs');
  const mount=document.createElement('div');mount.style.cssText='width:640px;height:480px';document.body.append(mount);
  const scene=new CharacterScene(mount,()=>{});const base=initialState();
  const summary=s=>{
    let checksum=0, textureChecksum=0, maxZ=-Infinity, minZ=Infinity, finite=true, masks=0;
    for(const m of s.meshes)for(let i=0;i<m.position.length;i++){const v=m.position[i];finite&&=Number.isFinite(v);checksum+=v*((i%31)+1);if(i%3===2){maxZ=Math.max(maxZ,v);minZ=Math.min(minZ,v);}}
    for(const t of s.textures){for(let i=0;i<t.rgba.length;i++)textureChecksum+=t.rgba[i]*(i%23+1);if(t.masked)masks++;}
    return {state:s.state,meshes:s.meshes.length,names:s.meshes.map(x=>x.name),textures:s.textures.length,checksum,textureChecksum,maxZ,minZ,finite,masks};
  };
  await scene.load(base);
  const normal=summary(scene.exportGoldSrcSnapshot({textureSize:64}));
  // Isolate the tattoo bake from geometry, color and clothing changes.
  scene.apply({...base,tattoo:'bolt',tattooPlace:'face',tattooOpacity:100,tattooSize:140});
  const tattoo=summary(scene.exportGoldSrcSnapshot({textureSize:64}));
  scene.apply(base);
  scene.schedule({...base,height:184,hips:50,eyeTilt:30,skin:'#d8aa86',eyes:'#d4b66b',hair:'#363331',tattoo:'circuit',tattooPlace:'face'});
  const changed=summary(scene.exportGoldSrcSnapshot({textureSize:64}));
  const casual={...base,hairstyle:'afro01'};applyOutfit(casual,'casual');scene.apply(casual);
  const clothes=summary(scene.exportGoldSrcSnapshot({textureSize:64}));
  const synthetic={...casual,head:'robot',robotShape:'angular',robotEyes:'visor',robotEars:'antennas',robotMouth:'grille',metal:'#c6a367',glow:'#ff7d6e'};
  scene.apply(synthetic);const robot=summary(scene.exportGoldSrcSnapshot({textureSize:64}));
  const grotesque={...base};applyFacePreset(grotesque,'grin');scene.apply(grotesque);const extreme=summary(scene.exportGoldSrcSnapshot({textureSize:64}));
  scene.dispose();mount.remove();return {normal,tattoo,changed,clothes,robot,extreme};
 });
 for(const item of Object.values(report)){assert.equal(item.finite,true);assert.ok(item.meshes>0&&item.textures>0);assert.ok(item.minZ>-3&&item.maxZ<110);}
 assert.notEqual(report.changed.checksum,report.normal.checksum);
 assert.notEqual(report.changed.textureChecksum,report.normal.textureChecksum);
 assert.equal(report.tattoo.checksum,report.normal.checksum);assert.notEqual(report.tattoo.textureChecksum,report.normal.textureChecksum);
 assert.ok(report.changed.maxZ>report.normal.maxZ);
 assert.ok(report.clothes.names.includes('casualTop')&&report.clothes.names.includes('casualBottom')&&report.clothes.names.includes('boots'));
 assert.ok(report.robot.meshes>report.clothes.meshes);
 assert.notEqual(report.extreme.checksum,report.normal.checksum);
 console.log('PASS: live morphs, height, materials, attached clothing, robot, grotesque preset');
 console.log(JSON.stringify(report,null,2));
}finally{await browser.close();}
