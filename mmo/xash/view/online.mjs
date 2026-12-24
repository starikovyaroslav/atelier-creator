import {HiveSession} from './session.mjs';
import {SoloSocket} from './solo.mjs';
import {CampaignSocket,readCampaignSave} from './campaign.mjs';
import {createCampaignUI} from './campaign-ui.mjs';
import {readSettings} from './campaign-settings.mjs';
import {createCampaignAudio} from './campaign-audio.mjs';
import {encodeCampaignProps} from './campaign-props.mjs';
import {cachedModel,storeModel} from './campaign-cache.mjs';
import rpgLayout from './rpg-layout.json' with {type:'json'};
import {setFPSLookHandler} from './fps-input.mjs';
import {firstPersonView,lookDelta,movementAxes,contextualTarget} from './fps-view.mjs';
import {CAMPAIGN_DEFAULT as campaignDefault} from './campaign-content.mjs';

const SCALE=36,deg=180/Math.PI,POSE={idle:0,walk:1,run:2,gesture:3,kneel:10,jump:6};
const $=id=>document.getElementById(id);
const coordinate=(x,y,z)=>[x*SCALE,-z*SCALE,y*SCALE];
const num=n=>Number.isFinite(n)?n.toFixed(3):'0';
const commands=(engine,list)=>{for(const c of list)engine.em.command(c);};
const dynamicImport=url=>import(url);
export async function createOnlineGame(engine,appearance,canvas,art=[],{solo=false,campaign=false,resume=false,settings=readSettings(),audio=createCampaignAudio(settings),applyAppearance=false}={}){
 const [THREE,{CharacterScene},{gameAppearance},{captureGoldSrcSnapshot},{encodeGoldSrcModel},{npcAppearance},{equipNPCCostume},{createQuests},{createNPCs},world]=await Promise.all([
   dynamicImport('/atelier/v10/src/vendor/three.module.js'),dynamicImport('/atelier/v10/src/scene.mjs'),dynamicImport('/atelier/v10/src/state.mjs'),dynamicImport('/atelier/v10/src/goldsrc/snapshot.mjs'),dynamicImport('/xash/runtime/model-export.js'),dynamicImport('/assets/v10/npc-appearance.js'),dynamicImport('/assets/v10/npc-costumes.js'),dynamicImport('/assets/v10/quests.js'),dynamicImport('/assets/v10/npcs.js'),
   fetch('/assets/v10/world.json').then(r=>r.json())
 ]);

 let state;try{state=gameAppearance(appearance?.state??JSON.parse(sessionStorage.getItem('hive.appearance.v1')||'null')??(campaign?campaignDefault:null));}catch{state=gameAppearance(campaign?campaignDefault:null);}
 if(campaign&&resume&&!applyAppearance){const saved=readCampaignSave();if(saved.status==='ready')state=gameAppearance(saved.save.player.appearance);}
 let campaignUI=null,lastAtmosphere="",renderMe=null;const npcPositions=new Map(),gestures=new Map();
 const fs=engine.em.FS, modelDir='/rodir/valve/models/hive';fs.mkdirTree(modelDir);
 commands(engine,art.map((a,i)=>'hive_static '+[i,a.name,...coordinate(a.x,a.y,a.z).map(num),0,0].join(' ')));
 const avatarCache=new Map(),models=new Map(),waiting=new Set(),slots=new Map();
 const bakedIndex=campaign?fetch('/xash/avatars/manifest.json').then(r=>r.ok?r.json():[]).then(list=>new Map((Array.isArray(list)?list:[]).filter(v=>/^[a-f0-9]{20}$/.test(v.hash)&&/^[a-f0-9]{64}$/.test(v.sha)&&v.file==='a_'+v.hash+'.mdl').map(v=>[v.hash,v]))).catch(()=>new Map()):Promise.resolve(new Map());
 // Temporary offscreen renderer only serves the existing Atelier mesh/texture
 // fitting pipeline for remote avatars. All gameplay rendering is Xash3D.
 let baker=null, queue=Promise.resolve();
 async function buildModel(source){
  const normalized=gameAppearance(source),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(normalized)))),x=>x.toString(16).padStart(2,'0')).join('').slice(0,20);
  if(avatarCache.has(hash))return avatarCache.get(hash);
  const name='a_'+hash,cacheKey='rpg-mdl-v4:'+hash;
  if(campaign){
   const baked=(await bakedIndex).get(hash);
   if(baked){try{const response=await fetch('/xash/avatars/'+baked.file);if(response.ok){const bytes=new Uint8Array(await response.arrayBuffer()),sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
    if(bytes.length>244&&bytes.length<=2*1024*1024&&String.fromCharCode(...bytes.subarray(0,4))==='IDST'&&sha===baked.sha){fs.writeFile(modelDir+'/'+name+'.mdl',bytes);avatarCache.set(hash,name);document.body.dataset.bakedAvatars=String(Number(document.body.dataset.bakedAvatars||0)+1);return name;}
   }}catch{/* custom renderer fallback */}}
   const bytes=await cachedModel(cacheKey);if(bytes){fs.writeFile(modelDir+'/'+name+'.mdl',bytes);avatarCache.set(hash,name);return name;}
  }
  if(!baker)baker=new THREE.WebGLRenderer({antialias:false,alpha:true});
  const parent=new THREE.Group(),model=new CharacterScene(null,null,{renderer:baker,parent});
  let costume;try{
    await model.load(normalized);
    if(normalized.kit!=='none')costume=equipNPCCostume(model,normalized.kit);
    const shot=captureGoldSrcSnapshot(model,{textureSize:128}),result=await encodeGoldSrcModel(shot,{targetTriangles:4000});
    fs.writeFile(modelDir+'/'+name+'.mdl',result.bytes);avatarCache.set(hash,name);if(campaign)storeModel(cacheKey,result.bytes);return name;
  }finally{costume?.dispose();model.dispose();}
 }
 function requestModel(id,source){
   if(models.has(id)||waiting.has(id))return;
   waiting.add(id);queue=queue.then(async()=>{try{const name=await buildModel(source);models.set(id,name);}catch(error){console.warn('Hive avatar export',id,error.message);}finally{waiting.delete(id);}});
 }
 if(appearance){models.set('local','local');}
 const fps=campaign&&new URLSearchParams(location.search).get('fps')==='1'&&!matchMedia('(pointer: coarse)').matches;
 const fpsHint=document.createElement('button');fpsHint.className='fps-capture';fpsHint.type='button';fpsHint.textContent='Кликните для управления';fpsHint.hidden=true;
 const reticle=document.createElement('span');reticle.className='fps-reticle';reticle.setAttribute('aria-hidden','true');reticle.hidden=true;
 const useHint=document.createElement('span');useHint.className='fps-use';useHint.setAttribute('aria-live','polite');useHint.hidden=true;
 if(fps){document.body.classList.add('fps-experimental');document.body.append(fpsHint,reticle,useHint);}
 const keys=new Set(),speech=new Map(),plates=new Map();let angle=Math.PI,pitch=fps?0:.09,distance=7.1,drag=null,offline=false,fpsReady=false,lastFov=null,fpsTarget=null;
 const quest=createQuests(null,packet=>session.send(packet));
 const npcs=createNPCs(null,packet=>session.send(packet));
 function chat(name,message){const p=document.createElement('p'),b=document.createElement('b');b.textContent=name+': ';p.append(b,document.createTextNode(message));$('chat-messages').append(p);while($('chat-messages').children.length>80)$('chat-messages').firstChild.remove();$('chat-messages').scrollTop=$('chat-messages').scrollHeight;}
 const obstacles=[...world.buildings,...world.barriers,...world.props,...(campaign?rpgLayout.colliders:[])];
 function camera(me){
   if(fps)return firstPersonView(me,angle,pitch);
   const x=Math.sin(angle),z=Math.cos(angle);
   const target=[me.x,me.y+(me.pose==='kneel'?1.20:1.65),me.z];
   const delta=[-x*Math.cos(pitch)*distance,Math.sin(pitch)*distance,-z*Math.cos(pitch)*distance];
   let frac=1;
   for(let i=1;i<=36;i++){const f=i/36,xx=target[0]+delta[0]*f,yy=target[1]+delta[1]*f,zz=target[2]+delta[2]*f;if(obstacles.some(([bx,bz,w,d,h])=>Math.abs(xx-bx)<w/2+.3&&Math.abs(zz-bz)<d/2+.3&&yy<h+.3)){frac=Math.max(.15,(i-1)/36);break;}}
   const eye=target.map((v,i)=>v+delta[i]*frac),origin=coordinate(...eye),t=coordinate(...target),v=t.map((n,i)=>n-origin[i]);
   return [...origin,-Math.atan2(v[2],Math.hypot(v[0],v[1]))*deg,Math.atan2(v[1],v[0])*deg];
 }
 function projectLabel(point,view,source){
   const rel=point.map((n,i)=>n-view[i]),yaw=view[4]/deg,pitch=view[3]/deg;
   const f=[Math.cos(pitch)*Math.cos(yaw),Math.cos(pitch)*Math.sin(yaw),-Math.sin(pitch)],right=[Math.sin(yaw),-Math.cos(yaw),0],up=[right[1]*f[2],-right[0]*f[2],right[0]*f[1]-right[1]*f[0]];
   const dot=(v,w)=>v.reduce((sum,n,i)=>sum+n*w[i],0),depth=dot(rel,f);
   if(depth<1||depth>1400)return null;
   const aspect=canvas.clientWidth/canvas.clientHeight,x=dot(rel,right)/depth,y=dot(rel,up)/depth*aspect;
   if(Math.abs(x)>1||Math.abs(y)>1)return null;
   // Approximate occlusion with the same canonical collision rectangles.
   const eye=[view[0]/SCALE,view[2]/SCALE,-view[1]/SCALE];
   for(let i=1;i<15;i++){const f=i/15,p=eye.map((n,k)=>n+(source[k]-n)*f);if(obstacles.some(([bx,bz,w,d,h])=>Math.abs(p[0]-bx)<w/2&&Math.abs(p[2]-bz)<d/2&&p[1]<h))return null;}
   return [(x+1)*canvas.clientWidth/2,(1-y)*canvas.clientHeight/2];
 }
 function updateLabels(view,me){
   const layer=$('nameplate-layer'),active=new Set(),now=performance.now();
   const show=(id,name,x,y,z,height,text)=>{
    const point=projectLabel(coordinate(x,y+height+.25,z),view,[x,y+height+.25,z]);if(!point)return;
    active.add(id);let item=plates.get(id);if(!item){item=document.createElement('div');item.className='nameplate';item.append(document.createElement('span'),document.createElement('span'));item.children[0].className='speech';layer.append(item);plates.set(id,item);}
    item.style.left=point[0]+'px';item.style.top=point[1]+'px';item.children[0].hidden=!text;item.children[0].textContent=text??'';item.children[1].textContent=name;
   };
   for(const player of session.players.values()){
    if(campaign&&player.id===session.id)continue;
    const bubble=speech.get(player.id);if(bubble&&now>bubble.until)speech.delete(player.id);
    const height=(player.appearance?.height??168)/100-(player.pose==='kneel'?.38:0);
    show(player.id,player.name,player.x,player.y,player.z,height,speech.get(player.id)?.text);
   }
   for(const n of session.npcs)if(!n.background&&Math.hypot(n.x-me.x,n.z-me.z)<12)show('npc_'+n.id,n.name,n.x,0,n.z,1.72);
   if(campaign&&session.target&&Math.hypot(me.x-session.target.x,me.z-session.target.z)<12)show('objective','◆ '+session.target.name,session.target.x,0,session.target.z,1.95);
   for(const [id,plate] of plates)if(!active.has(id)){plate.remove();plates.delete(id);}
 }
 function render(){
   const me=session.me;if(!me)return;
   if(campaign){if(!renderMe||Math.hypot(renderMe.x-me.x,renderMe.z-me.z)>3)renderMe={...me};else renderMe={...me,x:renderMe.x+(me.x-renderMe.x)*.68,z:renderMe.z+(me.z-renderMe.z)*.68,y:renderMe.y+(me.y-renderMe.y)*.68};}
   const batch=['hive_begin'];let slot=0;
   const active=new Set([...session.players.keys()].map(id=>id===session.id?'local':id));
   for(const n of session.npcs)active.add('npc_'+n.id);active.add('marker');
   const flags=campaignUI?.data?.flags;
   if(campaign){if(!flags?.permit)for(let i=0;i<9;i++)active.add('rpg_gate'+i);if(!flags?.filter)for(let i=0;i<3;i++)active.add('rpg_hazard'+i);for(let i=0;i<4;i++)active.add('rpg_light'+i);active.add('rpg_terminal');active.add('rpg_pass_station');active.add('rpg_supply_station');active.add('rpg_generator0');active.add('rpg_generator1');active.add('rpg_cargo_w');active.add('rpg_cargo_e');}
   for(const id of slots.keys())if(!active.has(id))slots.delete(id);
   const actor=(id,model,x,y,z,yaw,pose='idle')=>{
    if(campaign&&id.startsWith('rpg_')&&Math.hypot(x-me.x,z-me.z)>36)return;
    if(!model||!/^[a-z0-9_]{1,40}$/.test(model)||![x,y,z,yaw].every(Number.isFinite))return;
    if(!slots.has(id)){const used=new Set(slots.values());let first=0;while(used.has(first))first++;if(first>=48)return;slots.set(id,first);}
    const xyz=coordinate(x,y,z);slot++;
    batch.push('hive_actor '+[slots.get(id),model,...xyz.map(num),num(yaw*deg-180),POSE[pose]??0].join(' '));
   };
   for(const p of session.players.values()){
     const id=p.id===session.id?'local':p.id;
     if(fps&&id==='local')continue;
     if(p.appearance)requestModel(id,p.appearance);
     const visual=campaign&&id==='local'?renderMe:p;actor(id,models.get(id),visual.x,visual.y,visual.z,p.yaw,campaign&&p.pose==='idle'&&(gestures.get(id)||0)>performance.now()?'gesture':p.pose);
   }
   for(const n of [...session.npcs].sort((a,b)=>Math.hypot(a.x-me.x,a.z-me.z)-Math.hypot(b.x-me.x,b.z-me.z))){
     if(Math.hypot(n.x-me.x,n.z-me.z)>36)continue;
     const id='npc_'+n.id;requestModel(id,npcAppearance(n.style,gameAppearance));
     let pos=n;if(campaign&&n.background){const old=npcPositions.get(id)??{x:n.x,z:n.z};pos={x:old.x+(n.x-old.x)*.23,z:old.z+(n.z-old.z)*.23};npcPositions.set(id,pos);}
     actor(id,models.get(id),pos.x,0,pos.z,n.yaw,campaign&&!n.background&&(gestures.get(id)||0)>performance.now()?'gesture':n.pose??'idle');
   }
   if(campaign){
     const atmosphere=(flags?.power?1:0)+' '+(settings.reduceMotion?0:1);
     if(lastAtmosphere!==atmosphere){lastAtmosphere=atmosphere;commands(engine,['hive_atmosphere '+atmosphere]);}
     if(!flags?.permit)for(let i=0;i<9;i++)actor('rpg_gate'+i,models.get('rpg_gate'),-40+i*10,0,-19,0);
     if(!flags?.filter)for(let i=0;i<3;i++)actor('rpg_hazard'+i,models.get('rpg_hazard'),-3+i*3,0,-32,0);
     for(let i=0;i<4;i++)actor('rpg_light'+i,models.get(flags?.power?'rpg_light_on':'rpg_light_off'),i%2?-5:5,0,i<2?-25:-34,0);
     actor('rpg_terminal',models.get(flags?.power?'rpg_terminal_on':'rpg_terminal_off'),-1.7,0,-28,0);
     actor('rpg_pass_station',models.get(flags?.permit?'rpg_terminal_on':'rpg_terminal_off'),-4.8,0,-13,0);
     actor('rpg_supply_station',models.get('rpg_supply'),1.25,0,22,0);
     actor('rpg_generator0',models.get(flags?.power?'rpg_generator_on':'rpg_generator_off'),-5.2,0,-30,0);
     actor('rpg_generator1',models.get(flags?.power?'rpg_generator_on':'rpg_generator_off'),5.2,0,-30,0);
     const decisions=campaignUI?.data?.decisions;if(!decisions?.tithe||decisions.tithe==='mercy')actor('rpg_cargo_w',models.get(flags?.cargoWest?'rpg_cargo_verified':'rpg_cargo_pending'),-7,0,12,0);
     if(!decisions?.tithe)actor('rpg_cargo_e',models.get(flags?.cargoEast?'rpg_cargo_verified':'rpg_cargo_pending'),7,0,12,0);
   }
   if(session.target&&models.has('marker'))actor('marker',models.get('marker'),session.target.x,0,session.target.z,0);
   const view=camera(campaign?renderMe:me);
   if(fps){
     const fov=Math.max(75,Math.min(110,Math.round(settings.fov??90)));
     if(fov!==lastFov){batch.push('default_fov '+fov);lastFov=fov;}
     const npcList=session.npcs.filter(n=>!n.background).map(n=>({...n,kind:'npc',range:2.8,y:1.48}));
     const targets=session.target?[{...session.target,kind:'quest',y:1.25},...npcList]:npcList;
     fpsTarget=contextualTarget(me,angle,pitch,targets,obstacles);
     const blocked=inputBlocked();
     fpsHint.hidden=!fpsReady||blocked||document.pointerLockElement===canvas;reticle.hidden=!fpsReady||blocked||document.pointerLockElement!==canvas;
     useHint.hidden=!fpsTarget||reticle.hidden;
     useHint.textContent=fpsTarget?'E · '+(fpsTarget.kind==='npc'?'Поговорить — '+fpsTarget.name:fpsTarget.action):'';
     if(blocked&&document.pointerLockElement===canvas)releaseLook();
     if(new URLSearchParams(location.search).get('debug')==='1'){document.body.dataset.fpsView=view.map(num).join(',');document.body.dataset.fpsTarget=fpsTarget?.id??'';document.body.dataset.fpsSelfHidden='true';document.body.dataset.fpsFov=String(fov);}
   }
   batch.push('hive_camera '+view.map(num).join(' '),'hive_commit');commands(engine,batch);updateLabels(view,me);
   const direction={getWorldDirection(v){v.set(Math.sin(angle),0,Math.cos(angle));return v;}};
   quest.update(me,.05,direction);npcs.update(me,.05,direction);campaignUI?.update(me);$('district').textContent=me.z<-21?'Мануфакториум':me.z<-7?'Ворота VII':me.z<18?'Нижний рынок':'Транзитный ярус';
   document.body.dataset.onlineActors=String(slot);document.body.dataset.onlinePlayers=String(session.players.size);
 }
 const session=new HiveSession({...(solo?{url:'local://hive',WebSocketImpl:campaign?CampaignSocket:SoloSocket}:{}),onPacket(packet){
    if(campaign){
     if(packet.type==='campaign-modal'&&packet.open){npcs.close?.();gestures.set('local',performance.now()+2200);}
     if(packet.type==='npc-dialogue'&&packet.ok){gestures.set('npc_'+packet.id,performance.now()+2400);gestures.set('local',performance.now()+1600);}
     campaignUI?.receive(packet);
    }
    if(packet.type==='quest')quest.receive(packet);
    if(packet.type==='npcs')npcs.receive(campaign?{...packet,npcs:packet.npcs.filter(n=>!n.background)}:packet);
    if(packet.type==='npc-dialogue')npcs.receive(packet);
    if(packet.type==='chat'){chat(packet.name,packet.text);if(packet.id)speech.set(packet.id,{text:packet.text,until:performance.now()+4000});}
    if(packet.type==='state'){$('online').textContent=solo?'Одиночная игра':'На связи: '+session.players.size;render();}
 },onStatus(next,message){
    if(next==='connected'){if(campaign){document.title='УЛЕЙ · Голоса в статике';$('status').textContent='F — взаимодействие · R — разговор · J — журнал · I — сумка · M — карта';}$('online-state').textContent=solo?'Сектор доступен':'Связь установлена';$('status').textContent=campaign?'F — действие · R — разговор · J — журнал · I — сумка · M — карта':solo?'Одиночная игра · F — действие · J — журнал':'На связи с сервером Улья.';$('online-panel').hidden=false;$('online-chat').hidden=solo;$('launch').hidden=true;offline=false;if(fps){fpsReady=true;fpsHint.hidden=false;document.body.dataset.fpsReady='true';}}
    if(next==='connecting'){$('status').textContent='Подключение к сектору…';}
    if(['denied','disconnected','failed'].includes(next)){
      if(next==='denied')$('error').textContent=message;
      else if(!$('error').textContent)$('error').textContent=message??'Связь прервана. Можно войти ещё раз.';
      $('launch').hidden=false;$('demo').disabled=false;$('demo').textContent='Подключиться снова';$('online-state').textContent='Нет связи';$('online-chat').hidden=true;keys.clear();quest.reset();npcs.reset();$('nameplate-layer').replaceChildren();plates.clear();speech.clear();commands(engine,['hive_clear']);offline=true;if(fps){fpsReady=false;releaseLook();fpsHint.hidden=reticle.hidden=useHint.hidden=true;}
    }
 }});
 if(campaign){
    campaignUI=createCampaignUI({send:packet=>session.send(packet),canvas,settings,audio,onClearKeys:()=>{keys.clear();session.move(0,0);drag=null;npcs.close?.();if(fps)releaseLook();}});
    document.querySelector('header a')?.addEventListener('click',()=>session.send({type:'save'}));
 }
 function join(){if(session.socket&&session.socket.readyState<2)return;$('error').textContent='';$('demo').disabled=true;session.join({name:$('name').value,appearance:state,accessCode:$('access').value,resume,applyAppearance});}
 const focused=()=>['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName);
 function inputBlocked(){return !session.id||offline||Boolean(campaignUI?.blocked())||Boolean(document.querySelector('.npc-panel:not([hidden]), .quest-journal:not([hidden])'))||document.hidden;}
 function clearMovement(){keys.clear();drag=null;if(session.id)session.move(0,0);}
 function releaseLook(){clearMovement();if(document.pointerLockElement===canvas)document.exitPointerLock();}
 function captureLook(){
   if(!fpsReady||inputBlocked())return;
   try{canvas.focus();const result=canvas.requestPointerLock();if(result?.catch)result.catch(()=>{fpsHint.textContent='Не удалось захватить мышь · кликните снова';});}
   catch{fpsHint.textContent='Захват мыши недоступен · попробуйте другой браузер';}
 }
 fpsHint.addEventListener('click',captureLook);
 const movement=new Set(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','KeyQ','KeyE','ShiftLeft','ShiftRight']);
 window.addEventListener('keydown',e=>{
   if(offline||!session.id)return;
   if(campaign&&e.code==='Escape'&&quest.isJournalOpen?.()){quest.closeJournal();canvas.focus();e.preventDefault();e.stopImmediatePropagation();return;}
   if(campaignUI?.key(e)){e.preventDefault();e.stopImmediatePropagation();return;}
   if(campaignUI?.blocked()||focused())return;
   if(fps&&document.pointerLockElement!==canvas&&movement.has(e.code)){e.preventDefault();e.stopImmediatePropagation();return;}
   if(fps&&e.code==='KeyE'&&!e.repeat&&!inputBlocked()&&document.pointerLockElement===canvas){
    e.preventDefault();e.stopImmediatePropagation();
    const t=fpsTarget;if(t){const accepted=t.kind==='npc'?npcs.interactTarget(t.id):session.send({type:'quest',target:t.id});if(accepted)releaseLook();}
    return;
   }
   if(campaign&&document.querySelector('.npc-panel:not([hidden]), .quest-journal:not([hidden])')&&(movement.has(e.code)||['Space','KeyF','KeyK'].includes(e.code))){e.preventDefault();e.stopImmediatePropagation();return;}
   if(!solo&&e.code==='Enter'){e.preventDefault();$('chat-text').focus();keys.clear();return;}
   if(!e.repeat&&(e.code==='Space'||e.code==='KeyK')){e.preventDefault();e.stopImmediatePropagation();session.action(e.code==='Space'?'jump':'kneel');return;}
   if(movement.has(e.code)){keys.add(e.code);e.preventDefault();e.stopImmediatePropagation();}
 },true);
 window.addEventListener('keyup',e=>{if(keys.delete(e.code))e.stopImmediatePropagation();},true);
 window.addEventListener('blur',()=>{clearMovement();if(fps)releaseLook();});
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&fps)releaseLook();});
 document.addEventListener('fullscreenchange',()=>{if(fps&&!document.fullscreenElement)releaseLook();});
 // Online camera owns drag input, never captures the mouse with the local
 // Half-Life client, so dialogue and chat remain immediately clickable.
 document.addEventListener('pointerlockchange',()=>{
  if(!fps){if(document.pointerLockElement===canvas)document.exitPointerLock();return;}
  const locked=document.pointerLockElement===canvas;
  document.body.dataset.fpsLocked=String(locked);if(!locked)clearMovement();fpsHint.textContent='Кликните для управления';render();
 });
 document.addEventListener('pointerlockerror',()=>{if(fps)fpsHint.textContent='Захват мыши не разрешён · попробуйте снова';});
 if(fps)setFPSLookHandler(e=>{
  if(inputBlocked())return;
  const result=lookDelta(angle,pitch,e.movementX||0,e.movementY||0,settings.sensitivity,settings.invertY);angle=result.yaw;pitch=result.pitch;
  if(new URLSearchParams(location.search).get('debug')==='1')document.body.dataset.fpsMouse=(Number(document.body.dataset.fpsMouse??0)+1).toString();render();
 });
 window.addEventListener('mousedown',e=>{if(e.target===canvas&&session.id){e.preventDefault();e.stopImmediatePropagation();}},true);
 window.addEventListener('click',e=>{if(e.target===canvas&&session.id){e.preventDefault();e.stopImmediatePropagation();}},true);
 canvas.addEventListener('pointerdown',e=>{if(session.id){e.preventDefault();if(fps){if(document.pointerLockElement!==canvas)captureLook();return;}drag={x:e.clientX,y:e.clientY};canvas.setPointerCapture?.(e.pointerId);canvas.focus();}});
 document.addEventListener('focusin',e=>{if(e.target!==canvas&&document.pointerLockElement===canvas)document.exitPointerLock();});
 canvas.addEventListener('pointermove',e=>{if(fps||!drag||campaignUI?.blocked())return;angle-=((document.pointerLockElement===canvas?e.movementX:e.clientX-drag.x)||0)*.006*settings.sensitivity;pitch=Math.max(-.2,Math.min(1.15,pitch+((document.pointerLockElement===canvas?e.movementY:e.clientY-drag.y)||0)*.005*settings.sensitivity));drag={x:e.clientX,y:e.clientY};render();});
 for(const type of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(type,()=>{drag=null;});
 canvas.addEventListener('wheel',e=>{if(session.id){e.preventDefault();if(fps)return;distance=Math.max(2.8,Math.min(12,distance+e.deltaY*.008));render();}},{passive:false});
 $('chat-form').addEventListener('submit',e=>{e.preventDefault();const input=$('chat-text'),text=input.value.trim();if(text){session.send({type:'chat',text});input.value='';input.blur();canvas.focus();}});
 document.querySelectorAll('.touch-controls button').forEach(button=>{
   button.addEventListener('pointerdown',e=>{e.preventDefault();button.setPointerCapture(e.pointerId);if(button.dataset.action)session.action(button.dataset.action);else keys.add(button.dataset.key);});
   for(const ev of ['pointerup','pointercancel','lostpointercapture'])button.addEventListener(ev,()=>keys.delete(button.dataset.key));
 });
 setInterval(()=>{
   if(!session.id)return;
   if(campaignUI?.blocked()||campaign&&document.querySelector('.npc-panel:not([hidden]), .quest-journal:not([hidden])')||fps&&(inputBlocked()||document.pointerLockElement!==canvas)){clearMovement();return;}
   if(!fps){if(keys.has('KeyQ'))angle+=.085;if(keys.has('KeyE'))angle-=.085;}
   const a=focused()?0:(+(keys.has('KeyW')||keys.has('ArrowUp')))-(+(keys.has('KeyS')||keys.has('ArrowDown')));
   const b=focused()?0:(+(keys.has('KeyD')||keys.has('ArrowRight')))-(+(keys.has('KeyA')||keys.has('ArrowLeft')));
   const [dx,dz]=movementAxes(angle,a,b);session.move(dx,dz,keys.has('ShiftLeft')||keys.has('ShiftRight'));
 },50);
 if(!fps&&(!appearance||campaign))requestModel('local',state);
 // Quest target is an original HUD marker model generated by our writer.
 try{const {encodeGoldSrcModel:encode}=await dynamicImport('/xash/runtime/model-export.js');
  const position=new Float32Array([0,0,0,5,0,10,0,5,10,-5,0,10,0,-5,10,0,0,20]),normal=new Float32Array(position.length).fill(0);for(let i=2;i<normal.length;i+=3)normal[i]=1;
  const uv=new Float32Array(position.length/3*2).fill(.5);const texture={width:8,height:8,rgba:new Uint8Array(Array.from({length:64},()=>[223,180,65,255]).flat()),fullbright:true,masked:false};
  const result=await encode({version:1,meshes:[{name:'marker',position,normal,uv,indices:new Uint32Array([0,1,2,0,2,3,0,3,4,0,4,1,5,2,1,5,3,2,5,4,3,5,1,4]),texture:0}],textures:[texture]},{animated:false,targetTriangles:100});
  fs.writeFile(modelDir+'/marker.mdl',result.bytes);models.set('marker','marker');
 }catch(error){console.warn('Marker build',error.message);}
 if(campaign){try{const props=await encodeCampaignProps(encodeGoldSrcModel);for(const [id,bytes] of Object.entries(props)){fs.writeFile(modelDir+'/'+id+'.mdl',bytes);models.set(id,id);}}catch(error){console.warn('Campaign prop build',error.message);}}
 return {join,session};
}
