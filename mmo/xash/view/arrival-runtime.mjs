// Native first-person arrival runtime. Engine supplies movement and collision;
// chapter handles the narrative and UI consumes snapshots. No DOM game rules.
import {ArrivalChapter} from './arrival-chapter.mjs';
import {ARRIVAL_TARGETS as T} from './arrival-content.mjs';
const $=id=>document.getElementById(id);
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
const sha=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
const fmt=n=>Number(n).toFixed(3);
export async function createArrivalRuntime(engine,canvas,{resume=false,audio}={}){
 const body=document.body;body.classList.add('arrival-story');let state=null,modal=null,inventory=false,ready=false;
 const hud=el('aside','arrival-hud'),title=el('div','arrival-zone','СЕКТОР VII / ПРИБЫТИЕ'),goal=el('div','arrival-goal'),save=el('small','arrival-save');hud.append(title,goal,save);
 const reticle=el('span','fps-reticle');reticle.hidden=true;reticle.setAttribute('aria-hidden','true');
 const prompt=el('span','fps-use');prompt.hidden=true;
 const capture=el('button','fps-capture','Кликните для управления');capture.type='button';capture.hidden=true;
 const layer=el('section','arrival-dialog-layer');layer.hidden=true;layer.setAttribute('role','dialog');layer.setAttribute('aria-modal','true');layer.setAttribute('aria-label','Диалог');
 const panel=el('div','arrival-dialog'),heading=el('h2','arrival-dialog-title'),text=el('p','arrival-dialog-text'),choices=el('div','arrival-choices'),feedback=el('p','arrival-feedback');
 const close=el('button','arrival-close','Закрыть');close.type='button';panel.append(heading,text,choices,feedback,close);layer.append(panel);body.append(hud,reticle,prompt,capture,layer);
 const release=()=>{for(const cmd of ['-forward','-back','-moveleft','-moveright','-jump','-duck','-use'])engine.em.command(cmd);if(document.pointerLockElement===canvas)document.exitPointerLock();};
 const grab=()=>{if(!ready||modal||inventory)return;canvas.focus();try{canvas.requestPointerLock()?.catch?.(()=>{capture.textContent='Нажмите снова для обзора';});}catch{capture.textContent='Захват мыши недоступен';}};
 capture.addEventListener('click',grab);
 const actorRoster=[
  ['prefect',T.clerk.x,T.clerk.y,T.clerk.z,0,'clerk'],
  ['worker',T.worker.x,T.worker.y,T.worker.z,0,'worker'],
  ['worker',-11.2,4.5,8.15,Math.PI,'queue1'],
  ['worker',-10.0,4.5,6.3,Math.PI,'queue2'],
  ['merchant',-10.4,4.5,12.7,Math.PI,'queue3'],
  ['guard',-7.1,4.5,4.7,0,'guard'],
  ['worker',1.5,0,-9,0,'cargo'],
  ['enginseer',12.8,7.5,-9,Math.PI/2,'upper']
 ];
 const fs=engine.em.FS,models=new Map();const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 const manifest=await fetch('/xash/avatars/manifest.json').then(r=>{if(!r.ok)throw Error('Пресеты жителей недоступны');return r.json();});
 for(const style of new Set(actorRoster.map(a=>a[0]))){
  const item=manifest.find(m=>m.style===style&&/^[a-f0-9]{20}$/.test(m.hash)&&m.file==='a_'+m.hash+'.mdl');
  if(!item)throw Error('Нет готовой модели '+style);
  const response=await fetch('/xash/avatars/'+item.file);if(!response.ok)throw Error('Модель '+style+' недоступна');
  const bytes=new Uint8Array(await response.arrayBuffer());
  if(bytes.length>2*1024*1024||String.fromCharCode(...bytes.subarray(0,4))!=='IDST'||await sha(bytes)!==item.sha)throw Error('Модель '+style+' не прошла сверку');
  fs.writeFile(dir+'/'+item.file,bytes);models.set(style,'a_'+item.hash);
 }
 function drawActors(view){
  engine.em.command('hive_begin');
  actorRoster.forEach(([style,x,y,z,yaw,id],slot)=>{
   if(id==='worker'&&state?.flags.workerAdmitted){x=-10;z=-6.4;y=4.5;}if(id==='worker')body.dataset.arrivalWorkerZ=String(z);
   const gesture=modal?.target===id?3:0;
   engine.em.command('hive_actor '+[slot,models.get(style),fmt(x*36),fmt(-z*36),fmt(y*36),fmt(yaw*180/Math.PI-180),gesture].join(' '));
  });
  if(view){engine.em.command('hive_camera '+view.map(fmt).join(' '));engine.em.command('hive_commit');}else engine.em.command('hive_native_commit');body.dataset.arrivalActors=String(actorRoster.length);
 }
 const goals={arrival:'Подойдите к стойке регистрации.',investigate:'Проверьте реестр или выслушайте рабочего.',permit:'Пройдите через служебные ворота.',complete:'Прибытие завершено. Сектор VII открыт.'};
 function menuVisible(){return Boolean(modal)||inventory;}
 function updateHUD(){
  const locked=document.pointerLockElement===canvas,visible=ready&&!menuVisible();
  capture.hidden=!visible||locked;reticle.hidden=!visible||!locked;const t=visible&&locked?chapter.candidate():null;
  prompt.hidden=!t;prompt.textContent=t?'E · '+t.description:'';
  body.dataset.arrivalTarget=t?.id??'';
 }
 function openModal(packet){
  modal=packet;release();heading.textContent=packet.title;text.textContent=packet.text;feedback.textContent='';choices.replaceChildren();
  for(const o of packet.options){const b=el('button','arrival-option',o.label);b.type='button';b.disabled=o.disabled===true;
   if(o.detail)b.append(el('small','',o.detail));b.addEventListener('click',()=>{chapter.answer(o.id);});choices.append(b);}
  layer.hidden=false;choices.querySelector('button:not([disabled])')?.focus();updateHUD();drawActors();
 }
 function inventoryShow(){
  if(modal)return;inventory=true;chapter.pause(true);release();heading.textContent='Журнал и вещи';text.textContent=goals[state?.stage]??'';choices.replaceChildren();
  const info=el('p','arrival-balance',(state?.credits??0)+' кр. · '+(state?.xp??0)+' XP · Власть '+(state?.reputation.authority??0)+' · Жители '+(state?.reputation.residents??0));choices.append(info);
  for(const item of state?.items??[]){const p=el('div','arrival-item',item.name);p.append(el('small','',item.description));choices.append(p);}
  feedback.textContent='';layer.hidden=false;close.focus();updateHUD();
 }
 function dismiss(){
  if(inventory){inventory=false;chapter.pause(false);layer.hidden=true;updateHUD();return;}
  if(modal)chapter.close();
 }
 close.addEventListener('click',dismiss);
 const chapter=new ArrivalChapter(packet=>{
  if(packet.type==='arrival-state'){
   state=packet;body.dataset.arrivalStage=packet.stage;body.dataset.arrivalDecision=packet.decision??'';body.dataset.arrivalPermit=String(packet.flags.permit);
   if(packet.message&&packet.stage==='permit')audio?.notify?.('success');goal.textContent=goals[packet.stage]??'';save.textContent=packet.saveStatus==='saved'?'Сохранено':'Сохранение недоступно';drawActors();updateHUD();
  }
  if(packet.type==='arrival-modal'){
   if(packet.open)openModal(packet);else{modal=null;layer.hidden=true;feedback.textContent='';updateHUD();drawActors();}
  }
  if(packet.type==='arrival-feedback')feedback.textContent=packet.message;
  if(packet.type==='arrival-native-effect'&&packet.id==='hive_arrival_exit')engine.em.command('hive_arrival_gate');
 });
 if(!chapter.join({resume}))throw Error('Сохранение «Прибытия» недоступно');
 if(!resume){
  release();body.dataset.arrivalIntro='playing';body.classList.add('arrival-intro-active');
  const caption=el('div','arrival-intro-caption','Громкоговоритель · Сектор VII. Граждане, приготовьте наряды.');
  const skip=el('button','arrival-skip','Пропустить вступление');skip.type='button';body.append(caption,skip);
  let skipped=false;skip.addEventListener('click',()=>{skipped=true;});audio?.arrivalCue?.(false);
  const begun=performance.now(),duration=3900;
  await new Promise(resolve=>{
   function frame(now){
    const t=Math.min(1,(now-begun)/duration),ease=t*t*(3-2*t),z=23.4-(23.4-19)*ease;
    drawActors([-360,-z*36,226,0,90]);
    if(skipped||t>=1)resolve();else requestAnimationFrame(frame);
   }requestAnimationFrame(frame);
  });
  audio?.arrivalCue?.(true);drawActors();caption.remove();skip.remove();body.classList.remove('arrival-intro-active');body.dataset.arrivalIntro='complete';
 }else body.dataset.arrivalIntro='skipped-continue';
 ready=true;updateHUD();$('status').textContent='Атриум VII · E — действие · I — журнал · Esc — пауза';
 document.addEventListener('pointerlockchange',updateHUD);
 document.addEventListener('visibilitychange',()=>{if(document.hidden){release();chapter.save();}});
 function onEngineLine(line){
  if(line.includes('HIVE_NATIVE_POSE')||line.includes('HIVE_NATIVE_TRACE')){chapter.observeEngineLine(line);const p=chapter.motion.current();if(p)audio?.state?.(p,state?.flags);updateHUD();}
  if(line.includes('HIVE_ARRIVAL_GATE_NATIVE'))body.dataset.arrivalGateNative='true';
 }
 function handleKey(event){
  if(!ready)return false;
  const code=event.code;
  if(event.type==='keyup'&&menuVisible()&&['KeyW','KeyA','KeyS','KeyD','Space','ShiftLeft','KeyE'].includes(code))return true;
  if(event.type!=='keydown'||event.repeat)return false;
  if(code==='Escape'&&menuVisible()){dismiss();return true;}
  if(menuVisible())return ['KeyW','KeyA','KeyS','KeyD','Space','KeyE','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','KeyI','KeyJ'].includes(code);
  if(code==='KeyI'||code==='KeyJ'){inventoryShow();return true;}
  if(code==='KeyE'&&document.pointerLockElement===canvas){
   const r=chapter.requestInteraction();if(r){engine.em.command('hive_native_trace '+[r.token,...r.coordinates.map(fmt)].join(' '));return true;}
  }
  return false;
 }
 return {onEngineLine,handleKey,chapter};
}
