import {NativeHiveChapter} from './hive-native-chapter.mjs';
import {actorRoster} from './zone-contract.mjs';
import {ambientActor,actorAnimation} from './arrival-ambient.mjs';
import {cycleMenuFocus} from './arrival-input.mjs';
import {HIVE_CHAPTER_INDEX} from './hive-chapter-data.mjs';
import {availableActions} from './hive-campaign-state.mjs';
import {NATIVE_HIVE_LAYOUTS,nativeChapterUrl} from './hive-chapter-launch.mjs';
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
const fmt=n=>Number(n).toFixed(3);
const title={mara:'Мара · старшая кладовщица',sari:'Сари · грузчица','cargo-west':'Партия А-17','cargo-east':'Партия Б-04',ledger:'Окно учёта','freight-lift':'Грузовой подъёмник'};
const detail={mara:'Мара поднимает накладную. «Ведомство требует десятины, а на разгрузке пропала одна строка. Проверь обе партии. Не ставь печать, пока не убедишься сам».',sari:'«Я была на смене. Провизия пришла целой. Но один мешок записали дважды. Если доложишь прямо, спишут всё на нас. Дай людям шанс».','cargo-west':'На ящике выбито А-17. Внутри пайки; металлическая пломба не повреждена. Номер совпадает с накладной.','cargo-east':'Б-04. Маркировка фильтров и дата сегодняшней смены. В ведомости рядом с этой партией повторена строка А-17.',ledger:'Обе партии проверены. Ведомость содержит дубликат провизии. Можно соблюсти инструкцию, согласовать исправление или выделить спорный запас жителям. Решение запишется в личное дело.','freight-lift':'Наряд закрыт. Подъёмник отправляется к вокс-узлу.'};
export async function createHiveChapterRuntime(engine,canvas,layout,save,storage=localStorage){
 const body=document.body;body.classList.add('arrival-story');let ready=false,menu=null,modal=null,lockedBefore=false,chapter;
 const hud=el('aside','arrival-hud'),zone=el('div','arrival-zone',HIVE_CHAPTER_INDEX[layout.zoneId].title.toUpperCase()),goal=el('div','arrival-goal'),saved=el('small','arrival-save','Сохранено');
 hud.append(zone,goal,saved);
 const reticle=el('span','fps-reticle'),prompt=el('span','fps-use'),capture=el('button','fps-capture','Кликните для управления'),controls=el('div','arrival-control-hint','WASD · движение   E · действие   I · журнал   Esc · меню');
 const layer=el('section','arrival-dialog-layer'),panel=el('div','arrival-dialog'),heading=el('h2','arrival-dialog-title'),paragraph=el('p','arrival-dialog-text'),choices=el('div','arrival-choices'),feedback=el('p','arrival-feedback'),close=el('button','arrival-close','Закрыть');
 layer.setAttribute('role','dialog');layer.setAttribute('aria-modal','true');panel.append(heading,paragraph,choices,feedback,close);layer.append(panel);
 for(const n of [reticle,prompt,capture,layer,controls])n.hidden=true;body.append(hud,reticle,prompt,capture,layer,controls);
 const command=c=>engine.em.command(c);
 const release=()=>{command('hive_arrival_look 0');for(const c of ['-forward','-back','-moveleft','-moveright','-jump','-duck','-use'])command(c);if(document.pointerLockElement===canvas)document.exitPointerLock();};
 capture.addEventListener('click',()=>{if(!ready||menu||modal)return;canvas.focus();canvas.requestPointerLock()?.catch?.(()=>{capture.textContent='Нажмите снова для обзора';});});
 const button=(label,fn)=>{const b=el('button','arrival-option',label);b.type='button';b.addEventListener('click',fn);choices.append(b);return b;};
 function currentGoal(){
  const s=chapter.state;
  if(s.chapter!==layout.zoneId)return 'Наряд закрыт. Следующая глава сохранена.';
  if(s.finished)return 'История завершена.';
  if(layout.zoneId==='tithe'){
   if(!s.used['open-tithe'])return 'Найдите Мару в западном отсеке.';
   if(!s.used['inspect-west']||!s.used['inspect-east'])return 'Сверьте партии А-17 и Б-04. Поговорите с Сари в восточном отсеке.';
   if(!s.decisions.tithe)return 'Передайте решение у окна учёта в северной части зала.';
   return 'Пройдите к грузовому подъёмнику на севере.';
  }
  return availableActions(s).map(a=>a.label).slice(0,3).join(' · ');
 }
 function update(){
  const visible=ready&&!menu&&!modal,locked=document.pointerLockElement===canvas;
  capture.hidden=!visible||locked;reticle.hidden=!visible||!locked;controls.hidden=!visible;
  const t=visible&&locked?chapter.candidate():null;prompt.hidden=!t;prompt.textContent=t?'E · '+t.description:'';body.dataset.chapterTarget=t?.id??'';
  goal.textContent=currentGoal();
 }
 function show(kind,h,p){menu=kind;release();chapter.pause(kind!=='interaction');layer.hidden=false;heading.textContent=h;paragraph.textContent=p;choices.replaceChildren();feedback.textContent='';close.hidden=false;layer.classList.toggle('arrival-journal',kind==='journal');update();}
 function dismiss(){if(menu==='transition')return;if(modal){chapter.close();return;}menu=null;chapter.pause(false);layer.hidden=true;update();capture.focus();}
 close.addEventListener('click',dismiss);
 chapter=new NativeHiveChapter(layout,save,{storage,emit:packet=>{
  if(packet.type==='chapter-modal'){
   modal=packet.target;
   if(modal){show('interaction',title[modal]??modal,detail[modal]??'Запись личного дела.');for(const a of packet.options)button(a.label,()=>chapter.answer(a.id));(choices.querySelector('button')??close).focus();}
   else {menu=null;layer.hidden=true;chapter.pause(false);update();capture.focus();}
  }else if(packet.type==='chapter-state'){
   body.dataset.chapterHistory=String(chapter.save.history.length);body.dataset.chapterDecision=packet.state.decisions.tithe??'';saved.textContent='Сохранено';
   if(packet.transition||packet.state.finished){
    show('transition',packet.state.finished?'История завершена':'Наряд закрыт',packet.state.finished?'Решения внесены в личное дело.':'Грузовой подъёмник готов. Прогресс сохранён.');
    close.hidden=true;
    if(packet.transition&&NATIVE_HIVE_LAYOUTS[packet.transition])button('Следующая глава',()=>location.assign(nativeChapterUrl(packet.transition)));
    else if(packet.transition)paragraph.textContent='Прогресс сохранён у подъёмника. Следующая глава ещё не включена в эту сборку.';
    button('Главное меню',()=>location.assign('/xash/?atrium=1&story=1')); 
   }
   update();
  }else if(packet.type==='chapter-error'){feedback.textContent=packet.message;saved.textContent='Сохранение недоступно';}
 }});
 function journal(){const p=chapter.state.progress;show('journal','Личное дело',currentGoal());paragraph.textContent+='  •  '+p.credits+' кр.  •  '+p.xp+' ОП';const records=el('div','arrival-archive-ledger');for(const a of HIVE_CHAPTER_INDEX[layout.zoneId].actions.filter(a=>chapter.state.used[a.id]))records.append(el('p','', '✓ '+a.label));choices.append(records);close.focus();}
 function pause(){show('pause','Пауза','Наряд и решения сохраняются после каждого действия.');button('Продолжить',dismiss);button('Журнал',journal);button('Главное меню',()=>location.assign('/xash/?atrium=1&story=1'));close.focus();}
 const roster=actorRoster(layout),models=new Map(),fs=engine.em.FS,dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 const manifest=await fetch('/xash/avatars/manifest.json').then(r=>{if(!r.ok)throw Error('Нет моделей жителей');return r.json();});
 for(const style of new Set(roster.map(a=>a[0]))){const item=manifest.find(m=>m.style===style&&/^[a-f0-9]{20}$/.test(m.hash)&&m.file==='a_'+m.hash+'.mdl');if(!item)throw Error('Нет модели '+style);const raw=await fetch('/xash/avatars/'+item.file).then(r=>{if(!r.ok)throw Error('Нет модели '+style);return r.arrayBuffer();});const bytes=new Uint8Array(raw);const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');if(bytes.length>2**21||hash!==item.sha||String.fromCharCode(...bytes.slice(0,4))!=='IDST')throw Error('Модель не прошла контроль');fs.writeFile(dir+'/'+item.file,bytes);models.set(style,'a_'+item.hash);}
 const start=performance.now(),clocks=new Map();let last=0;
 function tick(now){if(!document.hidden&&now-last>=125){last=now;const s=(now-start)/1000;command('hive_begin');for(const [slot,[style,x,y,z,yaw,id]] of roster.entries()){const a=ambientActor(id,[x,y,z,yaw],s,{talking:modal===id,player:chapter.motion.current()});const clock=actorAnimation(id,a,s,clocks.get(id));clocks.set(id,clock);command('hive_actor '+[slot,models.get(style),fmt(a.x*36),fmt(-a.z*36),fmt(a.y*36),fmt(a.yaw*180/Math.PI-180),a.sequence,fmt(clock.phase),fmt(clock.rate)].join(' '));}command('hive_native_commit');body.dataset.chapterActors=String(roster.length);}requestAnimationFrame(tick);}
 document.addEventListener('pointerlockchange',()=>{const locked=document.pointerLockElement===canvas;command('hive_arrival_look '+(locked&&!menu&&!modal?'1':'0'));if(lockedBefore&&!locked&&!menu&&!modal)pause();lockedBefore=locked;update();});
 document.addEventListener('visibilitychange',()=>{if(document.hidden)release();});
 ready=true;body.dataset.chapterHistory=String(save.history.length);body.dataset.chapterReady='true';command('hive_arrival_look 0');update();requestAnimationFrame(tick);
 return {onEngineLine(line){if(chapter.observe(line))update();},handleKey(e){if(!ready||e.type!=='keydown'||e.repeat)return false;const code=e.code,keys=['KeyW','KeyA','KeyS','KeyD','Space','ShiftLeft','KeyE','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'];if(code==='Escape'){if(menu||modal)dismiss();else pause();return true;}if(menu||modal){if(code==='Tab')return cycleMenuFocus(panel,e.shiftKey);if(code==='KeyI'&&menu==='journal'){dismiss();return true;}if(e.target instanceof HTMLElement&&e.target.closest('button'))return false;return keys.includes(code);}if(code==='KeyI'||code==='KeyJ'){journal();return true;}if(document.pointerLockElement!==canvas)return keys.includes(code)&&!(e.target===capture&&code==='Space');if(code==='KeyE'){const r=chapter.request();if(r)command('hive_native_trace '+[r.token,...r.coordinates.map(fmt)].join(' '));return true;}return false;}};
}
