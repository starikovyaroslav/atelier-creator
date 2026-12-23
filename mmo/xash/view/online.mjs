import {HiveSession} from './session.mjs';

const SCALE=36,deg=180/Math.PI,POSE={idle:0,walk:1,run:2,kneel:5,jump:6};
const $=id=>document.getElementById(id);
const coordinate=(x,y,z)=>[x*SCALE,-z*SCALE,y*SCALE];
const num=n=>Number.isFinite(n)?n.toFixed(3):'0';
const commands=(engine,list)=>{for(const c of list)engine.em.command(c);};
const dynamicImport=url=>import(url);
export async function createOnlineGame(engine,appearance,canvas){
 const [THREE,{CharacterScene},{gameAppearance},{captureGoldSrcSnapshot},{encodeGoldSrcModel},{npcAppearance},{equipNPCCostume},{createQuests},{createNPCs},world]=await Promise.all([
   dynamicImport('/atelier/v10/src/vendor/three.module.js'),dynamicImport('/atelier/v10/src/scene.mjs'),dynamicImport('/atelier/v10/src/state.mjs'),dynamicImport('/atelier/v10/src/goldsrc/snapshot.mjs'),dynamicImport('/xash/runtime/model-export.js'),dynamicImport('/assets/v10/npc-appearance.js'),dynamicImport('/assets/v10/npc-costumes.js'),dynamicImport('/assets/v10/quests.js'),dynamicImport('/assets/v10/npcs.js'),
   fetch('/assets/v10/world.json').then(r=>r.json())
 ]);
 let state;try{state=gameAppearance(appearance?.state??JSON.parse(sessionStorage.getItem('hive.appearance.v1')||'null'));}catch{state=gameAppearance(null);}
 const fs=engine.em.FS, modelDir='/rodir/valve/models/hive';fs.mkdirTree(modelDir);
 const avatarCache=new Map(),models=new Map(),waiting=new Set(),slots=new Map();
 // Temporary offscreen renderer only serves the existing Atelier mesh/texture
 // fitting pipeline for remote avatars. All gameplay rendering is Xash3D.
 let baker=null, queue=Promise.resolve();
 async function buildModel(source){
  const normalized=gameAppearance(source),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(normalized)))),x=>x.toString(16).padStart(2,'0')).join('').slice(0,20);
  if(avatarCache.has(hash))return avatarCache.get(hash);
  if(!baker)baker=new THREE.WebGLRenderer({antialias:false,alpha:true});
  const parent=new THREE.Group(),model=new CharacterScene(null,null,{renderer:baker,parent});
  let costume;try{
    await model.load(normalized);
    if(normalized.kit!=='none')costume=equipNPCCostume(model,normalized.kit);
    const shot=captureGoldSrcSnapshot(model,{textureSize:128}),result=await encodeGoldSrcModel(shot,{targetTriangles:4000});
    const name='a_'+hash;fs.writeFile(modelDir+'/'+name+'.mdl',result.bytes);avatarCache.set(hash,name);return name;
  }finally{costume?.dispose();model.dispose();}
 }
 function requestModel(id,source){
   if(models.has(id)||waiting.has(id))return;
   waiting.add(id);queue=queue.then(async()=>{try{const name=await buildModel(source);models.set(id,name);}catch(error){console.warn('Hive avatar export',id,error.message);}finally{waiting.delete(id);}});
 }
 if(appearance){models.set('local','local');}
 const keys=new Set();let angle=Math.PI,pitch=.09,distance=7.1,drag=null,offline=false;
 const quest=createQuests(null,packet=>session.send(packet));
 const npcs=createNPCs(null,packet=>session.send(packet));
 function chat(name,message){const p=document.createElement('p'),b=document.createElement('b');b.textContent=name+': ';p.append(b,document.createTextNode(message));$('chat-messages').append(p);while($('chat-messages').children.length>80)$('chat-messages').firstChild.remove();$('chat-messages').scrollTop=$('chat-messages').scrollHeight;}
 const obstacles=[...world.buildings,...world.barriers,...world.props];
 function camera(me){
   const x=Math.sin(angle),z=Math.cos(angle);
   const target=[me.x,me.y+(me.pose==='kneel'?1.20:1.65),me.z];
   const delta=[-x*Math.cos(pitch)*distance,Math.sin(pitch)*distance,-z*Math.cos(pitch)*distance];
   let frac=1;
   for(let i=1;i<=36;i++){const f=i/36,xx=target[0]+delta[0]*f,yy=target[1]+delta[1]*f,zz=target[2]+delta[2]*f;if(obstacles.some(([bx,bz,w,d,h])=>Math.abs(xx-bx)<w/2+.3&&Math.abs(zz-bz)<d/2+.3&&yy<h+.3)){frac=Math.max(.15,(i-1)/36);break;}}
   const eye=target.map((v,i)=>v+delta[i]*frac),origin=coordinate(...eye),t=coordinate(...target),v=t.map((n,i)=>n-origin[i]);
   return [...origin,-Math.atan2(v[2],Math.hypot(v[0],v[1]))*deg,Math.atan2(v[1],v[0])*deg];
 }
 function render(){
   const me=session.me;if(!me)return;
   const batch=['hive_begin'];let slot=0;
   const active=new Set([...session.players.keys()].map(id=>id===session.id?'local':id));
   for(const n of session.npcs)active.add('npc_'+n.id);active.add('marker');
   for(const id of slots.keys())if(!active.has(id))slots.delete(id);
   const actor=(id,model,x,y,z,yaw,pose='idle')=>{
    if(!model||!/^[a-z0-9_]{1,40}$/.test(model)||![x,y,z,yaw].every(Number.isFinite))return;
    if(!slots.has(id)){const used=new Set(slots.values());let first=0;while(used.has(first))first++;if(first>=48)return;slots.set(id,first);}
    const xyz=coordinate(x,y,z);slot++;
    batch.push('hive_actor '+[slots.get(id),model,...xyz.map(num),num(yaw*deg-180),POSE[pose]??0].join(' '));
   };
   for(const p of session.players.values()){
     const id=p.id===session.id?'local':p.id;
     if(p.appearance)requestModel(id,p.appearance);
     actor(id,models.get(id),p.x,p.y,p.z,p.yaw,p.pose);
   }
   for(const n of [...session.npcs].sort((a,b)=>Math.hypot(a.x-me.x,a.z-me.z)-Math.hypot(b.x-me.x,b.z-me.z))){
     if(Math.hypot(n.x-me.x,n.z-me.z)>36)continue;
     const id='npc_'+n.id;requestModel(id,npcAppearance(n.style,gameAppearance));actor(id,models.get(id),n.x,0,n.z,n.yaw);
   }
   if(session.target&&models.has('marker'))actor('marker',models.get('marker'),session.target.x,0,session.target.z,0);
   batch.push('hive_camera '+camera(me).map(num).join(' '),'hive_commit');commands(engine,batch);
   const direction={getWorldDirection(v){v.set(Math.sin(angle),0,Math.cos(angle));return v;}};
   quest.update(me,.05,direction);npcs.update(me,.05,direction);
   document.body.dataset.onlineActors=String(slot);document.body.dataset.onlinePlayers=String(session.players.size);
 }
 const session=new HiveSession({onPacket(packet){
    if(packet.type==='quest')quest.receive(packet);
    if(packet.type==='npcs'||packet.type==='npc-dialogue')npcs.receive(packet);
    if(packet.type==='chat')chat(packet.name,packet.text);
    if(packet.type==='state'){$('online').textContent='На связи: '+session.players.size;render();}
 },onStatus(next,message){
    if(next==='connected'){$('online-state').textContent='Связь установлена';$('status').textContent='На связи с сервером Улья.';$('online-panel').hidden=false;$('online-chat').hidden=false;$('launch').hidden=true;offline=false;}
    if(next==='connecting'){$('status').textContent='Подключение к сектору…';}
    if(['denied','disconnected','failed'].includes(next)){
      if(next==='denied')$('error').textContent=message;
      else if(!$('error').textContent)$('error').textContent=message??'Связь прервана. Можно войти ещё раз.';
      $('launch').hidden=false;$('demo').disabled=false;$('demo').textContent='Подключиться снова';$('online-state').textContent='Нет связи';$('online-chat').hidden=true;keys.clear();quest.reset();npcs.reset();commands(engine,['hive_clear']);offline=true;
    }
 }});
 function join(){if(session.socket&&session.socket.readyState<2)return;$('error').textContent='';$('demo').disabled=true;session.join({name:$('name').value,appearance:state,accessCode:$('access').value});}
 const focused=()=>['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName);
 const movement=new Set(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','KeyQ','KeyE','ShiftLeft','ShiftRight']);
 window.addEventListener('keydown',e=>{
   if(offline||!session.id||focused())return;
   if(e.code==='Enter'){e.preventDefault();$('chat-text').focus();keys.clear();return;}
   if(!e.repeat&&(e.code==='Space'||e.code==='KeyK')){e.preventDefault();e.stopImmediatePropagation();session.action(e.code==='Space'?'jump':'kneel');return;}
   if(movement.has(e.code)){keys.add(e.code);e.preventDefault();e.stopImmediatePropagation();}
 },true);
 window.addEventListener('keyup',e=>{if(keys.delete(e.code))e.stopImmediatePropagation();},true);
 window.addEventListener('blur',()=>{keys.clear();session.move(0,0);});
 // Online camera owns drag input, never captures the mouse with the local
 // Half-Life client, so dialogue and chat remain immediately clickable.
 document.addEventListener('pointerlockchange',()=>{if(document.pointerLockElement===canvas)document.exitPointerLock();});
 window.addEventListener('mousedown',e=>{if(e.target===canvas&&session.id){e.preventDefault();e.stopImmediatePropagation();}},true);
 window.addEventListener('click',e=>{if(e.target===canvas&&session.id){e.preventDefault();e.stopImmediatePropagation();}},true);
 canvas.addEventListener('pointerdown',e=>{if(session.id){e.preventDefault();drag={x:e.clientX,y:e.clientY};canvas.setPointerCapture?.(e.pointerId);canvas.focus();}});
 document.addEventListener('focusin',e=>{if(e.target!==canvas&&document.pointerLockElement===canvas)document.exitPointerLock();});
 canvas.addEventListener('pointermove',e=>{if(!drag)return;angle-=((document.pointerLockElement===canvas?e.movementX:e.clientX-drag.x)||0)*.006;pitch=Math.max(-.2,Math.min(1.15,pitch+((document.pointerLockElement===canvas?e.movementY:e.clientY-drag.y)||0)*.005));drag={x:e.clientX,y:e.clientY};render();});
 for(const type of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(type,()=>{drag=null;});
 canvas.addEventListener('wheel',e=>{if(session.id){e.preventDefault();distance=Math.max(2.8,Math.min(12,distance+e.deltaY*.008));render();}},{passive:false});
 $('chat-form').addEventListener('submit',e=>{e.preventDefault();const input=$('chat-text'),text=input.value.trim();if(text){session.send({type:'chat',text});input.value='';input.blur();canvas.focus();}});
 setInterval(()=>{
   if(!session.id)return;
   if(keys.has('KeyQ'))angle+=.085;if(keys.has('KeyE'))angle-=.085;
   const a=focused()?0:(+(keys.has('KeyW')||keys.has('ArrowUp')))-(+(keys.has('KeyS')||keys.has('ArrowDown')));
   const b=focused()?0:(+(keys.has('KeyD')||keys.has('ArrowRight')))-(+(keys.has('KeyA')||keys.has('ArrowLeft')));
   const x=Math.sin(angle),z=Math.cos(angle),dx=x*a-z*b,dz=z*a+x*b,n=Math.max(1,Math.hypot(dx,dz));session.move(dx/n,dz/n,keys.has('ShiftLeft')||keys.has('ShiftRight'));
 },50);
 if(!appearance)requestModel('local',state);
 // Quest target is an original HUD marker model generated by our writer.
 try{const {encodeGoldSrcModel:encode}=await dynamicImport('/xash/runtime/model-export.js');
  const position=new Float32Array([0,0,0,5,0,10,0,5,10,-5,0,10,0,-5,10,0,0,20]),normal=new Float32Array(position.length).fill(0);for(let i=2;i<normal.length;i+=3)normal[i]=1;
  const uv=new Float32Array(position.length/3*2).fill(.5);const texture={width:8,height:8,rgba:new Uint8Array(Array.from({length:64},()=>[223,180,65,255]).flat()),fullbright:true,masked:false};
  const result=await encode({version:1,meshes:[{name:'marker',position,normal,uv,indices:new Uint32Array([0,1,2,0,2,3,0,3,4,0,4,1,5,2,1,5,3,2,5,4,3,5,1,4]),texture:0}],textures:[texture]},{animated:false,targetTriangles:100});
  fs.writeFile(modelDir+'/marker.mdl',result.bytes);models.set('marker','marker');
 }catch(error){console.warn('Marker build',error.message);}
 return {join,session};
}
