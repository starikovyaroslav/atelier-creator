import {canonicalStoryCode,normalizeStoryBindings,storyBindingLegend,keyLabel} from './story-bindings.mjs';
import {MOVE_KEYS,RELEASE_NATIVE_MOVEMENT,movementSettingsControls} from './native-movement-profile.mjs';
import {enterCampaign,continuation} from './hive-chapter-launch.mjs';
import layout from './atrium-layout.json' with {type:'json'};
import {actorRoster as authoredRoster} from './zone-contract.mjs';
import {activateRationStatus} from './atrium-hero.mjs';
// Native first-person arrival runtime. Engine supplies movement and collision;
// chapter handles the narrative and UI consumes snapshots. No DOM game rules.
import {ArrivalChapter} from './arrival-chapter.mjs';
import {ARRIVAL_TARGETS as T} from './arrival-content.mjs';
import {ARRIVAL_INTRO,NativeLiftScene} from './arrival-scene.mjs';
import {ambientActor,actorAnimation} from './arrival-ambient.mjs';
import {nativeCamera} from './native-camera.mjs';
import {writeSettings,presentationPreferencesControls,applyPresentationPreferences} from './campaign-settings.mjs';
import {createArrivalMap} from './arrival-map.mjs';
import {cycleMenuFocus} from './arrival-input.mjs';
const $=id=>document.getElementById(id);
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
const sha=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
const fmt=n=>Number(n).toFixed(3);
export async function createArrivalRuntime(engine,canvas,{resume=false,origin,audio,settings,liftMotion,onJoin=()=>{}}={}){
 const camera=nativeCamera(engine,settings);const body=document.body;body.classList.add('arrival-story');let state=null,modal=null,inventory=false,paused=false,ready=false,wasLocked=false,journalMap=null,journalPose=null,personaPanel=null;
 const hud=el('aside','arrival-hud'),title=el('div','arrival-zone','СЕКТОР VII / ПРИБЫТИЕ'),goal=el('div','arrival-goal'),save=el('small','arrival-save');hud.append(title,goal,save);const controls=el('div','arrival-control-hint','WASD · движение   E · действие   I · журнал   V · камера   Esc · меню');controls.hidden=true;
 const reticle=el('span','fps-reticle');reticle.hidden=true;reticle.setAttribute('aria-hidden','true');
 const prompt=el('span','fps-use');prompt.hidden=true;
 const capture=el('button','fps-capture','Кликните для управления');capture.type='button';capture.hidden=true;
 const layer=el('section','arrival-dialog-layer');layer.hidden=true;layer.setAttribute('role','dialog');layer.setAttribute('aria-modal','true');layer.setAttribute('aria-label','Диалог');
 const panel=el('div','arrival-dialog'),heading=el('h2','arrival-dialog-title'),text=el('p','arrival-dialog-text'),choices=el('div','arrival-choices'),feedback=el('p','arrival-feedback');
 const close=el('button','arrival-close','Закрыть');close.type='button';panel.append(heading,text,choices,feedback,close);layer.append(panel);body.append(hud,reticle,prompt,capture,layer,controls);
 const release=()=>{engine.em.command('hive_arrival_permit 0');engine.em.command('hive_arrival_look 0');for(const cmd of RELEASE_NATIVE_MOVEMENT)engine.em.command(cmd);if(document.pointerLockElement===canvas)document.exitPointerLock();};
 const grab=()=>{if(!ready||modal||inventory||paused)return;canvas.focus();try{canvas.requestPointerLock()?.catch?.(()=>{capture.textContent='Нажмите снова для обзора';});}catch{capture.textContent='Захват мыши недоступен';}};
 capture.addEventListener('click',grab);
 const actorRoster=authoredRoster(layout);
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
 const ambientStart=performance.now();const clocks=new Map();let workerDepartureAt=null,workerRestored=false,gateAcknowledged=false,gateRestored=false;
 function drawActors(view){
  engine.em.command('hive_begin');
  const seconds=(performance.now()-ambientStart)/1000,player=ready?chapter.motion.current():null;
  actorRoster.forEach(([style,x,y,z,yaw,id],slot)=>{
   const a=ambientActor(id,[x,y,z,yaw],seconds,{talking:modal?.target===id||(modal?.target==='exit'&&id==='worker'&&state?.flags.workerAdmitted),player,workerAdmitted:state?.flags.workerAdmitted,workerTravel:workerRestored?Infinity:workerDepartureAt===null?0:Math.max(0,(performance.now()-workerDepartureAt)/1000)});
   if(id==='worker'){body.dataset.arrivalWorkerZ=String(a.z);body.dataset.arrivalWorkerX=fmt(a.x);body.dataset.arrivalWorkerGesture=String(a.sequence);body.dataset.arrivalWorkerArrived=String(a.arrived===true);}
   if(id==='cargo')body.dataset.arrivalCargoX=fmt(a.x);
   if(id==='upper')body.dataset.arrivalUpperZ=fmt(a.z);
   const clock=actorAnimation(id,a,seconds,clocks.get(id));clocks.set(id,clock);
   engine.em.command('hive_actor '+[slot,models.get(style),fmt(a.x*36),fmt(-a.z*36),fmt(a.y*36),fmt(a.yaw*180/Math.PI-180),a.sequence,fmt(clock.phase),fmt(clock.rate)].join(' '));
  });
  if(view){engine.em.command('hive_camera '+view.map(fmt).join(' '));engine.em.command('hive_commit');}else engine.em.command('hive_native_commit');body.dataset.arrivalActors=String(actorRoster.length);
 }
 let lastAmbient=0,ambientFrame=0,lastLiftQuery=-Infinity,liftStarted=false,liftBraked=false;
 function queryLift(now,interval=125){
  if(liftMotion&&!liftMotion.landed&&now-lastLiftQuery>=interval){
   lastLiftQuery=now;engine.em.command('hive_arrival_lift_sample');
  }
 }
 function startLift(){
  if(liftStarted)return;liftStarted=true;
  engine.em.command('hive_arrival_lift_start');
  audio?.arrivalCue?.(false);
 }
 function brakeLift(){
  if(liftBraked||!liftMotion?.landed)return;liftBraked=true;audio?.arrivalCue?.(true);
 }
 const animateAmbient=now=>{
  if(!document.hidden&&ready&&now-lastAmbient>=125){lastAmbient=now;drawActors();queryLift(now,250);brakeLift();}
  ambientFrame=requestAnimationFrame(animateAmbient);
 };
 const goals={arrival:'Подойдите к стойке регистрации.',permit:'Пройдите через служебные ворота.',complete:'Прибытие завершено. Сектор VII открыт.'};
 function currentGoal(packet=state){
  if(packet?.stage==='permit')return packet.flags.rationReady?'Квитанция получена. Подойдите к служебному выходу.':'Пройдите через ворота к ведомости пайков слева.';
  if(packet?.stage!=='investigate')return goals[packet?.stage]??'';
  if(!packet.flags.hasEvidence)return 'Проверьте реестр или выслушайте Иво.';
  if(!packet.flags.auditReady)return 'Сервисный ярус +7,5 м: проход «СЕРВИС VII» у очереди, мост и лестница. Сверьте архивный терминал рядом с Ремом.';
  return 'Вернитесь к регистратору. Выберите, чей наряд подтвердить.';
 }
 function menuVisible(){return Boolean(modal)||inventory||paused;}
 function updateHUD(){
  const locked=document.pointerLockElement===canvas,visible=ready&&!menuVisible();
  capture.hidden=!visible||locked;reticle.hidden=!visible||!locked;controls.hidden=!visible;const t=visible&&locked?chapter.candidate():null;
  prompt.hidden=!t;prompt.textContent=t?'E · '+t.description:'';
  body.dataset.arrivalTarget=t?.id??'';
 }
 function openModal(packet){
  modal=packet;layer.classList.toggle('arrival-archive',Boolean(packet.audit||packet.ration));layer.setAttribute('aria-label',packet.ration?'Ведомость пайков':packet.audit?'Архив и сверка':'Разговор');release();close.textContent='Закрыть';heading.textContent=packet.title;text.textContent=packet.text;feedback.textContent='';choices.replaceChildren();
  if(packet.audit||packet.ration){
   const ledger=packet.audit||packet.ration,isRation=Boolean(packet.ration);
   const log=el('section','arrival-archive-ledger');log.setAttribute('aria-label',isRation?'Ведомость выдачи довольствия':'Журнал событий узла');
   const strap=el('div','arrival-archive-status',(isRation?'ПАЁК VII / ВЕДОМОСТЬ · ':'УЗЕЛ VII / АВТОНОМНЫЙ ЖУРНАЛ · ')+(ledger.index>=ledger.total?'ПОДПИСАНО':'СВЕРКА '+(ledger.index+1)+'/'+ledger.total));
   const table=el('table','arrival-archive-table'),thead=el('thead',''),tr=el('tr','');
   (isRation?['Наряд','Получатель','Статус']:['Время','Источник','Запись']).forEach(v=>tr.append(el('th','',v)));thead.append(tr);table.append(thead);
   const tbody=el('tbody','');for(const row of ledger.rows){const r=el('tr','');for(const [i,v] of [row.time,row.source,row.record].entries())r.append(el('td',i===0?'archive-time':'',v));tbody.append(r);}table.append(tbody);log.append(strap,table);choices.append(log);
   audio?.notify?.('archive');
  }
  for(const o of packet.options){const b=el('button','arrival-option',o.label);b.type='button';b.disabled=o.disabled===true;
   if(o.detail)b.append(el('small','',o.detail));b.addEventListener('click',()=>{chapter.answer(o.id);});choices.append(b);}
  layer.hidden=false;(choices.querySelector('button:not([disabled])')??close).focus();updateHUD();drawActors();
 }
 function renderPersona(){
  if(!personaPanel||!state?.persona)return;
  const profile=state.persona,wasOpen=personaPanel.open;
  personaPanel.replaceChildren(el('summary','arrival-persona-summary','Личность · '+profile.originName+' · '+profile.points+' очк.'));
  const list=el('div','arrival-skill-list');
  for(const skill of profile.skills){
   const row=el('div','arrival-skill-row'),label=el('div','arrival-skill-name',skill.label+' · '+skill.level+'/3');
   label.append(el('small','',skill.description));row.append(label);
   if(skill.canTrain){const b=el('button','arrival-train','Улучшить');b.type='button';b.setAttribute('aria-label','Улучшить '+skill.label);b.addEventListener('click',()=>{if(chapter.train(skill.id))personaPanel.querySelector('summary')?.focus();});row.append(b);}
   list.append(row);
  }
  personaPanel.append(list);personaPanel.open=wasOpen;
 }
 function inventoryShow(){
  if(modal||paused||inventory)return;
  // Capture the last fresh native pose before releasing input. Subsequent
  // native telemetry updates the marker if the moving hull settles.
  journalPose=chapter.motion.current();
  inventory=true;close.textContent='Закрыть журнал';chapter.pause(true);release();heading.textContent='Журнал смены';text.textContent=currentGoal();choices.replaceChildren();
  layer.classList.add('arrival-journal');layer.setAttribute('aria-label','Журнал и план Атриума');
  journalMap=createArrivalMap(state,journalPose);
  const items=el('section','arrival-journal-items');
  const label=el('h3','arrival-inventory-title','Доказательства и довольствие');
  const info=el('p','arrival-balance',(state?.credits??0)+' кр. · '+(state?.xp??0)+' XP · Власть '+(state?.reputation.authority??0)+' · Жители '+(state?.reputation.residents??0));
  items.append(label,info);
  for(const item of state?.items??[]){const p=el('div','arrival-item',item.name);p.append(el('small','',item.description));items.append(p);}
  if(!(state?.items?.length))items.append(el('p','arrival-journal-empty','Пока нет полученных документов.'));
  personaPanel=el('details','arrival-persona');items.append(personaPanel);renderPersona();
  choices.append(journalMap.root,items);
  feedback.textContent='';layer.hidden=false;close.focus();updateHUD();
 }
 function updateJournalPose(pose){
  if(!journalMap||!inventory||!pose)return;
  if(!journalPose||Math.hypot(pose.x-journalPose.x,pose.y-journalPose.y,pose.z-journalPose.z)>.035||Math.abs(pose.yaw-journalPose.yaw)>.035){
   journalPose=pose;journalMap.update(state,pose);
  }
 }
 function focusCapture(){if(ready&&!menuVisible()&&document.pointerLockElement!==canvas)capture.focus({preventScroll:true});}
 let appliedFx=null;
 function applySettings(){
  if(!settings)return;
  engine.em.command('sensitivity '+fmt(2*settings.sensitivity));
  engine.em.command('default_fov '+fmt(settings.fov));
  engine.em.command('m_pitch '+fmt(settings.invertY?-.022:.022));
  const fx=settings.atriumEffects!==false;if(fx!==appliedFx){appliedFx=fx;engine.em.command('hive_atrium_fx '+(fx?'1':'0'));}
  audio?.apply?.();writeSettings(settings);
 }
 function pauseShow(){
  if(!ready||menuVisible())return;
  paused=true;chapter.pause(true);chapter.save();release();
  layer.classList.add('arrival-pause');layer.setAttribute('aria-label','Пауза и настройки');heading.textContent='Смена приостановлена';
  text.textContent='Сектор VII · '+(currentGoal());
  choices.replaceChildren();feedback.textContent='';close.textContent='Вернуться в игру';
  choices.append(el('div','arrival-control-legend','WASD · движение / Space · прыжок / Ctrl/C · присед / Shift · медленно / E · действие   /   I · журнал   /   V · камера   /   Esc · пауза'));
  if(settings){
   const form=el('div','arrival-settings');form.append(camera.control(),movementSettingsControls(settings,writeSettings),presentationPreferencesControls(settings,writeSettings));
   const control=(name,key,min,max,step,type='range')=>{
    const row=el('label','arrival-setting'),input=el('input');input.type=type;
    row.append(el('span','',name),input);if(type==='checkbox')input.checked=settings[key];
    else{input.min=min;input.max=max;input.step=step;input.value=settings[key];}
    input.addEventListener('input',()=>{settings[key]=type==='checkbox'?input.checked:Number(input.value);applySettings();});
    form.append(row);
   };
   control('Громкость','volume',0,1,.05);control('Без звука','muted',0,0,0,'checkbox');control('Пар, пыль и декоративный свет','atriumEffects',0,0,0,'checkbox');
   control('Чувствительность мыши','sensitivity',.4,2,.1);control('Угол обзора','fov',75,110,1);
   control('Инверсия мыши','invertY',0,0,0,'checkbox');
   const row=el('label','arrival-setting'),quality=el('select');row.append(el('span','','Разрешение при следующем запуске'),quality);
   for(const [value,name] of [[.6,'60%'],[.85,'85%'],[1,'100%']]){const opt=el('option','',name);opt.value=value;quality.append(opt);}
   quality.value=settings.quality;quality.addEventListener('change',()=>{settings.quality=Number(quality.value);writeSettings(settings);});form.append(row);choices.append(form);
  }
  const full=el('button','arrival-option',document.fullscreenElement?'Выйти из полного экрана':'На весь экран');full.type='button';full.onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();full.textContent=document.fullscreenElement?'Выйти из полного экрана':'На весь экран';}catch{feedback.textContent='Полноэкранный режим недоступен в этом браузере.';}};choices.append(full);
  const main=el('a','arrival-return','Сохранить и выйти в главное меню');main.href='/';choices.append(main);
  layer.hidden=false;close.focus();updateHUD();
 }
 function dismiss(){
  if(paused){paused=false;chapter.pause(false);layer.hidden=true;layer.classList.remove('arrival-pause');updateHUD();focusCapture();return;}
  if(inventory){inventory=false;journalMap=null;journalPose=null;personaPanel=null;chapter.pause(false);layer.hidden=true;layer.classList.remove('arrival-journal');updateHUD();focusCapture();return;}
  if(modal)chapter.close();
 }
 close.addEventListener('click',dismiss);
 const chapter=new ArrivalChapter(packet=>{
  if(packet.type==='arrival-state'){
   const prior=state;state=packet;body.dataset.arrivalOrigin=packet.persona?.origin??'';body.dataset.arrivalSkillPoints=String(packet.persona?.points??0);if(inventory)renderPersona();if(!prior&&resume&&packet.flags.workerAdmitted)workerRestored=true;if(packet.flags.workerAdmitted&&!workerRestored&&gateAcknowledged&&workerDepartureAt===null)workerDepartureAt=performance.now();body.dataset.arrivalStage=packet.stage;body.dataset.arrivalDecision=packet.decision??'';body.dataset.arrivalPermit=String(packet.flags.permit);body.dataset.arrivalAuditReady=String(packet.flags.auditReady);body.dataset.arrivalRationReady=String(packet.flags.rationReady);if(packet.flags.permit&&packet.decision&&prior?.decision!==packet.decision)activateRationStatus(engine,packet.decision);
   if(packet.stage==='complete'&&continuation().status==='ready'&&!document.getElementById('hive-next-chapter')){const next=el('button','primary hive-next-chapter','Продолжить · Десятина');next.id='hive-next-chapter';next.type='button';release();next.addEventListener('click',()=>{const url=enterCampaign();if(url)location.assign(url);else next.textContent='Не удалось сохранить переход · повторите';});body.append(next);}
   if(packet.flags.permit){controls.textContent='WASD · движение   E · действие   I · журнал   P · пропуск   V · камера   Esc · меню';}if(packet.stage==='permit'&&prior?.stage==='investigate'){audio?.notify?.('success');engine.em.command('hive_arrival_permit 1');}if(packet.flags.auditReady&&!prior?.flags.auditReady&&prior)audio?.notify?.('archiveSigned');if(packet.flags.rationReady&&!prior?.flags.rationReady&&prior)audio?.notify?.('archiveSigned');goal.textContent=currentGoal(packet);save.textContent=packet.saveStatus==='saved'?'Сохранено':'Сохранение недоступно';drawActors();updateHUD();
  }
  if(packet.type==='arrival-modal'){
   if(packet.open)openModal(packet);else{modal=null;layer.hidden=true;layer.classList.remove('arrival-archive');feedback.textContent='';updateHUD();drawActors();focusCapture();}
  }
  if(packet.type==='arrival-feedback'){feedback.textContent=packet.message;audio?.notify?.('failure');}
  if(packet.type==='arrival-native-effect'&&packet.id==='hive_arrival_exit'){gateRestored=packet.restore===true;engine.em.command('hive_arrival_gate');}
 });
 if(!chapter.join({resume,origin}))throw Error('Сохранение «Прибытия» недоступно');onJoin();
 if(!resume){
  release();body.dataset.arrivalIntro='playing';body.classList.add('arrival-intro-active');
  const caption=el('div','arrival-intro-caption',ARRIVAL_INTRO.cues.waiting);
  const skip=el('button','arrival-skip',ARRIVAL_INTRO.skipLabel);skip.type='button';body.append(caption,skip);
  let skipped=false;skip.addEventListener('click',()=>{skipped=true;});
  let scene=null,cameraSet=false,cameraSamples=0,lastActors=-Infinity;
  await new Promise(resolve=>{
   function frame(now){
    if(!scene)scene=new NativeLiftScene(ARRIVAL_INTRO,now);
    if(!skipped)queryLift(now,ARRIVAL_INTRO.liftPollMs);
    const frameState=scene.step(now,liftMotion,{skip:skipped,liftStarted});
    if(frameState.start)startLift();if(frameState.brake)brakeLift();
    if(frameState.cue)caption.textContent=frameState.cue;
    const view=frameState.view;
    if(view){
     if(!cameraSet||now-lastActors>=ARRIVAL_INTRO.actorRefreshMs){drawActors(view);cameraSet=true;lastActors=now;}
     else engine.em.command('hive_arrival_camera '+view.map(fmt).join(' '));
     body.dataset.arrivalLiftCameraY=fmt(view[2]);body.dataset.arrivalLiftCameraSamples=String(++cameraSamples);
    }
    if(frameState.result){resolve(frameState.result);return;}
    requestAnimationFrame(frame);
   }requestAnimationFrame(frame);
  }).then(result=>{body.dataset.arrivalIntroResult=result;});
  drawActors();caption.remove();skip.remove();body.classList.remove('arrival-intro-active');body.dataset.arrivalIntro='complete';
 }else{body.dataset.arrivalIntro='skipped-continue';startLift();}
 release();ready=true;applySettings();camera.resume();wasLocked=document.pointerLockElement===canvas;engine.em.command('hive_arrival_look '+(wasLocked?'1':'0'));ambientFrame=requestAnimationFrame(animateAmbient);updateHUD();focusCapture();$('status').textContent='Атриум VII · E — действие · I — журнал · Esc — пауза';
 document.addEventListener('pointerlockchange',()=>{
  const locked=document.pointerLockElement===canvas;
  engine.em.command('hive_arrival_look '+(locked&&!menuVisible()?'1':'0'));
  if(wasLocked&&!locked&&!menuVisible())pauseShow();
  wasLocked=locked;updateHUD();
 });
 document.addEventListener('visibilitychange',()=>{if(document.hidden){release();chapter.save();}});
 function onEngineLine(line){
  if(line.includes('HIVE_NATIVE_POSE')||line.includes('HIVE_NATIVE_TRACE')){chapter.observeEngineLine(line);const p=chapter.motion.current();if(p){audio?.arrivalState?.(p,state?.flags);updateJournalPose(p);}updateHUD();}
  if(line.includes('HIVE_ARRIVAL_GATE_NATIVE')){
   body.dataset.arrivalGateNative='true';if(!gateAcknowledged&&!gateRestored)audio?.notify?.('gate');gateAcknowledged=true;
   if(state?.flags.workerAdmitted&&!workerRestored&&workerDepartureAt===null)workerDepartureAt=performance.now();
  }
 }
 const activeBindings=normalizeStoryBindings(settings?.bindings);
 function handleKey(event){
  if(!ready)return false;
  const code=canonicalStoryCode(event.code,activeBindings),inside=event.target instanceof HTMLElement&&panel.contains(event.target),control=inside&&event.target.closest('button,input,select,a,textarea');
  if(event.type!=='keydown'||event.repeat)return false;
  if(code==='Escape'){if(menuVisible())dismiss();else pauseShow();return true;}
  if(menuVisible()){
   if(code==='Tab')return cycleMenuFocus(panel,event.shiftKey);
   if(inventory&&event.target?.getAttribute?.('role')==='tab'&&journalMap?.navigate(code))return true;
   if(inventory&&(code==='KeyI'||code==='KeyJ')){dismiss();return true;}
   // Native defaults on a focused UI control remain available, including
   // checkbox Space/Enter and arrows on settings; SDL is blocked by loader.
   if(control)return false;
   return [...MOVE_KEYS,'KeyE','KeyP','KeyI','KeyJ'].includes(code);
  }
  if(code==='KeyI'||code==='KeyJ'){inventoryShow();return true;}
  if(code==='KeyV'){camera.toggle();return true;}
  if(document.pointerLockElement!==canvas){
   if(event.target===capture&&['Enter','Space'].includes(code))return false;
   return [...MOVE_KEYS,'KeyE','KeyP'].includes(code);
  }
  if(code==='KeyP'){if(state?.flags.permit)engine.em.command('hive_arrival_permit 1');return true;}
  if(code==='KeyE'){
   const r=chapter.requestInteraction();if(r){engine.em.command('hive_native_trace '+[r.token,...r.coordinates.map(fmt)].join(' '));return true;}
  }
  return false;
 }
 return {onEngineLine,handleKey,chapter,dispose(){cancelAnimationFrame(ambientFrame);}};
}
