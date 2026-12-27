import {canonicalStoryCode,normalizeStoryBindings,storyBindingLegend,keyLabel} from './story-bindings.mjs';
import {MOVE_KEYS,RELEASE_NATIVE_MOVEMENT} from './native-movement-profile.mjs';
import {nativeStorySettings} from './native-story-settings.mjs';
import {NativeHiveChapter} from './hive-native-chapter.mjs';
import {actorRoster} from './zone-contract.mjs';
import {actorAnimation} from './arrival-ambient.mjs';
import {chapterActor} from './hive-chapter-ambient.mjs';
import {MaraMotion,verifyMara,MARA_ANCHOR} from './tithe-mara-motion.mjs';
import {ClerkMotion,verifyClerk,CLERK_ANCHOR} from './tithe-clerk-motion.mjs';
import {WorkerMotion,verifyWorker} from './tithe-worker-motion.mjs';
import {WatchmanMotion,verifyWatchman} from './tithe-watchman-motion.mjs';
import {TitheLivingScene,titheLivingDialogue,titheRevisitTargets,titheConversationSide} from './tithe-living-scene.mjs';
import {SariMotion,verifySari,SARI_NATIVE_YAW_OFFSET,SARI_ANCHOR} from './tithe-sari-motion.mjs';
import {createTitheJournalMap} from './tithe-journal-map.mjs';
import {personaSnapshot} from './rpg-persona.mjs';
import {TITHE_ACTIONS,titheAvailable} from './tithe-shift-domain.mjs';
import {requiresFreightProof} from './tithe-freight-proof.mjs';
import {createFreightObjectUI} from './tithe-freight-ui.mjs';
import {createNativeTitheDomain} from './tithe-native-visuals.mjs';
import {SHIFT_R7_URL} from './tithe-shift-launch.mjs';
import {r34CreateLateLink,R34_HUB_URL} from './shift-campaign-launch.mjs';
import layout from './tithe-layout.json' with {type:'json'};

const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
const fmt=n=>Number(n).toFixed(3);
const lines={
 mara:['Мара · старшая кладовщица','Десятину требуют к концу смены, а ведомость не сходится. Проверь обе партии. Если поставить печать сейчас, недостачу спишут на моих людей.'],
 sari:['Сари · грузчица','Провизия пришла целой. Один мешок записали дважды. Если доложить прямо, спишут всё на нас.'],
 'cargo-west':['Партия A-17 · провизия','Проверьте маркировку, пломбу и контрольное показание весов.'],
 'cargo-east':['Партия Б-04 · фильтры','Независимая партия. Сопоставьте маркировку и пломбу с накладной.'],
 ledger:['Окно учёта','Ведомость должна соответствовать проверенным физическим партиям, а не количеству её строк.'],
 'freight-lift':['Грузовой подъёмник','Наряд завершён. Подтвердите уход после осмотра итоговой ведомости.']
};
const outcome={
 report:'Партия A-17 оставлена под официальным учётом до проверки.',
 redistribute:'Подтверждённая партия A-17 выделена жителям.',
 negotiated:'Дублированная запись исправлена. A-17 под совместным учётом.'
};
export function titheGoal(state,visuals){
 if(state.finished)return 'Десятина закрыта. Дело сохранено. Продолжите к Воксу или откройте личное дело.';
 if(state.decision){
  if(!visuals.outcomeReady(state))return 'Ведомость подписана. Ожидается подтверждение физических отметок склада.';
  if(!state.used['tithe-observe-allocation']&&!state.used['tithe-observe-stock'])return 'Осмотрите итоговую ведомость и отметку на партии A-17 в западном отсеке.';
  if(!state.used['tithe-observe-allocation'])return 'Осмотрите принятую отметку у окна учёта.';
  if(!state.used['tithe-observe-stock'])return 'Осмотрите итоговое назначение A-17 в западном отсеке.';
  return 'Пройдите к грузовому подъёмнику.';
 }
 if(!state.used['tithe-open'])return 'Получите накладную у Мары в западном отсеке.';
 if(!state.used['tithe-inspect-west']||!state.used['tithe-inspect-east'])return 'Осмотрите обе партии: A-17 на западе, Б-04 на востоке.';
 if(titheAvailable(state).some(a=>a.decision))return 'Предъявите проверенные сведения у окна учёта. Дополнительные источники расширяют выбор.';
 return 'Сверьте ведомость, проверьте весы A-17 и расспросите Сари. Выберите независимые источники.';
}
async function loadRoster(engine){
 const roster=actorRoster(layout),models=new Map(),fs=engine.em.FS,dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 const manifest=await fetch('/xash/avatars/manifest.json').then(r=>{if(!r.ok)throw Error('Нет моделей жителей склада');return r.json();});
 for(const style of new Set(roster.map(a=>a[0]))){
  const item=manifest.find(m=>m.style===style&&/^[a-f0-9]{20}$/.test(m.hash)&&m.file==='a_'+m.hash+'.mdl');if(!item)throw Error('Нет проверенной модели '+style);
  const bytes=new Uint8Array(await fetch('/xash/avatars/'+item.file).then(r=>{if(!r.ok)throw Error('Модель отсутствует');return r.arrayBuffer();})),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join(''),d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  if((item.bytes!==undefined&&bytes.length!==item.bytes)||bytes.length<244||bytes.length>2**21||String.fromCharCode(...bytes.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes.length||hash!==item.sha)throw Error('Модель жителя не прошла проверку');
  fs.writeFile(dir+'/'+item.file,bytes);models.set(style,'a_'+item.hash);
 }
 const base='/xash/worlds/hive/tithe/cast/',entries=await fetch(base+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет проверенного состава Десятины');return r.json();});if(!Array.isArray(entries)||entries.length!==5||new Set(entries.map(e=>e.id)).size!==5)throw Error('Неверный проверенный состав Десятины');
 const loaded={};for(const [id,verify] of [['mara',verifyMara],['clerk',verifyClerk],['shift-worker',verifyWorker],['watchman',verifyWatchman],['sari',verifySari]]){const item=entries.find(e=>e.id===id);if(!item||!/^a_[a-f0-9]{20}\.mdl$/.test(item.file))throw Error('Неверный файл персонажа '+id);const bytes=new Uint8Array(await fetch(base+item.file).then(r=>{if(!r.ok)throw Error('Нет модели '+id);return r.arrayBuffer();})),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');const policy=verify(item,bytes,hash);fs.writeFile(dir+'/'+item.file,bytes);loaded[id]={model:'a_'+item.hash,policy};}
 return {roster,models,maraModel:loaded.mara.model,maraPolicy:loaded.mara.policy,clerkModel:loaded.clerk.model,clerkPolicy:loaded.clerk.policy,workerModel:loaded['shift-worker'].model,workerPolicy:loaded['shift-worker'].policy,watchmanModel:loaded.watchman.model,watchmanPolicy:loaded.watchman.policy,sariModel:loaded.sari.model,sariPolicy:loaded.sari.policy};
}
export async function createTitheShiftRuntime(engine,canvas,save,storage,{visuals,onLoaded=()=>{}}){
 if(!visuals)throw Error('Весы/ведомость не загружены');
 const domain=createNativeTitheDomain(visuals),body=document.body,command=c=>engine.em.command(c),prefs=nativeStorySettings(engine),bindings=normalizeStoryBindings(prefs.settings.bindings);
 const {roster,models,maraModel,maraPolicy,clerkModel,clerkPolicy,workerModel,workerPolicy,watchmanModel,watchmanPolicy,sariModel,sariPolicy}=await loadRoster(engine),query=new URLSearchParams(location.search),probe=query.get('debug')==='1'&&query.get('mara-probe')==='1',fixture=probe&&query.get('mara-gait')==='1',clerkProbe=query.get('debug')==='1'&&query.get('clerk-probe')==='1',clerkFixture=clerkProbe&&query.get('clerk-gait')==='1',workerProbe=query.get('debug')==='1'&&query.get('worker-probe')==='1',workerFixture=workerProbe&&query.get('worker-gait')==='1',watchmanProbe=query.get('debug')==='1'&&query.get('watchman-probe')==='1',watchmanFixture=watchmanProbe&&query.get('watchman-gait')==='1',sariProbe=query.get('debug')==='1'&&query.get('sari-probe')==='1';if([fixture,clerkFixture,workerFixture,watchmanFixture].filter(Boolean).length>1)throw Error('Доступен один отладочный маршрут');const mara=new MaraMotion(maraPolicy,{fixture}),clerk=new ClerkMotion(clerkPolicy,{fixtureLane:clerkFixture?[5.4,-11]:null}),worker=new WorkerMotion(workerPolicy,{fixture:workerFixture}),watchman=new WatchmanMotion(watchmanPolicy,{fixture:watchmanFixture}),sari=new SariMotion(sariPolicy);if(probe||clerkProbe||workerProbe||watchmanProbe||sariProbe)command('hive_npc_probe 1');
 const living=new TitheLivingScene();
 let chapter,modal=false,journal=false,pause=false,ready=false,object=null,focusSkill=null,wasLocked=false,mapDeck=null;
 const hud=el('aside','arrival-hud'),zone=el('div','arrival-zone','ДЕСЯТИНА'),goal=el('div','arrival-goal'),saveText=el('small','arrival-save');
 hud.append(zone,goal,saveText);
 const reticle=el('span','fps-reticle'),prompt=el('span','fps-use'),capture=el('button','fps-capture','Вернуться к управлению · клик');capture.type='button';
 const dialog=el('dialog','shift-action-dialog tithe-action-dialog'),title=el('h2','arrival-dialog-title'),text=el('p','arrival-dialog-text'),choices=el('div','arrival-choices'),feedback=el('p','shift-evidence-status'),close=el('button','arrival-close','Закрыть');close.type='button';feedback.setAttribute('role','status');
 title.id='tithe-conversation-title';text.id='tithe-conversation-text';dialog.setAttribute('aria-label','Взаимодействие в складе');dialog.append(title,text,choices,feedback,close);const conversationBody=el('div','tithe-conversation-scroll');
 body.classList.add('arrival-story','tithe-story');body.append(hud,reticle,prompt,capture,dialog);
 const release=()=>{command('hive_arrival_look 0');for(const c of RELEASE_NATIVE_MOVEMENT)command(c);if(document.pointerLockElement)document.exitPointerLock();};
 if(!['forward','back','left','right','jump','crouch','slow'].some(k=>bindings[k]==='KeyE'))command('unbind e');
 const button=(label,fn)=>{const b=el('button','arrival-option',label);b.type='button';b.onclick=fn;choices.append(b);return b;};
 function update(){
  if(!chapter)return;const s=chapter.state,locked=document.pointerLockElement===canvas,visible=ready&&!modal&&!journal&&!pause;
  capture.hidden=!visible||locked;reticle.hidden=!visible||!locked;
  const target=visible&&locked?chapter.candidate():null;prompt.hidden=!target;prompt.textContent=target?keyLabel(bindings.interact)+' · '+target.description:'';
  goal.textContent=titheGoal(s,visuals);saveText.textContent=s.progress.credits+' кр. · '+s.progress.xp+' ОП · '+keyLabel(bindings.journal)+' — дело';syncConversationHud();
  body.dataset.titheTarget=target?.id??'';body.dataset.titheHistory=String(chapter.save.history.length);body.dataset.titheDecision=s.decision??'';body.dataset.titheFinished=String(s.finished);
 }
 const speakerAnchors={mara:MARA_ANCHOR,sari:SARI_ANCHOR,ledger:CLERK_ANCHOR};
 function clearConversation(){dialog.classList.remove('tithe-conversation-open');delete dialog.dataset.titheConversationSide;dialog.style.removeProperty('--tithe-conversation-hud-bottom');dialog.removeAttribute('aria-labelledby');dialog.removeAttribute('aria-describedby');if(conversationBody.parentNode===dialog){for(const node of [text,choices,feedback])dialog.insertBefore(node,close);conversationBody.remove();}}
 function syncConversationHud(){if(dialog.classList.contains('tithe-conversation-open')&&dialog.dataset.titheConversationSide==='left'){const bound=Math.ceil(hud.getBoundingClientRect().bottom+10)+'px';if(dialog.style.getPropertyValue('--tithe-conversation-hud-bottom')!==bound)dialog.style.setProperty('--tithe-conversation-hud-bottom',bound);}}
 function setConversation(target){clearConversation();const anchor=speakerAnchors[target];if(!anchor)return;dialog.classList.add('tithe-conversation-open');dialog.dataset.titheConversationSide=titheConversationSide(chapter.motion.current(),anchor);dialog.setAttribute('aria-labelledby',title.id);dialog.setAttribute('aria-describedby',text.id);dialog.insertBefore(conversationBody,close);conversationBody.append(text,choices,feedback);syncConversationHud();}
 function show(t,p){release();title.textContent=t;text.textContent=p;choices.replaceChildren();feedback.textContent='';if(!dialog.open)dialog.showModal();update();}
 function dismiss(){if(modal){chapter.close();return;}journal=pause=false;chapter.pause(false);dialog.classList.remove('shift-journal-open');dialog.close();update();}
 close.onclick=dismiss;dialog.addEventListener('cancel',e=>{e.preventDefault();dismiss();});
 function renderJournal(skill=null){
  const s=chapter.state,p=s.progress,section=el('section','shift-evidence-journal'),records=el('div','shift-evidence-records');
  records.append(el('article','shift-evidence-record','Предыдущая смена: '+(s.upstream==='witness'?'дело Иво подтверждено':'личный допуск')));
  for(const a of TITHE_ACTIONS.filter(a=>s.used[a.id]))records.append(el('article','shift-evidence-record','✓ '+a.label));
  section.append(records,el('p','shift-evidence-status',s.decision&&visuals.outcomeReady(s)?outcome[s.decision]:'Сведения складываются из фактически принятых действий.'));
  const map=el('section','shift-map-panel');map.append(el('h3','','Схема склада'),createTitheJournalMap(layout,chapter.motion.current(),s,chapter.targets(),{selectedDeck:mapDeck,onDeck:id=>{mapDeck=id;}}));section.append(map);choices.replaceChildren(section,el('p','shift-evidence-status','Кредиты: '+p.credits+' · ОП: '+p.xp+' · ведомство '+p.reputation.authority+' / жители '+p.reputation.residents));
  const training=el('section','shift-persona-section');
  if(s.persona){const profile=personaSnapshot(s.persona,p.xp);training.append(el('h3','',profile.originName+' · очки навыков: '+profile.points));for(const sk of profile.skills){const row=el('div','shift-skill-row'),b=el('button','arrival-option',sk.label+' '+sk.level+'/3'+(!s.finished&&sk.canTrain?' · развить':''));b.type='button';b.dataset.titheTrain=sk.id;b.disabled=s.finished||!sk.canTrain;b.onclick=()=>{focusSkill=sk.id;if(!chapter.train(sk.id))focusSkill=null;};row.append(b,el('small','shift-map-note',sk.description));if(skill===sk.id)row.append(el('p','shift-training-confirmed','Навык развит: '+sk.label+' '+sk.level+'/3. Осталось очков: '+profile.points));training.append(row);}}
  else training.append(el('h3','','Без специализации'),el('p','shift-map-note','Все базовые пути доступны. Дополнительные навыки требуют выбранной предыстории.'));
  choices.append(training);if(skill){const row=training.querySelector('[data-tithe-train="'+skill+'"]')?.closest('.shift-skill-row');if(row){row.tabIndex=-1;row.focus({preventScroll:true});row.scrollIntoView({block:'center',behavior:'instant'});}}
 }
 function openJournal(){if(modal||journal||pause)return;clearConversation();journal=true;mapDeck=null;chapter.pause(true);dialog.classList.add('shift-journal-open');show('Личное дело','Принятые записи и подтверждённые предметные действия.');renderJournal();title.tabIndex=-1;title.focus({preventScroll:true});dialog.scrollTop=0;}
 function showFinished(){pause=true;chapter.pause(true);show('Десятина закрыта',outcome[chapter.state.decision]+' Решение и полученная награда сохранены в личном деле.');choices.append(r34CreateLateLink(storage,{expectedTitheRaw:JSON.stringify(chapter.save)}));button('Личное дело',()=>location.assign(R34_HUB_URL));button('Вернуться к Смене VII',()=>location.assign(SHIFT_R7_URL));close.focus({preventScroll:true});}
 function openPause(){if(modal||journal||pause)return;if(chapter.state.finished){showFinished();return;}clearConversation();pause=true;chapter.pause(true);show('Пауза',storyBindingLegend(bindings));choices.append(prefs.panel(),prefs.fullscreen());button('Вернуться к Смене VII',()=>location.assign(SHIFT_R7_URL));close.focus({preventScroll:true});}
 chapter=new NativeHiveChapter(layout,save,{storage,domain,presentation:titheRevisitTargets,emit(packet){
  if(packet.type==='chapter-modal'){
   modal=Boolean(packet.target);if(modal){living.open(packet.target);setConversation(packet.target);const [h,p]=lines[packet.target]??[packet.target,''],spoken=titheLivingDialogue(packet.target,chapter.state,visuals.outcomeReady(chapter.state));show(spoken?.title??h,spoken?.text??p);dialog.scrollTop=0;conversationBody.scrollTop=0;if(packet.presentation){feedback.textContent='Разговор не меняет записи дела.';}
    for(const action of packet.options){const b=button(action.label,()=>{if(requiresFreightProof(action.id)){clearConversation();object?.close();object=createFreightObjectUI(action.id,chapter.state,visuals,proof=>chapter.answer(action.id,proof));choices.replaceChildren(object.element);(object.element.querySelector('[data-tithe-verb]')??object.element.querySelector('button'))?.focus();}else chapter.answer(action.id);});b.dataset.titheAction=action.id;}
    (choices.querySelector('button')??close).focus();
   }else{living.close();clearConversation();object?.close();object=null;if(dialog.open)dialog.close();update();}
  }else if(packet.type==='chapter-state'){
   visuals.sync(packet.state);if(packet.state.finished)showFinished();update();
  }else if(packet.type==='chapter-training'){if(journal)renderJournal(focusSkill);focusSkill=null;}
  else if(packet.type==='chapter-error')feedback.textContent=packet.message;
 }});
 capture.onclick=()=>{if(ready&&!modal&&!journal&&!pause){canvas.focus();canvas.requestPointerLock()?.catch?.(()=>{capture.textContent='Нажмите снова для обзора';});}};
 document.addEventListener('pointerlockchange',()=>{const locked=document.pointerLockElement===canvas;if(locked&&(modal||journal||pause)){document.exitPointerLock();return;}command('hive_arrival_look '+(locked&&!modal&&!journal&&!pause?'1':'0'));if(!locked)for(const c of RELEASE_NATIVE_MOVEMENT)command(c);if(wasLocked&&!locked&&!modal&&!journal&&!pause)openPause();wasLocked=locked;update();});
 document.addEventListener('visibilitychange',()=>{if(document.hidden)release();});
 const start=performance.now(),clocks=new Map();let last=-Infinity;
 function frame(now){if(!document.hidden){if(now-last>=125){const dt=Number.isFinite(last)?(now-last)/1000:0;last=now;command('hive_begin');for(const [slot,[style,x,y,z,yaw,id]] of roster.entries()){const options={talking:chapter.modal?.target===id,player:chapter.motion.current(),paused:journal||pause};let a=id==='mara'?mara.tick(dt,options):id==='clerk'?clerk.tick(dt,{...options,talking:chapter.modal?.target==='ledger'}):id==='shift-worker'?worker.tick(dt,options):id==='watchman'?watchman.tick(dt,options):id==='sari'?sari.tick(dt,options):chapterActor('tithe',id,[x,y,z,yaw],(now-start)/1000,options);if(id==='mara'||id==='clerk'||id==='sari'){a=living.apply(id,{...a,gestureDuration:({mara:maraPolicy,clerk:clerkPolicy,sari:sariPolicy})[id].durations[3]},dt,options);}const clock=actorAnimation(id,a,now/1000,clocks.get(id));if(id==='mara'||id==='clerk'||id==='shift-worker'||id==='watchman'||id==='sari'){if(a.speechPhase!=null){clock.phase=a.speechPhase;clock.rate=0;}else if(a.turnPhase!=null){clock.phase=Math.min(.999,a.turnPhase);clock.rate=0;}else if(a.walkPhase!=null){clock.phase=a.walkPhase;clock.rate=0;}if(id==='mara'&&probe)body.dataset.maraPose=JSON.stringify({...a,phase:clock.phase,rate:clock.rate,fixture});if(id==='clerk'&&clerkProbe)body.dataset.clerkPose=JSON.stringify({...a,phase:clock.phase,rate:clock.rate,fixture:clerkFixture});if(id==='shift-worker'&&workerProbe)body.dataset.workerPose=JSON.stringify({...a,phase:clock.phase,rate:clock.rate,fixture:workerFixture});if(id==='watchman'&&watchmanProbe)body.dataset.watchmanPose=JSON.stringify({...a,phase:clock.phase,rate:clock.rate,fixture:watchmanFixture});if(id==='sari'&&sariProbe)body.dataset.sariPose=JSON.stringify({...a,phase:clock.phase,rate:clock.rate,fixture:false});}clocks.set(id,clock);command('hive_actor '+[slot,id==='mara'?maraModel:id==='clerk'?clerkModel:id==='shift-worker'?workerModel:id==='watchman'?watchmanModel:id==='sari'?sariModel:models.get(style),fmt(a.x*36),fmt(-a.z*36),fmt(a.y*36),fmt(a.yaw*180/Math.PI-(id==='sari'?SARI_NATIVE_YAW_OFFSET:id==='mara'||id==='clerk'||id==='shift-worker'||id==='watchman'?270:180)),a.sequence,fmt(clock.phase),fmt(clock.rate)].join(' '));}command('hive_native_commit');body.dataset.titheActors=String(roster.length);update();}}requestAnimationFrame(frame);}
 visuals.sync(chapter.state);release();ready=true;prefs.camera.resume();body.dataset.titheReady='true';update();requestAnimationFrame(frame);onLoaded();if(chapter.state.finished)showFinished();
 return {onEngineLine(line){if(sariProbe){for(const [slot,key] of [[0,'sariMaraNative'],[1,'sariNative'],[2,'sariClerkNative'],[3,'sariWorkerNative'],[4,'sariWatchmanNative']]){const k=new RegExp('HIVE_NPC_RENDER '+slot+' ([^\\n]+)').exec(line);if(k)body.dataset[key]=k[1].trim();}}if(probe){const m=/HIVE_NPC_RENDER 0 ([^\n]+)/.exec(line);if(m)body.dataset.maraNative=m[1].trim();}if(clerkProbe){const m=/HIVE_NPC_RENDER 2 ([^\n]+)/.exec(line);if(m)body.dataset.clerkNative=m[1].trim();const maraNative=/HIVE_NPC_RENDER 0 ([^\n]+)/.exec(line);if(maraNative)body.dataset.clerkFixtureMaraNative=maraNative[1].trim();}if(workerProbe){const w=/HIVE_NPC_RENDER 3 ([^\n]+)/.exec(line);if(w)body.dataset.workerNative=w[1].trim();const m=/HIVE_NPC_RENDER 0 ([^\n]+)/.exec(line);if(m)body.dataset.workerMaraNative=m[1].trim();const c=/HIVE_NPC_RENDER 2 ([^\n]+)/.exec(line);if(c)body.dataset.workerClerkNative=c[1].trim();}if(watchmanProbe){const w=/HIVE_NPC_RENDER 4 ([^\n]+)/.exec(line);if(w)body.dataset.watchmanNative=w[1].trim();const m=/HIVE_NPC_RENDER 0 ([^\n]+)/.exec(line);if(m)body.dataset.watchmanMaraNative=m[1].trim();const c=/HIVE_NPC_RENDER 2 ([^\n]+)/.exec(line);if(c)body.dataset.watchmanClerkNative=c[1].trim();const k=/HIVE_NPC_RENDER 3 ([^\n]+)/.exec(line);if(k)body.dataset.watchmanWorkerNative=k[1].trim();}if(chapter.observe(line))update();},handleKey(e){if(!ready||e.type!=='keydown'||e.repeat)return false;if((modal||journal||pause)&&e.target?.closest?.('button,input,select,textarea,summary,a')&&['Space','Enter','Tab','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.code))return false;const code=canonicalStoryCode(e.code,bindings),keys=[...MOVE_KEYS,'KeyE'];if(code==='Escape'){if(modal||journal||pause)dismiss();else openPause();return true;}if(modal||journal||pause){if(code==='KeyI'&&journal){dismiss();return true;}return keys.includes(code);}if(code==='KeyI'||code==='KeyJ'){openJournal();return true;}if(code==='KeyV'){prefs.camera.toggle();return true;}if(document.pointerLockElement!==canvas)return keys.includes(code)&&!(e.target===capture&&code==='Space');if(code==='KeyE'){if(fixture||clerkFixture||workerFixture||watchmanFixture)return true;const req=chapter.request();if(req)command('hive_native_trace '+[req.token,...req.coordinates.map(fmt)].join(' '));return true;}return false;}};
}
