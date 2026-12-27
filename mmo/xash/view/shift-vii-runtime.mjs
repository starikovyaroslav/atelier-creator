import {canonicalStoryCode,normalizeStoryBindings,storyBindingLegend,keyLabel} from './story-bindings.mjs';
// Shift VII onboarding: a real native trace opens one grounded conversation
// or inspection. Only fully implemented verbs are exposed during R1.04/05.
import {createShiftAudio} from './shift-audio.mjs';
import {readSettings} from './campaign-settings.mjs';
import {SHIFT_SIDE_SCENES} from './shift-side-scenes.mjs';
import {ShiftSpeechPresentation,shiftServiceLightingAt} from './shift-r15-performance.mjs';
import {weighHallLight} from './shift-weigh-hall.mjs';
import {setShiftServiceLighting,setShiftQueueLighting,shiftQueueLightingAt} from './hive-chapter-lights.mjs';
import {shiftAreaAt} from './shift-map.mjs';
import {shiftGoal} from './shift-ui.mjs';
import {createShiftScene} from './shift-scene-director.mjs';
import {dialoguePlan,createDialogueFocus} from './shift-dialogue-director.mjs';
import {shiftConversationSide} from './shift-r14-layout.mjs';
import {shiftJournalScrollKey,shiftModalFocusNext} from './shift-journal-layout.mjs';
import {NativeInteraction} from './native-interaction.mjs';
import {QuickTalk} from './shift-quick-talk.mjs';
import {collectShiftObservation,memoryReaction} from './shift-actor-memory.mjs';
import {ShiftNpcBrain,SHIFT_ART_NPCS} from './shift-npc-brain.mjs';
import {nativeStorySettings} from './native-story-settings.mjs';
import {personaSnapshot} from './rpg-persona.mjs';
import {SHIFT_INTRO_DURATION,shiftIntroSample} from './shift-vii-intro.mjs';
import {loadShiftPanel,loadShiftRation,createPanelUI} from './shift-panel-runtime.mjs';
import {evidenceUI} from './shift-evidence-ui.mjs';
import {requiresObjectProof} from './shift-object-contract.mjs';
import {createObjectUI} from './shift-object-ui.mjs';
import {NativeHiveChapter} from './hive-native-chapter.mjs';
import {readShift,newShiftSave,writeShift} from './shift-vii-domain.mjs';
import {createShiftPlayableDomain} from './shift-playable-domain.mjs';
import {MOVE_KEYS,RELEASE_NATIVE_MOVEMENT} from './native-movement-profile.mjs';
import layout from './shift-vii-layout.json' with {type:'json'};

const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
const fmt=n=>Number(n).toFixed(3);
const lines={
 clerk:['Регистратор','Временный наряд даёт право сверить запись, а не пройти ворота. Выберите, откуда начать: очередь, служебная панель или публичный реестр.'],
 'queue-witness':['Свидетель','Я был рядом. Вот моя независимая копия. Сопоставьте её с записью Иво.'],
 worker:['Иво','Я пришёл до сигнала, но мой номер не отразился в ведомости. Копия наряда осталась у меня.'],
 engineer:['Рем','Смотрите на сигнальный узел. Сначала допуск к панели, затем проверка независимой отметки.'],
 'service-panel':['Сигнальный узел','Проверьте независимую отметку счётчика по линии своей смены.'],
 'public-registry':['Реестр смены','Сравните номер, печать и след последующей правки.'], 'public-archive':['Публичный архив','Найдите независимую архивную запись.'],
 ration:['Окно пайка','Наряд принят. Получите паёк согласно решению регистратора.'],exit:['Выход из сектора','Смена закрыта. Ваше решение сохранится.'],
 'public-regulation':['Регламент смены','Пайковая ведомость принимается только с действительной печатью и независимой отметкой счётчика. Публичная копия хранится в архиве.']
};
export async function createShiftRuntime(engine,canvas,{storage=localStorage,slot=null,presenter=null,origin=null,npc=false,npcProbe=false,art=false,cinematic=false,fresh=false,presentation=false,r14Service=false,weighHall=false}={}){
 const activeDomain=createShiftPlayableDomain();
 const body=document.body,command=c=>engine.em.command(c),saved=fresh?{status:'empty'}:readShift(storage);
 if(saved.status==='invalid')throw Error('Не удалось прочитать изолированное сохранение Смены VII.');
 const soundSettings=readSettings(),sound=createShiftAudio(soundSettings),panel=await loadShiftPanel(engine),prefs=nativeStorySettings(engine,{soundAvailable:presentation?sound.available:null,onApply:s=>{Object.assign(soundSettings,s);sound.apply();if(art)engine.em.command('hive_shift_fx '+(s.atriumEffects?'1':'0'));}}),brain=npc&&presenter?new ShiftNpcBrain(presenter.artCast?SHIFT_ART_NPCS:undefined,{turnPolicies:presenter.turnPolicies,durations:presenter.durations}):null;const activeBindings=normalizeStoryBindings(prefs.settings.bindings);let frozenNpc=null,frozenAt=0,dialogueFocus=null;const visitedAreas=new Set();const nativeNpc={},quickTalk=brain?new QuickTalk({durationByRole:presenter.artCast?{'queue-resident':12000}:{}}):null,quickTrace=brain?new NativeInteraction(layout.bounds):null;if(quickTrace)quickTrace.seq=50000000;
 const rationIndicator=brain?await loadShiftRation(engine):null;
 const speechPresentation=new ShiftSpeechPresentation(),serviceZone=layout.zones.find(z=>z.id==='service-gallery');let hallLight=false,serviceLighting=false,queueLighting=false,journalFocusSkill=null,chapter,object=null,modal=false,journalOpen=false,pauseOpen=false,wasLocked=false,ready=true,gateRequested=false,gateNative=false,scene=null,rationPresented=!!saved.state?.used.ration;
 const hud=el('aside','arrival-hud'),zone=el('div','arrival-zone','СМЕНА VII'),goal=el('div','arrival-goal'),journal=el('small','arrival-save','');
 hud.append(zone,goal,journal);
 const reticle=el('span','fps-reticle'),prompt=el('span','fps-use'),capture=el('button','fps-capture','Кликните для управления');
 capture.type='button';
 const dialog=el('dialog','shift-action-dialog shift-r14-dialog'),title=el('h2','arrival-dialog-title'),text=el('p','arrival-dialog-text'),choices=el('div','arrival-choices'),close=el('button','arrival-close','Закрыть');
 title.id='shift-r14-dialog-title';text.id='shift-r14-dialog-text';dialog.setAttribute('aria-label','Взаимодействие');close.type='button';const journalProgress=el('p','shift-journal-progress');journalProgress.hidden=true;dialog.append(title,text,choices,journalProgress,close);const interactionScroll=el('div','shift-r14-scroll');
 body.classList.add('arrival-story');body.append(hud,reticle,prompt,capture,dialog);const quickToast=el('div','shift-quick-toast');quickToast.hidden=true;quickToast.setAttribute('aria-live','polite');body.append(quickToast);
 const sceneOverlay=el('dialog','shift-consequence-overlay'),sceneCaption=el('p','arrival-intro-caption'),sceneSkip=el('button','arrival-skip','Пропустить сцену');
 sceneOverlay.setAttribute('aria-label','Последствие решения');sceneSkip.type='button';sceneSkip.dataset.shiftSceneSkip='true';sceneOverlay.append(sceneCaption,sceneSkip);body.append(sceneOverlay);
 const release=()=>{command('hive_arrival_look 0');for(const c of RELEASE_NATIVE_MOVEMENT)command(c);if(document.pointerLockElement)document.exitPointerLock();};
 if(!['forward','back','left','right','jump','crouch','slow'].some(k=>activeBindings[k]==='KeyE'))command('unbind e');
 function finishScene(mode='complete'){
  if(!scene)return;const id=scene.plan.id;scene=null;modal=false;chapter.pause(false);
  if(sceneOverlay.open)sceneOverlay.close();body.classList.remove('shift-consequence-active');prefs.camera.resume();body.dataset.shiftSceneState=mode;body.dataset.shiftSceneId=id;update();
 }
 function startConsequence(kind){
  if(!cinematic||!brain||scene||document.hidden)return;
  const plan=createShiftScene(kind,chapter.state,{gateNative});if(!plan)return;
  body.dataset.shiftSceneId=plan.id;body.dataset.shiftSceneState='playing';
  if(prefs.settings.reduceMotion){body.dataset.shiftSceneState='reduced';return;}
  releaseNpc();quickTalk?.cancel();quickTrace?.cancel();quickToast.hidden=true;
  scene={plan,start:performance.now(),index:-1};body.classList.add('shift-consequence-active');body.dataset.shiftDialogueFocus='false';modal=true;chapter.pause(true);prefs.camera.suspend();release();
  sceneCaption.textContent=plan.sample(0,brain.snapshot()).caption;sceneOverlay.showModal();sceneSkip.focus({preventScroll:true});update();
 }
 sceneSkip.onclick=()=>finishScene('skipped');sceneOverlay.addEventListener('cancel',e=>{e.preventDefault();finishScene('skipped');});
 function commitAnswer(id,proof){const anchor=chapter.modal?.anchor,observation=brain&&chapter.modal?collectShiftObservation(chapter.modal.target,anchor,brain.snapshot(),gateNative):undefined;const allocationChoice=['share-personal-ration','keep-personal-ration'].includes(id),copyChoice=['return-witness-copy','retain-witness-copy'].includes(id);if(copyChoice&&(!observation?.gateOpen||!observation.witnesses.some(w=>w.id==='queue-witness'))){text.textContent='Свидетель должен быть рядом. Закройте разговор и обратитесь к нему ещё раз.';return false;}if(allocationChoice&&(!observation?.gateOpen||!observation.witnesses.some(w=>w.id==='worker'))){text.textContent='Иво должен быть рядом. Закройте разговор и обратитесь к нему ещё раз.';return false;}const done=chapter.answer(id,proof,observation??undefined);if(done&&brain&&(allocationChoice||copyChoice)){const role=copyChoice?'queue-witness':'worker';speechPresentation.reset(role);const speech=copyChoice?quickTalk.startWitnessCopyReply(chapter.state.memory,performance.now()):quickTalk.startRationReply(chapter.state.memory,performance.now());if(speech){frozenNpc=role;frozenAt=performance.now();brain.freeze(role,true,anchor);quickToast.textContent=speech.line;quickToast.hidden=false;}}return done;}
 function quickTargets(){return brain?brain.snapshot().filter(a=>!(presenter.artCast&&a.id==='queue-resident'&&a.node==='bench-seat'&&['sit-down','rest','rise'].includes(a.state))).map(a=>({id:a.id,x:a.x,y:a.y,z:a.z,eye:1.35,range:2.8})):[];}
 function update(){
  const locked=document.pointerLockElement===canvas,visible=ready&&!modal;
  reticle.hidden=!visible||!locked;capture.hidden=!visible||locked;
  const target=visible&&locked?chapter.candidate():null,q=visible&&locked&&quickTrace?quickTrace.candidate(quickTargets()):null;prompt.hidden=!target&&!q;prompt.textContent=[target?keyLabel(activeBindings.interact)+' · '+target.description:'',q?keyLabel(activeBindings.talk)+' · обратиться':''].filter(Boolean).join('  /  ');body.dataset.shiftTarget=target?.id??'';body.dataset.shiftQuickTarget=q?.id??'';
  const state=chapter.state;const position=chapter.motion.current(performance.now());const area=shiftAreaAt(position);if(area)visitedAreas.add(area);// Light only follows confirmed finite native position. A null sample is an
  // expired/unstable interaction trace, not a physical exit; preserve last
  // known presentation membership until a new valid pose confirms change.
  // New runtime/map starts with original light state; interaction stays strict.
  if(weighHall&&position)hallLight=weighHallLight(engine,position,hallLight);
  if(r14Service&&position){const active=shiftServiceLightingAt(position,serviceZone);if(active!==serviceLighting){serviceLighting=active;setShiftServiceLighting(engine,active);}const queueActive=shiftQueueLightingAt(position);if(queueActive!==queueLighting){queueLighting=queueActive;setShiftQueueLighting(engine,queueActive);}}
  goal.textContent=shiftGoal(state,activeDomain.options(state),gateNative);
  journal.textContent='Наряд: '+(state.items.entrySlip?'получен':'ожидается')+' · факты '+state.facts.length+' · '+state.progress.credits+' кр. · '+state.progress.xp+' ОП · I — дело';
  if(presentation)journal.textContent=(state.items.entrySlip?'НАРЯД · ПОЛУЧЕН':'НАРЯД · ОЖИДАЕТСЯ')+'   /   '+state.progress.credits+' КР.   ·   '+keyLabel(activeBindings.journal)+' — ДЕЛО';
  syncInteractionHud();body.dataset.shiftEventCount=String(state.eventCount);body.dataset.shiftDecision=state.decision??'';body.dataset.shiftOutcome=state.projection?.ivo??'';
 }
 function clearInteractionLayout(){
  journalProgress.hidden=true;choices.removeAttribute('tabindex');choices.removeAttribute('role');choices.removeAttribute('aria-label');
  dialog.classList.remove('shift-r14-conversation','shift-r14-workbench');delete dialog.dataset.shiftR14Side;dialog.style.removeProperty('--shift-r14-hud-bottom');dialog.removeAttribute('aria-labelledby');dialog.removeAttribute('aria-describedby');
  if(interactionScroll.parentNode===dialog){for(const node of [text,choices])dialog.insertBefore(node,close);interactionScroll.remove();}
 }
 function syncInteractionHud(){
  if(dialog.classList.contains('shift-r14-conversation')&&dialog.dataset.shiftR14Side==='left'){
   const bound=Math.ceil(hud.getBoundingClientRect().bottom+10)+'px';if(dialog.style.getPropertyValue('--shift-r14-hud-bottom')!==bound)dialog.style.setProperty('--shift-r14-hud-bottom',bound);
  }
 }
 function layoutInteraction(kind,actor=null){
  clearInteractionLayout();dialog.classList.add(kind==='conversation'?'shift-r14-conversation':'shift-r14-workbench');
  dialog.dataset.shiftR14Side=kind==='conversation'?shiftConversationSide(chapter.motion.current(),actor,{focused:!!dialogueFocus}):'left';
  dialog.setAttribute('aria-labelledby',title.id);dialog.setAttribute('aria-describedby',text.id);dialog.insertBefore(interactionScroll,close);interactionScroll.append(text,choices);interactionScroll.scrollTop=0;syncInteractionHud();
 }
 function releaseNpc(){if(brain&&frozenNpc){brain.freeze(frozenNpc,false);frozenNpc=null;}}
 function dismiss(){if(scene){finishScene('skipped');return;}if(journalOpen||pauseOpen){journalOpen=false;pauseOpen=false;modal=false;dialog.classList.remove('shift-journal-open');chapter.pause(false);if(dialog.open)dialog.close();clearInteractionLayout();update();}else chapter.close();}
 function renderJournal(focusSkill=null){
   const state=chapter.state,p=state.progress;choices.replaceChildren(evidenceUI(state,{navigation:true,visited:[...visitedAreas],position:chapter.motion.current(performance.now())}));journalProgress.textContent='Кредиты: '+p.credits+' · ОП: '+p.xp+' · ведомство '+p.reputation.authority+' / жители '+p.reputation.residents;
   const section=el('section','shift-persona-section');
   if(state.persona){const profile=personaSnapshot(state.persona,p.xp);section.append(el('h3','',profile.originName+' · очки навыков: '+profile.points),el('p','shift-map-note',state.finished?'Смена закрыта. Накопленные очки сохранены в личном деле.':'Каждые 25 ОП дают 1 очко навыка. Навыки открывают дополнительные способы исследования, но не закрывают базовые пути.'));for(const skill of profile.skills){const row=el('div','shift-skill-row'),b=el('button','arrival-option',skill.label+' '+skill.level+'/3'+(!state.finished&&skill.canTrain?' · развить':skill.level===3?' · освоен':''));b.type='button';b.disabled=state.finished||!skill.canTrain;b.dataset.shiftTrain=skill.id;b.onclick=()=>{journalFocusSkill=skill.id;if(!chapter.train(skill.id))journalFocusSkill=null;};row.append(b,el('small','shift-map-note',skill.description));if(focusSkill===skill.id){const notice=el('p','shift-training-confirmed','Навык развит: '+skill.label+' '+skill.level+'/3. Осталось очков: '+profile.points);notice.setAttribute('role','status');row.append(notice);}section.append(row);}}
   else section.append(el('h3','','Без специализации'),el('p','shift-map-note','Все базовые пути доступны. Для развития навыков начните новую смену с предысторией.'));
   choices.append(section);
   if(focusSkill){const updated=section.querySelector('[data-shift-train="'+focusSkill+'"]'),row=updated?.closest('.shift-skill-row');if(row){row.tabIndex=-1;row.focus({preventScroll:true});row.scrollIntoView({block:'center',behavior:'instant'});}}
 }
 function openPause(){if(modal)return;clearInteractionLayout();pauseOpen=true;modal=true;chapter.pause(true);release();title.textContent='Пауза';text.textContent=storyBindingLegend(activeBindings);choices.replaceChildren(prefs.panel(),prefs.fullscreen());const menuButton=el('button','arrival-option','Вернуться к стартовому экрану');menuButton.type='button';menuButton.onclick=()=>location.reload();choices.append(menuButton);if(slot!==null){const checkpoint=el('button','arrival-option','Сохранить текущую смену · слот '+slot);checkpoint.type='button';checkpoint.onclick=()=>{checkpoint.textContent=writeShift(storage,chapter.save)?'Контрольная запись сохранена':'Не удалось сохранить';};choices.append(checkpoint);}dialog.showModal();close.focus({preventScroll:true});update();}
 function openJournal(){if(modal)return;clearInteractionLayout();journalOpen=true;modal=true;dialog.classList.add('shift-journal-open');chapter.pause(true);release();title.textContent='Личное дело';text.textContent=chapter.state.rationAllocation?(chapter.state.rationAllocation.transferredToIvo===.5?'Личный паёк: половина у вас, половина передана Иво. Его допуск не изменён.':'Личный паёк: весь сохранён у вас. Допуск Иво не изменён.'):chapter.state.witnessCopyCustody?(chapter.state.witnessCopyCustody.returned?'Копия свидетеля возвращена. Подтверждённая запись и подпись остались в деле.':'Копия свидетеля у вас. Подтверждённая запись и подпись остались в деле.'):'Собранные материалы и источник каждого наблюдения.';renderJournal();journalProgress.hidden=false;choices.tabIndex=0;choices.setAttribute('role','region');choices.setAttribute('aria-label','Материалы дела, карта и навыки');dialog.setAttribute('aria-labelledby',title.id);dialog.setAttribute('aria-describedby',text.id);dialog.showModal();choices.scrollTop=0;close.focus({preventScroll:true});update();}
 close.onclick=dismiss;
 dialog.addEventListener('cancel',e=>{e.preventDefault();dismiss();});
 // Loader's earliest window-capture delegates to handleKey before its
 // native input shield stops button events. Returning true there consumes
 // Tab and prevents browser chrome/body focus escape.
 function cycleInteractionTab(e){
  if(e.code!=='Tab'||!dialog.open||!dialog.matches('.shift-r14-conversation,.shift-r14-workbench,.shift-journal-open'))return false;
  const selector='button:not([disabled]),a[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])'+(journalOpen?',summary':'');
  const options=[...dialog.querySelectorAll(selector)].filter(n=>!n.hidden&&n.tabIndex>=0&&n.getClientRects().length>0);
  const next=shiftModalFocusNext(options,document.activeElement,!!e.shiftKey);if(next)next.focus();return true;
 }
 chapter=new NativeHiveChapter(layout,saved.save??newShiftSave(origin),{storage,domain:activeDomain,emit:packet=>{
  if(packet.type==='chapter-modal'){
   modal=!!packet.target;
   if(modal){release();clearInteractionLayout();const content=lines[packet.target]??['Взаимодействие',''];title.textContent=content[0];text.textContent=packet.target==='clerk'&&chapter.state.used.accept?'Вы можете получить только личный допуск или восстановить запись Иво. Если подтвердите его дело, он тоже получит паёк.':packet.options.some(o=>o.id==='witness-refusal')?'Я не могу подтвердить чужой наряд вслепую. Сначала поговорите с Иво и принесите его копию, затем я дам свою отметку.':content[1];choices.replaceChildren();
    for(const option of packet.options.filter(o=>o.id!=='witness-refusal')){const b=el('button','arrival-option',option.label);b.type='button';b.dataset.shiftAction=option.id;b.onclick=()=>{if(SHIFT_SIDE_SCENES[option.id]){const scene=SHIFT_SIDE_SCENES[option.id];title.textContent=scene.speaker;text.textContent=scene.line;const remember=el('button','arrival-option','Запомнить');remember.type='button';remember.dataset.sideRemember=option.id;remember.onclick=()=>commitAnswer(option.id);choices.replaceChildren(remember);remember.focus();}else if(['record-signal','skill-selftest'].includes(option.id)){object?.close();object=createPanelUI(proof=>commitAnswer(option.id,proof),mode=>panel.show(mode),{assisted:option.id==='skill-selftest'});dialog.classList.remove('shift-cinematic-dialog');layoutInteraction('workbench');text.textContent='Независимая отметка · линия VII';choices.replaceChildren(object.element);object.element.querySelector('button')?.focus();}else if(requiresObjectProof(option.id)){object?.close();object=createObjectUI(option.id,proof=>commitAnswer(option.id,proof),chapter.state);dialog.classList.remove('shift-cinematic-dialog');layoutInteraction('workbench');choices.replaceChildren(object.element);object.element.querySelector('button')?.focus();}else commitAnswer(option.id);};choices.append(b);}
    {const actor=brain?.snapshot().find(a=>a.id===packet.target),plan=dialoguePlan(packet.target,chapter.state,{refusal:packet.options.some(o=>o.id==='witness-refusal'),actions:packet.options.map(o=>o.id)});if(plan){title.textContent=plan.title;text.textContent=plan.text;}if(actor&&plan){dialog.classList.add('shift-cinematic-dialog');body.dataset.shiftDialogueScene=plan.id;dialogueFocus=createDialogueFocus(chapter.modal.anchor,actor,performance.now(),{reduced:prefs.settings.reduceMotion});if(dialogueFocus){prefs.camera.suspend();const skipFocus=el('button','arrival-close','Без фокусировки');skipFocus.type='button';skipFocus.dataset.dialogueSkip='true';skipFocus.onclick=()=>{dialogueFocus=null;prefs.camera.resume();skipFocus.remove();layoutInteraction('conversation',actor);(choices.querySelector('button')??close).focus({preventScroll:true});};choices.append(skipFocus);}layoutInteraction('conversation',actor);}}
    if(!dialog.open)dialog.showModal();choices.querySelector('button')?.focus({preventScroll:true});
   }else{if(dialogueFocus){dialogueFocus=null;prefs.camera.resume();}dialog.classList.remove('shift-cinematic-dialog');clearInteractionLayout();body.dataset.shiftDialogueScene='';releaseNpc();object?.close();object=null;panel.show(chapter.state.facts.includes('panelRecordedSignal')?'matched':'idle');if(dialog.open)dialog.close();}
  }else if(packet.type==='chapter-error')text.textContent=packet.message;else if(packet.type==='chapter-state'){syncConsequences();requestGate();if(chapter.state.used.ration&&!rationPresented){rationPresented=true;startConsequence('ration');}}else if(packet.type==='chapter-training'&&journalOpen){renderJournal(journalFocusSkill);journalFocusSkill=null;}
  update();
 }});
 capture.onclick=()=>{if(!modal){canvas.focus();canvas.requestPointerLock()?.catch?.(()=>{capture.textContent='Нажмите снова для обзора';});}};
 document.addEventListener('pointerlockchange',()=>{const locked=document.pointerLockElement===canvas;if(modal&&locked){document.exitPointerLock();return;}command('hive_arrival_look '+(locked&&!modal?'1':'0'));if(!locked)for(const c of RELEASE_NATIVE_MOVEMENT)command(c);const lost=wasLocked&&!locked;wasLocked=locked;if(lost&&!modal)openPause();update();});
 document.addEventListener('visibilitychange',()=>{if(document.hidden){release();dismiss();}});
 function syncConsequences(){if(!brain)return;brain.setCaseReady(Boolean(chapter.state.decision)||activeDomain.options(chapter.state).some(a=>a.id==='legal'||a.id==='witness'));brain.setSocial(chapter.state.memory,chapter.state.used.ration,chapter.state.rationAllocation,chapter.state.witnessCopyCustody);const mode=gateNative&&chapter.state.decision?chapter.state.decision+(chapter.state.used.ration?'_paid':''):'wait';rationIndicator.show(mode);}
 function requestGate(){if(chapter.state.decision&&!gateRequested){gateRequested=true;command('hive_shift_gate');}}
 function presentIvo(){
  if(brain){brain.setDecision(chapter.state.decision,gateNative);syncConsequences();return;}
  if(chapter.state.decision!=='witness'||!presenter){body.dataset.shiftIvoState='waiting';return;}
  const points=[[-4.8,9],[-3.2,6],[-3.2,-2],[-1,-6],[-1,-10],[-2.8,-13.5]],lengths=points.slice(1).map((v,i)=>Math.hypot(v[0]-points[i][0],v[1]-points[i][1])),total=lengths.reduce((a,b)=>a+b,0),from=performance.now();
  const resumed=!!saved.state?.decision;let last=-Infinity;body.dataset.shiftIvoState=resumed?'admitted':'walking';
  function frame(now){if(now-last>=125){last=now;let d=resumed?total:Math.min(total,(now-from)/1000*1.35),i=0;while(i<lengths.length-1&&d>lengths[i]){d-=lengths[i];i++;}const a=points[i],b=points[i+1],u=Math.min(1,d/lengths[i]),done=resumed||i===lengths.length-1&&u>=1,sample=shiftIntroSample(SHIFT_INTRO_DURATION,{skip:true});sample.actors.worker={...sample.actors.worker,x:a[0]+(b[0]-a[0])*u,z:a[1]+(b[1]-a[1])*u,yaw:Math.atan2(-(b[1]-a[1]),b[0]-a[0])+Math.PI,sequence:done?0:1,speed:done?0:1.35};presenter.draw(sample,now);if(done){body.dataset.shiftIvoState='admitted';return;}}requestAnimationFrame(frame);}
  requestAnimationFrame(frame);
 }
 function startBrain(){
  if(!brain)return;
  quickTrace.motion=chapter.motion;
  if(npcProbe)command('hive_npc_probe 1');
  let last=performance.now(),rendered=0;
  const frame=now=>{
   if(now-last>=120){
    const dt=(now-last)/1000;last=now;
    const ended=quickTalk.tick(now);if(ended){brain.freeze(ended,false);quickToast.hidden=true;}if(quickTrace.pending&&now-quickTrace.pending.at>550){quickTrace.cancel();if(!quickTalk.active)releaseNpc();}
    if(frozenNpc&&!modal&&!quickTalk.active&&!quickTrace.pending&&(!chapter.pending||now-frozenAt>550))releaseNpc();
    const sample=shiftIntroSample(SHIFT_INTRO_DURATION,{skip:true}),player=chapter.motion.current(now);
    const actors=brain.tick(dt,{paused:document.hidden||journalOpen||pauseOpen,player});
    for(const a of actors){
     if(!sample.actors[a.id])continue;
     const speaking=chapter.modal?.target??quickTalk.active?.id??null,cue=!!presenter.artCast?speechPresentation.cue(a,speaking,now,presenter.durations?.[a.id]):null;
     sample.actors[a.id]={...sample.actors[a.id],...a,...(cue??{})};
     // The optional resident line ends after its finite captured turn and
     // one-shot gesture, followed by a short quiet window. The 12s cap
     // remains even if animation progress is interrupted by slow rendering.
     if((a.id==='queue-resident'||a.id==='worker'&&chapter.state.rationAllocation||a.id==='queue-witness'&&chapter.state.witnessCopyCustody)&&quickTalk.active?.id===a.id&&cue?.mode==='listening')quickTalk.completeAfter(a.id,now,1400);
     const speechKey={clerk:'Clerk',engineer:'Rem',worker:'Worker','queue-resident':'Resident'}[a.id];if(speechKey)body.dataset['shiftR15Speech'+speechKey]=cue?.mode??'scheduled';
     // An authored moving character is the current trace target. Static
     // prop anchors (including the ration window) remain independent.
     if(Object.hasOwn(chapter.positions,a.id))chapter.positions[a.id]={x:a.x,y:a.y,z:a.z};
    }
    if(scene){const q=scene.plan.sample(now-scene.start,actors);if(q.done)finishScene();else{sample.view=q.view;body.dataset.shiftSceneBeat=String(q.index);if(scene.index!==q.index){scene.index=q.index;sceneCaption.textContent=q.caption;}}}
    else if(dialogueFocus){sample.view=dialogueFocus.sample(now);body.dataset.shiftDialogueFocus='true';}else body.dataset.shiftDialogueFocus='false';
    presenter.draw(sample,now);
    body.dataset.shiftNpcTime=brain.time.toFixed(2);
    body.dataset.shiftNpcSnapshot=JSON.stringify(actors);
    body.dataset.shiftNpcFrames=String(++rendered);
    const worker=actors.find(a=>a.id==='worker');if(gateNative&&worker)body.dataset.shiftIvoState=['admitted','served'].includes(worker.state)?'admitted':chapter.state.decision==='legal'?'waiting':'walking';
    update();
   }
   requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
 }
 panel.show(chapter.state.facts.includes('panelRecordedSignal')?'matched':'idle');prefs.camera.resume();update();setTimeout(requestGate,0);
 syncConsequences();body.dataset.shiftStoryReady='true';startBrain();
 return {onEngineLine(line){const m=npcProbe&&/HIVE_NPC_RENDER (\d+) ([^\n]+)/.exec(line);if(m){const a=m[2].trim().split(/\s+/).map(Number);if(a.length===5&&a.every(Number.isFinite)){nativeNpc[m[1]]={x:a[0]/36,y:a[2]/36,z:-a[1]/36,sequence:a[3],submitted:a[4],at:performance.now()};body.dataset.shiftNpcNative=JSON.stringify(nativeNpc);}}if(line.includes('HIVE_SHIFT_GATE_NATIVE')&&gateRequested&&!gateNative){gateNative=true;body.dataset.shiftGateNative='true';presentIvo();update();if(!saved.state?.decision)startConsequence(chapter.state.decision);}if(chapter.observe(line))update();if(quickTrace){const r=quickTrace.resolve(line,quickTargets());if(r.status==='accepted'){const speech=quickTalk.start(r.target.id,chapter.state.memory,performance.now());if(speech){brain.freeze(speech.id,true,r.pose);quickToast.textContent=speech.line;quickToast.hidden=false;body.dataset.shiftQuickSpoken=speech.id;body.dataset.shiftQuickCount=String(Number(body.dataset.shiftQuickCount||0)+1);}else releaseNpc();}else if(r.status==='rejected')releaseNpc();}},handleKey(e){
   const code=canonicalStoryCode(e.code,activeBindings);if(e.type!=='keydown'||e.repeat)return false;if(cycleInteractionTab(e))return true;if(journalOpen&&e.target===choices&&shiftJournalScrollKey(choices,e.code))return true;if(modal&&e.target?.closest?.('button,input,select,textarea,summary,a')&&['Space','Enter','Tab','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.code))return false;
   if(scene){if(code==='Escape'){finishScene('skipped');return true;}return [...MOVE_KEYS,'KeyE','KeyF','KeyV','KeyI','KeyJ'].includes(code)&&!(code==='Space'&&e.target===sceneSkip);}
   if(modal){if(code==='KeyF')return true;if(code==='Escape'||journalOpen&&code==='KeyI'){dismiss();return true;}return MOVE_KEYS.includes(code)&&!(code==='Space'&&e.target.closest?.('button,summary'))||code==='KeyE';}
   if(code==='KeyI'||code==='KeyJ'){openJournal();return true;}if(code==='Escape'){openPause();return true;}if(code==='KeyV'){prefs.camera.toggle();return true;}
   if(document.pointerLockElement!==canvas)return [...MOVE_KEYS,'KeyE'].includes(code)&&!(code==='Space'&&e.target===capture);
   if(code==='KeyF'&&quickTrace){if(chapter.pending||quickTrace.pending||quickTalk.active)return true;const r=quickTrace.request(quickTargets());if(r){const id=quickTrace.pending.target.id;if(!quickTalk.ready(id,performance.now())){quickTrace.cancel();return true;}releaseNpc();frozenNpc=id;frozenAt=performance.now();brain.freeze(id,true,quickTrace.pending.anchor);command('hive_native_trace '+[r.token,...r.coordinates.map(fmt)].join(' '));}return true;}
   if(code==='KeyE'){if(chapter.pending&&performance.now()-chapter.pending.at<500)return true;if(chapter.pending)chapter.interaction.cancel();if(quickTrace?.pending)quickTrace.cancel();if(quickTalk?.active){quickTalk.cancel();quickToast.hidden=true;}releaseNpc();const r=chapter.request();if(r){if(brain){releaseNpc();const id=chapter.pending?.target.id;if(brain.actors.some(a=>a.id===id)){frozenNpc=id;frozenAt=performance.now();brain.freeze(id,true,chapter.pending.anchor);}}command('hive_native_trace '+[r.token,...r.coordinates.map(fmt)].join(' '));}return true;}
   return false;
 }};
}
