// R1.04 native visual witness, isolated from campaign state.
import {SHIFT_INTRO_DURATION,shiftIntroSample} from './shift-vii-intro.mjs';
import {actorRoster} from './zone-contract.mjs';
import {actorAnimation} from './arrival-ambient.mjs';
import {validateCastBytes} from './shift-cast-policy.mjs';
import {MOVE_KEYS,RELEASE_NATIVE_MOVEMENT} from './native-movement-profile.mjs';
import layout from './shift-vii-layout.json' with {type:'json'};
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
const fmt=n=>Number(n).toFixed(3);
export async function playShiftIntro(engine,canvas,{reduced=false,resume=false,artCast=false,readBytes=null}={}){
 const body=document.body,command=c=>engine.em.command(c),castStyles={clerk:'shift-clerk',worker:'shift-ivo','queue-witness':'shift-witness',engineer:'shift-rem',guard:'shift-guard','queue-resident':'shift-resident','ration-keeper':'shift-ration'},roster=actorRoster(layout).map(a=>artCast?[castStyles[a[5]],...a.slice(1)]:a),models=new Map(),clocks=new Map(),strides=new Map(),durations={},turnPolicies={},lastYaws=new Map(),fs=engine.em.FS,dir='/rodir/valve/models/hive';
 const release=()=>{command('hive_arrival_look 0');for(const c of RELEASE_NATIVE_MOVEMENT)command(c);if(document.pointerLockElement)document.exitPointerLock();};
 release();
 const base=artCast?'/xash/shift/cast/':'/xash/avatars/';
 const manifest=readBytes?JSON.parse(new TextDecoder().decode(await readBytes(base+'manifest.json'))):await fetch(base+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет моделей жителей');return r.json();});
 fs.mkdirTree(dir);
 const styles=[...new Set(roster.map(a=>a[0]))];
 for(let offset=0;offset<styles.length;offset+=4){
  const loaded=await Promise.all(styles.slice(offset,offset+4).map(async style=>{
   const item=manifest.find(m=>m.style===style&&/^[a-f0-9]{20}$/.test(m.hash)&&m.file==='a_'+m.hash+'.mdl');
   if(!item)throw Error('Нет модели '+style);
   const bytes=readBytes?await readBytes(base+item.file):new Uint8Array(await fetch(base+item.file).then(r=>{if(!r.ok)throw Error('Нет модели '+style);return r.arrayBuffer();}));
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
   if(hash!==item.sha)throw Error('Модель не прошла контроль');
   const policy=validateCastBytes(item,bytes,{artCast});
   return{style,item,bytes,policy};
  }));
  for(const {style,item,bytes,policy} of loaded){fs.writeFile(dir+'/'+item.file,bytes);models.set(style,'a_'+item.hash);if(artCast){strides.set(style,policy.stride);if(policy.durations){const actor=roster.find(a=>a[0]===style);durations[actor[5]]=policy.durations;}if(policy.turn){const actor=roster.find(a=>a[0]===style);turnPolicies[actor[5]]=policy.turn;}if(policy.weighted)body.dataset.shiftWeightedCast=(body.dataset.shiftWeightedCast||'')+style+':'+policy.stride+';';}}
 }

 function draw(sample,t){
  command('hive_begin');
  for(const [slot,[style,,,,,id]] of roster.entries()){
   const a={...sample.actors[id]};if(artCast){a.stride=strides.get(style);const prev=lastYaws.get(id),turn=prev!==undefined&&Math.abs(Math.atan2(Math.sin(a.yaw-prev),Math.cos(a.yaw-prev)))>.18;lastYaws.set(id,a.yaw);if(a.turn&&turnPolicies[id]&&a.speed===0)a.sequence=13;else if(Number.isInteger(a.speechSequence))a.sequence=a.speechSequence;else if(id==='engineer'&&a.state==='inspect'&&durations[id])a.sequence=10;else if(a.state==='work'||a.state==='inspect'||a.state==='serve')a.sequence=11;else if(a.state==='talk')a.sequence=12;else if(a.state==='sit-down')a.sequence=16;else if(a.state==='rest'&&id==='queue-resident')a.sequence=14;else if(a.state==='rise')a.sequence=15;else if(a.sequence===0&&turn)a.sequence=13;}if(durations[id])a.sequenceDuration=durations[id][a.sequence];const clock=actorAnimation(id,a,t/1000,clocks.get(id));if(artCast&&a.sequence===13&&a.turn&&turnPolicies[id]){clock.phase=Math.max(0,Math.min(.999,a.turn.phase));clock.rate=0;}if(artCast&&Number.isFinite(a.speechPhase)&&a.sequence===a.speechSequence){clock.phase=a.speechPhase;clock.rate=0;}if(artCast&&[15,16].includes(a.sequence)){const old=clocks.get(id),same=old?.sequence===a.sequence;clock.rate=0;clock.phase=id==='queue-resident'&&Number.isFinite(a.seatPhase)?a.seatPhase:(same?Math.min(.999,old.phase+Math.max(0,Math.min(.35,t/1000-old.seconds))/(a.sequenceDuration??.8)):0);}clocks.set(id,clock);
   command('hive_actor '+[slot,models.get(style),fmt(a.x*36),fmt(-a.z*36),fmt(a.y*36),fmt(a.yaw*180/Math.PI-(artCast?270:180)),a.sequence,fmt(clock.phase),fmt(clock.rate)].join(' '));
  }
  if(sample.view){command('hive_camera '+sample.view.map(fmt).join(' '));command('hive_commit');}else command('hive_native_commit');
  body.dataset.shiftIntroActors=String(roster.length);
 }
 const caption=el('div','arrival-intro-caption'),skip=el('button','arrival-skip','Пропустить вступление'),overlay=el('dialog','shift-intro-overlay');
 skip.type='button';skip.autofocus=true;overlay.setAttribute('aria-label','Вступление Смены VII');overlay.append(caption,skip);let cancelled=false;skip.onclick=()=>{cancelled=true;};overlay.addEventListener('cancel',e=>{e.preventDefault();cancelled=true;});let start=null,last=-Infinity,lastBeat=-1,count=0;
 body.dataset.shiftIntro='playing';
 const gate=e=>{if((MOVE_KEYS.includes(e.code)||e.code==='KeyE')&&!(e.code==='Space'&&e.target===skip)){e.preventDefault();e.stopImmediatePropagation();}};
 const mouseGate=e=>{if(!e.target.closest?.('.arrival-skip')){e.preventDefault();e.stopImmediatePropagation();}};
 for(const type of ['keydown','keyup'])window.addEventListener(type,gate,true);
 canvas.addEventListener('mousedown',mouseGate,true);
 const keepUnlocked=()=>{if(document.pointerLockElement)document.exitPointerLock();};document.addEventListener('pointerlockchange',keepUnlocked);
 body.classList.add('arrival-intro-active');
 const skipIntro=reduced||resume;
 if(!skipIntro){body.append(overlay);overlay.showModal();keepUnlocked();skip.focus();}
 let outcome=resume?'resumed':reduced?'reduced':'complete';
 try{
  // Native load receipts are emitted over multiple actual renderer frames.
  // Warm the already mounted opening scenery behind the existing dialog,
  // not in a second scene. The narrative clock begins only after reveal.
  const warm=artCast&&Number(body.dataset.shiftR18AuthorityCount)===3&&Number(body.dataset.shiftLoreCount)>0;
  if(!skipIntro&&warm){
   body.dataset.shiftIntro='warming';body.dataset.shiftIntroWarmup='pending';overlay.style.background='#111b20';caption.textContent='Подготовка сцены…';
   const expected=[...models.values(),'shift_hero_clerk','hive_r18_authority_entry','hive_r18_authority_plaza','hive_r18_authority_registrar','hive_aquila_large','hive_aquila_gantry','hive_banner','hive_decree','hive_reliquary'].map(id=>'HIVE_ACTOR_LOADED models/hive/'+id+'.mdl');
   const warmStart=performance.now();let settled=0;draw(shiftIntroSample(0,{turnPolicies}),0);
   const result=await new Promise(resolve=>{function ready(now){
    if(cancelled||document.hidden){resolve(cancelled?'skipped':'interrupted');return;}
    const log=document.getElementById('log')?.textContent||'',all=expected.every(q=>log.includes(q));
    if(all&&++settled>=3){resolve('ready');return;}
    if(now-warmStart>=12000){resolve('timeout');return;}
    requestAnimationFrame(ready);
   }requestAnimationFrame(ready);});
   body.dataset.shiftIntroWarmup=result;body.dataset.shiftIntroWarmupMs=String(Math.round(performance.now()-warmStart));overlay.style.removeProperty('background');caption.textContent='';
   if(result==='skipped'||result==='interrupted')outcome=result;
  }else body.dataset.shiftIntroWarmup='bypassed';
  if(!skipIntro&&!cancelled&&!document.hidden){body.dataset.shiftIntro='playing';outcome=await new Promise(resolve=>{function frame(now){
   if(start===null)start=now;const t=now-start;
   if(cancelled||document.hidden||t>=SHIFT_INTRO_DURATION){resolve(cancelled?'skipped':document.hidden?'interrupted':'complete');return;}
   const sample=shiftIntroSample(t,{turnPolicies});if(lastBeat!==sample.beat){caption.textContent=sample.caption;body.dataset.shiftIntroBeat=String(sample.beat);}
   if(lastBeat!==sample.beat||now-last>=80){draw(sample,t);last=now;lastBeat=sample.beat;}else command('hive_arrival_camera '+sample.view.map(fmt).join(' '));
   body.dataset.shiftIntroSamples=String(++count);requestAnimationFrame(frame);
  }requestAnimationFrame(frame);});}else if(!skipIntro){outcome=cancelled?'skipped':'interrupted';}
 }finally{
  const final=shiftIntroSample(SHIFT_INTRO_DURATION,{skip:true});draw(final,SHIFT_INTRO_DURATION);release();
  for(const type of ['keydown','keyup'])window.removeEventListener(type,gate,true);
  canvas.removeEventListener('mousedown',mouseGate,true);document.removeEventListener('pointerlockchange',keepUnlocked);if(overlay.open)overlay.close();overlay.remove();body.classList.remove('arrival-intro-active');
  body.dataset.shiftIntro=outcome;body.dataset.shiftIntroGoal=final.goal;document.getElementById('status').textContent=final.goal;
 }
 body.dataset.shiftCastArt=String(artCast);return {outcome,draw,artCast,turnPolicies,durations};
}
