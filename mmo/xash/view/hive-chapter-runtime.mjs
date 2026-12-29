import {createWorkRoute49,cycleRouteJournalFocus49} from './hive-work-route-r49.mjs';
import {VerdictR45Session,verdictR45Presentation,mountVerdictR45Folio} from './verdict-r45-folio.mjs';
import {prepareVoxR44,voxR44Layout,voxR44Presentation,voxR44Dialogue} from './vox-r44-team.mjs';
import {prepareR41} from './r41-character-art.mjs';
import {prepareLate37} from './late-cast-r37.mjs';
import {canonicalStoryCode,normalizeStoryBindings,storyBindingLegend,keyLabel} from './story-bindings.mjs';
import {MOVE_KEYS,RELEASE_NATIVE_MOVEMENT} from './native-movement-profile.mjs';
import {personaSnapshot} from './rpg-persona.mjs';
import {nativeStorySettings} from './native-story-settings.mjs';
import {createZoneJournalMap} from './hive-zone-map.mjs';
import {CHAPTER_INTROS,chapterSceneSample} from './hive-chapter-scenes.mjs';
import {chapterDialogue,CHAPTER_CHALLENGES} from './hive-dialog-content.mjs';
import {NativeHiveChapter} from './hive-native-chapter.mjs';
import {syncVoxR33Light} from './vox-r33-machine-kit.mjs';
import {prepareDistrict36} from './epilogue-r36.mjs';
import {prepareTribunal39} from './verdict-tribunal-r39.mjs';
import {VoxR40Session,voxR40Action,voxR40Goal,voxR40Presentation,voxR40Evidence,mountVoxR40Console,mountVoxR40Archive} from './vox-r40-console.mjs';
import {actorRoster} from './zone-contract.mjs';
import {actorAnimation} from './arrival-ambient.mjs';
import {chapterActor} from './hive-chapter-ambient.mjs';
import {cycleMenuFocus} from './arrival-input.mjs';
import {HIVE_CHAPTER_INDEX} from './hive-chapter-data.mjs';
import {availableActions} from './hive-campaign-state.mjs';
import {r34StoryRecords} from './shift-campaign-narrative.mjs';
import {NATIVE_HIVE_LAYOUTS,nativeChapterUrl} from './hive-chapter-launch.mjs';
import {createVoxR52Audio} from './vox-r52-audio.mjs';
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
const fmt=n=>Number(n).toFixed(3);
export async function createHiveChapterRuntime(engine,canvas,layout,save,storage=localStorage,{onLoaded=()=>{},domain=null,chapterUrl=nativeChapterUrl,menuUrl='/xash/?atrium=1&story=1'}={}){
 let voxAudio=null,voxAudioStatus='waiting';const isVoxAudio=layout.zoneId==='vox';const prefs=nativeStorySettings(engine,isVoxAudio?{soundAvailable:typeof(globalThis.AudioContext||globalThis.webkitAudioContext)==='function',audioCategories:['ambience','effects'],onApply:s=>voxAudio?.apply(s)}:{}),activeBindings=normalizeStoryBindings(prefs.settings.bindings);const body=document.body;body.classList.add('arrival-story');let ready=false,menu=null,modal=null,lockedBefore=false,chapter,voxSession=null,voxTeam=null,folioSession=null,routeJournalGeneration=0;
 const workRoute=createWorkRoute49(layout,()=>chapter?.state,()=>({targets:chapter.targets(),actions:domain?domain.options(chapter.state):availableActions(chapter.state)}));
 const hud=el('aside','arrival-hud'),zone=el('div','arrival-zone',HIVE_CHAPTER_INDEX[layout.zoneId].title.toUpperCase()),goal=el('div','arrival-goal'),saved=el('small','arrival-save','Сохранено');
 hud.append(zone,goal,saved);
 const reticle=el('span','fps-reticle'),prompt=el('span','fps-use'),capture=el('button','fps-capture','Кликните для управления'),controls=el('div','arrival-control-hint','WASD · движение   E · действие   I · журнал   V · камера   Esc · меню');
 const layer=el('section','arrival-dialog-layer'),panel=el('div','arrival-dialog'),heading=el('h2','arrival-dialog-title'),paragraph=el('p','arrival-dialog-text'),choices=el('div','arrival-choices'),feedback=el('p','arrival-feedback'),close=el('button','arrival-close','Закрыть');
 layer.setAttribute('role','dialog');layer.setAttribute('aria-modal','true');panel.append(heading,paragraph,choices,feedback,close);layer.append(panel);
 for(const n of [reticle,prompt,capture,layer,controls])n.hidden=true;body.append(hud,reticle,prompt,capture,layer,controls);
 if(isVoxAudio)voxAudio=createVoxR52Audio(prefs.settings,{status:s=>{voxAudioStatus=s;body.dataset.voxAudioStatus=s;}});
 const command=c=>engine.em.command(c);
 const release=()=>{voxAudio?.pause();command('hive_arrival_look 0');for(const c of RELEASE_NATIVE_MOVEMENT)command(c);if(document.pointerLockElement===canvas)document.exitPointerLock();};
 capture.addEventListener('click',e=>{if(!ready||menu||modal)return;voxAudio?.authorize(e.isTrusted===true&&!document.hidden&&document.hasFocus());canvas.focus();canvas.requestPointerLock()?.catch?.(()=>{capture.textContent='Нажмите снова для обзора';});});
 const button=(label,fn)=>{const b=el('button','arrival-option',label);b.type='button';b.addEventListener('click',fn);choices.append(b);return b;};
 function currentGoal(){
  const s=chapter.state;
  if(s.chapter!==layout.zoneId)return 'Наряд закрыт. Следующая глава сохранена.';
  if(s.finished)return 'История завершена.';
  if(layout.zoneId==='vox')return voxR40Goal(s,(domain?domain.options(s):availableActions(s)).some(a=>a.id==='vox-calibrate'));
  if(layout.zoneId==='tithe'){
   if(!s.used['open-tithe'])return 'Найдите Мару в западном отсеке.';
   if(!s.used['inspect-west']||!s.used['inspect-east'])return 'Сверьте партии А-17 и Б-04. Поговорите с Сари в восточном отсеке.';
   if(!s.decisions.tithe)return 'Передайте решение у окна учёта в северной части зала.';
   return 'Пройдите к грузовому подъёмнику на севере.';
  }
  return (domain?domain.options(s):availableActions(s)).map(a=>a.label).slice(0,3).join(' · ');
 }
 function update(){
  const visible=ready&&!menu&&!modal,locked=document.pointerLockElement===canvas;
  capture.hidden=!visible||locked;reticle.hidden=!visible||!locked;controls.hidden=!visible;
  const t=visible&&locked?chapter.candidate():null;prompt.hidden=!t;prompt.textContent=t?keyLabel(activeBindings.interact)+' · '+t.description:'';body.dataset.chapterTarget=t?.id??'';
  const route=workRoute.selected();if(route){if(goal.textContent!==route.hud)goal.textContent=route.hud;}else goal.textContent=currentGoal();
 }
 function show(kind,h,p){menu=kind;release();chapter.pause(kind!=='interaction');layer.hidden=false;heading.textContent=h;paragraph.textContent=p;choices.replaceChildren();feedback.textContent='';close.hidden=false;layer.classList.toggle('arrival-journal',kind==='journal');layer.classList.remove('vox-workbench','verdict-folio');update();}
 function dismiss(){if(menu==='transition')return;if(modal){chapter.close();return;}menu=null;chapter.pause(false);layer.hidden=true;update();capture.focus();}
 close.addEventListener('click',dismiss);
 chapter=new NativeHiveChapter(layout.zoneId==='vox'?voxR44Layout(layout):layout,save,{storage,...(domain?{domain}:{}),...(layout.zoneId==='vox'?{presentation:s=>[...voxR40Presentation(s),...voxR44Presentation(s,voxTeam?.snapshot())]}:layout.zoneId==='verdict'||layout.zoneId==='epilogue'?{presentation:verdictR45Presentation}:{}),emit:packet=>{
  if(packet.type==='chapter-modal'){
   voxSession?.close();voxSession=null;folioSession?.close();folioSession=null;modal=packet.target;
   if(modal){const team=layout.zoneId==='vox'&&packet.presentation?voxR44Dialogue(chapter.state,modal):null;const d=team??chapterDialogue(layout.zoneId,modal,chapter.state);const text=team&&modal==='report'?team.text+' '+voxR40Evidence(chapter.state).join(' '): d.text;show('interaction',d.title,text);
    const instrument=layout.zoneId==='vox'&&packet.options.find(a=>voxR40Action(a.id)?.target===modal);
    if((layout.zoneId==='verdict'&&['docket','allocation','council'].includes(modal))||(layout.zoneId==='epilogue'&&modal==='square')){
     const target=modal,session=folioSession=new VerdictR45Session(layout.zoneId,target,chapter.state,packet.options,!!packet.presentation);
     const current=()=>folioSession===session&&modal===target&&chapter.modal?.target===target&&chapter.state===session.state;
     layer.classList.add('verdict-folio');
     paragraph.textContent=target==='docket'?'Архив и подлинные записи нарядов.':target==='allocation'?'Сверка ведомости перед решением.':target==='square'?'Решение совета и его последствия.':d.text;
     mountVerdictR45Folio(choices,session,{answer:id=>current()&&!chapter.modal.presentation&&chapter.answer(id),optional:id=>{if(!current()||chapter.modal.presentation||!session.has(id))return;const a=packet.options.find(a=>a.id===id);if(!a)return;session.close();folioSession=null;layer.classList.remove('verdict-folio');challenge(a,0);},close});
    }else if(layout.zoneId==='vox'&&packet.presentation&&mountVoxR40Archive(choices,modal,chapter.state)){layer.classList.add('vox-workbench');close.focus();}
    else if(instrument){
     const session=voxSession=new VoxR40Session(instrument.id,chapter.state),target=modal;layer.classList.add('vox-workbench');
     mountVoxR40Console(choices,session,{commit:action=>voxSession===session&&modal===target&&chapter.modal?.target===target&&chapter.answer(action)});
    }else{for(const a of packet.options)button(a.label,()=>challenge(a,0));(choices.querySelector('button')??close).focus();}
   }
   else {menu=null;layer.hidden=true;layer.classList.remove('vox-workbench','verdict-folio');chapter.pause(false);update();capture.focus();}
  }else if(packet.type==='chapter-state'){
   if(layout.zoneId==='vox')syncVoxR33Light(engine,packet.state);
   body.dataset.chapterHistory=String(chapter.save.history.length);body.dataset.chapterDecision=packet.state.decisions.tithe??'';saved.textContent='Сохранено';
   if(packet.transition||packet.state.finished){
    show('transition',packet.state.finished?'История завершена':'Наряд закрыт',packet.state.finished?'Решения внесены в личное дело.':'Грузовой подъёмник готов. Прогресс сохранён.');
    close.hidden=true;
    if(packet.transition&&NATIVE_HIVE_LAYOUTS[packet.transition])button('Следующая глава',()=>location.assign(chapterUrl(packet.transition)));
    else if(packet.transition)paragraph.textContent='Прогресс сохранён у подъёмника. Следующая глава ещё не включена в эту сборку.';
    button('Главное меню',()=>location.assign(menuUrl)); 
   }
   update();
  }else if(packet.type==='chapter-training'){journal();saved.textContent='Навык улучшен · сохранено';}else if(packet.type==='chapter-error'){feedback.textContent=packet.message;saved.textContent='Сохранение недоступно';}
 }});
 function challenge(action,index){
  const steps=CHAPTER_CHALLENGES[action.id];if(!steps||index>=steps.length){chapter.answer(action.id);return;}
  const step=steps[index];choices.replaceChildren();feedback.textContent='';choices.append(el('h3','arrival-dialog-title',step.ask));
  for(const [i,label] of step.options.entries())button(label,()=>{if(i!==step.correct){feedback.textContent='Сверьте показание с записью выше.';return;}challenge(action,index+1);});
  (choices.querySelector('button')??close).focus();
 }
 function journal(){const p=chapter.state.progress,pose=chapter.motion.current(),targets=chapter.targets();show('journal','Личное дело',currentGoal());paragraph.textContent+='  •  '+p.credits+' кр.  •  '+p.xp+' ОП';const routeToken=++routeJournalGeneration,routeSnapshot=workRoute.snapshot();const routeActive=()=>menu==='journal'&&!layer.hidden&&routeToken===routeJournalGeneration;const routeControl=routeSnapshot.groups.length?{snapshot:routeSnapshot,choose:(id,signature,revision)=>{if(!routeActive())return null;const next=workRoute.choose(id,signature,revision);if(next)update();return next;},clear:revision=>{if(!routeActive())return null;const next=workRoute.clear(revision);if(next)update();return next;}}:null;choices.classList.toggle('r49-route-journal',!!routeControl);const routeMap=createZoneJournalMap(layout,pose,targets,routeControl);choices.append(routeMap);const records=el('div','arrival-archive-ledger');for(const a of HIVE_CHAPTER_INDEX[layout.zoneId].actions.filter(a=>chapter.state.used[a.id]))records.append(el('p','', '✓ '+a.label));choices.append(records);if(domain){paragraph.textContent+=' · Ведомство '+p.reputation.authority+' / жители '+p.reputation.residents;const upstream=el('section','arrival-archive-ledger');for(const r of r34StoryRecords(chapter.state))upstream.append(el('h3','',r.title),el('p','',r.text));choices.append(upstream);}const actualPersona=chapter.state.player.persona,persona=actualPersona?personaSnapshot(actualPersona,p.xp):null,skills=el('details','arrival-persona'),sum=el('summary','',persona?persona.originName+' · '+persona.points+' очк. навыков':'Без специализации');skills.append(sum);if(!persona)skills.append(el('p','','Базовые способы решения доступны.'));for(const sk of persona?.skills??[]){const row=el('div','arrival-setting');row.append(el('span','',sk.label+' / '+sk.level+' из 3'));const b=el('button','arrival-option','Улучшить '+sk.label);b.type='button';b.disabled=!sk.canTrain;b.onclick=()=>chapter.train(sk.id);row.append(b);skills.append(row);}choices.append(skills);if(routeControl){panel.scrollTop=0;routeMap.querySelector('[data-route-heading]')?.focus({preventScroll:true});}else close.focus();}
 function pause(){show('pause','Пауза','Наряд и решения сохраняются после каждого действия.');button('Продолжить',dismiss);button('Журнал',journal);choices.append(prefs.panel(),prefs.fullscreen());if(isVoxAudio&&voxAudioStatus==='unavailable'){const n=el('p','arrival-control-legend','Звук недоступен. Все игровые подсказки сохранены.');n.setAttribute('role','status');choices.append(n);}button('Главное меню',()=>location.assign(menuUrl));close.focus();}
 const rawRoster=actorRoster(layout),roster=layout.zoneId!=='epilogue'?rawRoster:rawRoster.map(a=>a[5]==='resident-b'&&chapter.state.decisions.verdict==='order'?Object.freeze(['guard',...a.slice(1)]):a),models=new Map(),fs=engine.em.FS,dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 const role41=await prepareR41(layout.zoneId,roster);const r41=role41?role41(fs,command):null;
 const role44=await prepareVoxR44(layout.zoneId,roster,chapter.state);voxTeam=role44?role44(fs,command):null;
 const isLate37=layout.zoneId==='verdict'||layout.zoneId==='epilogue';
 const late37=isLate37?(await prepareLate37(layout.zoneId,roster,chapter.state))(fs,models,command):null;
 if(!late37){
 const manifest=await fetch('/xash/avatars/manifest.json').then(r=>{if(!r.ok)throw Error('Нет моделей жителей');return r.json();});
 for(const style of new Set(roster.map(a=>a[0]))){const item=manifest.find(m=>m.style===style&&/^[a-f0-9]{20}$/.test(m.hash)&&m.file==='a_'+m.hash+'.mdl');if(!item)throw Error('Нет модели '+style);const raw=await fetch('/xash/avatars/'+item.file).then(r=>{if(!r.ok)throw Error('Нет модели '+style);return r.arrayBuffer();});const bytes=new Uint8Array(raw);const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');if(bytes.length>2**21||hash!==item.sha||String.fromCharCode(...bytes.slice(0,4))!=='IDST')throw Error('Модель не прошла контроль');fs.writeFile(dir+'/'+item.file,bytes);models.set(style,'a_'+item.hash);}
 }
 if(layout.zoneId==='vox')syncVoxR33Light(engine,chapter.state);
 const district36=layout.zoneId==='epilogue'?await prepareDistrict36(fs,chapter.state):null;
 district36?.light(command);
 const tribunal39=layout.zoneId==='verdict'?await prepareTribunal39(fs):null;
 tribunal39?.light(command);
 onLoaded();const start=performance.now(),clocks=new Map();let last=0;
 function draw(now,view=null){
  const s=(now-start)/1000;command('hive_begin');district36?.draw(command);tribunal39?.draw(command,chapter.state.decisions.verdict);
  for(const [slot,[style,x,y,z,yaw,id]] of roster.entries()){if(r41?.(slot,now,chapter.motion.current(),modal===id,!!menu&&menu!=='interaction'))continue;if(voxTeam?.submit(slot,now,chapter.state,chapter.motion.current(),modal==='tech-east'||modal==='tech-west',!!menu&&menu!=='interaction'))continue;if(late37?.(slot,now,chapter.motion.current(),modal===id,!!menu&&menu!=='interaction'))continue;const a=chapterActor(layout.zoneId,id,[x,y,z,yaw],s,{talking:modal===id,player:chapter.motion.current()});const clock=actorAnimation(id,a,s,clocks.get(id));clocks.set(id,clock);command('hive_actor '+[slot,models.get(style),fmt(a.x*36),fmt(-a.z*36),fmt(a.y*36),fmt(a.yaw*180/Math.PI-180),a.sequence,fmt(clock.phase),fmt(clock.rate)].join(' '));}
  if(view){command('hive_camera '+view.map(fmt).join(' '));command('hive_commit');}else command('hive_native_commit');
  body.dataset.chapterActors=String(roster.length);
 }
 function tick(now){if(!document.hidden&&now-last>=(layout.zoneId==='epilogue'?60:125)){last=now;draw(now);if(voxAudio)voxAudio.tick(chapter.motion.current(),chapter.state,now,ready&&!menu&&!modal&&document.pointerLockElement===canvas&&document.hasFocus());}requestAnimationFrame(tick);}
 // Story boundary: no inventory/choice mutation. Resume after a recorded
 // action skips the intro; before the first action the spectator may replay
 // or skip safely, as the real hull remains at the same spawn point.
 const alreadyStarted=save.history.some(e=>e.chapter===layout.zoneId),spec=CHAPTER_INTROS[layout.zoneId];
 if(spec&&!alreadyStarted&&!prefs.settings.reduceMotion){
  release();body.classList.add('arrival-intro-active');body.dataset.chapterIntro='playing';
  const caption=el('div','arrival-intro-caption'),skip=el('button','arrival-skip','Пропустить вступление');skip.type='button';body.append(caption,skip);
  let cancelled=false;skip.addEventListener('click',()=>{cancelled=true;});let base=null,lastActors=-Infinity,samples=0;
  await new Promise(resolve=>{const frame=now=>{
   if(base===null)base=now;
   const shot=chapterSceneSample(spec,now-base);
   if(cancelled||shot.done||document.hidden){resolve(cancelled?'skipped':document.hidden?'interrupted':'complete');return;}
   caption.textContent=shot.caption;
   if(now-lastActors>=(layout.zoneId==='epilogue'?60:125)){draw(now,shot.view);lastActors=now;}else command('hive_arrival_camera '+shot.view.map(fmt).join(' '));
   body.dataset.chapterIntroSamples=String(++samples);requestAnimationFrame(frame);
  };requestAnimationFrame(frame);}).then(result=>{body.dataset.chapterIntro=result;});
  draw(performance.now());caption.remove();skip.remove();body.classList.remove('arrival-intro-active');
 }else body.dataset.chapterIntro='resume';
 if(voxAudio){window.addEventListener('blur',()=>voxAudio.pause());window.addEventListener('pagehide',()=>voxAudio.dispose(),{once:true});document.addEventListener('pointerlockerror',()=>voxAudio.pause());}
 document.addEventListener('pointerlockchange',()=>{const locked=document.pointerLockElement===canvas;voxAudio?.gate(locked&&ready&&!menu&&!modal&&!document.hidden&&document.hasFocus());command('hive_arrival_look '+(locked&&!menu&&!modal?'1':'0'));if(lockedBefore&&!locked&&!menu&&!modal)pause();lockedBefore=locked;update();});
 document.addEventListener('visibilitychange',()=>{if(document.hidden){late37?.freeze?.();r41?.freeze?.();voxTeam?.freeze();}if(document.hidden)release();});
 release();ready=true;prefs.camera.resume();body.dataset.chapterHistory=String(save.history.length);body.dataset.chapterReady='true';command('hive_arrival_look 0');update();requestAnimationFrame(tick);if(chapter.state.finished){show('transition','История завершена','Личное дело сохранено.');close.hidden=true;button('Главное меню',()=>location.assign(domain?menuUrl:'/'));}
 return {onEngineLine(line){if(chapter.observe(line))update();},handleKey(e){if(!ready||e.type!=='keydown'||e.repeat)return false;if(menu==='journal'&&choices.classList.contains('r49-route-journal')&&e.code==='Tab'){const moved=cycleRouteJournalFocus49(panel,e.shiftKey);if(moved)document.activeElement?.scrollIntoView?.({block:'nearest',inline:'nearest'});return moved;}if(modal&&(layer.classList.contains('vox-workbench')||layer.classList.contains('verdict-folio'))&&e.code==='Tab'){const moved=cycleMenuFocus(panel,e.shiftKey);if(moved)document.activeElement?.scrollIntoView?.({block:'nearest',inline:'nearest'});return moved;}if((modal||menu)&&e.target?.closest?.('button,input,select,textarea,summary,a')&&['Space','Enter','Tab','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.code))return false;const code=canonicalStoryCode(e.code,activeBindings),keys=[...MOVE_KEYS,'KeyE'];if(code==='Escape'){if(menu||modal)dismiss();else pause();return true;}if(menu||modal){if(code==='Tab')return cycleMenuFocus(panel,e.shiftKey);if(code==='KeyI'&&menu==='journal'){dismiss();return true;}if(e.target instanceof HTMLElement&&e.target.closest('button,input,select'))return false;return keys.includes(code);}if(code==='KeyI'||code==='KeyJ'){journal();return true;}if(code==='KeyV'){prefs.camera.toggle();return true;}if(document.pointerLockElement!==canvas)return keys.includes(code)&&!(e.target===capture&&code==='Space');if(code==='KeyE'){const r=chapter.request();if(r)command('hive_native_trace '+[r.token,...r.coordinates.map(fmt)].join(' '));return true;}return false;}};
}
