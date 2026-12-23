// Production native prologue state machine. Interactions must be initiated
// from current engine pose and a matching trace, never a DOM button teleport.
// The existing Solo/CampaignWorld remains authoritative for the legacy map;
// this chapter reuses progression/item rules and canonical permit puzzle.
import layout from './atrium-layout.json' with {type:'json'};
import {ARRIVAL_WORLD,ARRIVAL_TARGETS as TARGETS,ARRIVAL_ITEMS as ITEM,ARRIVAL_APPROACHES as APPROACHES,ARRIVAL_SEAL_CASE as SEAL,ARRIVAL_AUDIT as AUDIT,rationRecord} from './arrival-content.mjs';
import {NativeMotionSample} from './native-motion.mjs';
import {SCALE} from './fps-view.mjs';
import {giveItem,removeItem,awardOnce} from './campaign-progress.mjs';
import {CAMPAIGN_DEFAULT} from './campaign-content.mjs';
export const ARRIVAL_SAVE_KEY='hive.arrival.v1';
const blank=()=>({stage:'arrival',items:{},reputation:{authority:0,residents:0},awards:{},decision:null,credits:0,xp:0,checkpoint:'arrival-landing',completed:false,legacyPermit:false,legacyRation:false});
const phases=['arrival','investigate','permit','complete'];
const safeStorage=()=>{try{return globalThis.localStorage||null;}catch{return null;}};
const copy=x=>JSON.parse(JSON.stringify(x));
const dist=(pose,t)=>Math.hypot(t.x-pose.x,t.y-pose.y,t.z-pose.z);
function validate(v,version=3){
 if(!v||!phases.includes(v.stage)||!v.items||!v.reputation||!v.awards||typeof v.completed!=='boolean')return false;
 const allowed=['entrySlip','permit','testimony','sealEvidence',...(version>=2?['auditReceipt']:[]),...(version>=3?['rationReceipt']:[])];
 if(Object.entries(v.items).some(([k,n])=>!allowed.includes(k)||n!==1))return false;
 if(version>=2&&typeof v.legacyPermit!=='boolean')return false;
 if(version>=2&&v.legacyPermit&&['arrival','investigate'].includes(v.stage))return false;
 if(version>=3){
  if(typeof v.legacyRation!=='boolean'||v.legacyRation&&(v.stage!=='complete'||v.items.rationReceipt))return false;
  if(['arrival','investigate'].includes(v.stage)&&v.items.rationReceipt)return false;
  if(v.stage==='complete'&&!v.items.rationReceipt&&!v.legacyRation)return false;
 }
 if(v.stage==='arrival')return !Object.keys(v.items).length&&!Object.keys(v.awards).length&&v.decision===null&&v.credits===0&&v.xp===0&&v.reputation.authority===0&&v.reputation.residents===0&&!v.completed&&v.checkpoint==='arrival-landing';
 if(v.stage==='investigate')return !!v.items.entrySlip&&!v.items.permit&&!Object.keys(v.awards).length&&v.decision===null&&v.credits===0&&v.xp===0&&v.reputation.authority===0&&v.reputation.residents===0&&!v.completed&&v.checkpoint==='arrival-landing';
 const a=APPROACHES.find(a=>a.id===v.decision);
 return !!a&&!!v.items[a.needs]&&(version===1||!!v.items.auditReceipt||v.legacyPermit===true)&&!!v.items.permit&&!v.items.entrySlip&&v.awards.permit===true&&Object.keys(v.awards).length===1&&v.credits===a.credits&&v.xp===a.xp&&v.reputation.authority===a.authority&&v.reputation.residents===a.residents&&v.completed===(v.stage==='complete')&&v.checkpoint===(v.completed?'service-passage':'checkpoint');
}
export function readArrivalSave(storage=safeStorage()){
 try{const raw=storage?.getItem(ARRIVAL_SAVE_KEY);if(!raw)return{status:'empty'};const a=JSON.parse(raw);
 if(![1,2,ARRIVAL_WORLD.version].includes(a.version)||a.worldId!==ARRIVAL_WORLD.worldId||a.zoneId!==ARRIVAL_WORLD.zoneId||!validate(a.progress,a.version)||typeof a.player?.name!=='string'||a.player.name.length>22||!a.player.appearance||typeof a.player.appearance!=='object')return{status:'invalid'};
 // Preserve already-earned permits and their rewards. Old unfinished
 // investigations retain the evidence they earned and get the new audit.
 if(a.version<3){
  const admitted=['permit','complete'].includes(a.progress.stage);
  return{status:'ready',save:{...a,version:ARRIVAL_WORLD.version,progress:{...a.progress,legacyPermit:a.version===1?admitted:a.progress.legacyPermit,legacyRation:a.progress.stage==='complete'}}};
 }
 return{status:'ready',save:a};
 }catch{return{status:'invalid'};}
}
export class ArrivalChapter{
 constructor(emit=()=>{},{storage=safeStorage()}={}){this.emit=emit;this.storage=storage;this.motion=new NativeMotionSample(layout.bounds);this.player=null;this.progress=blank();this.pending=null;this.modal=null;this.paused=false;this.seq=0;this.saveStatus='idle';}
 join({name='Странник',appearance=CAMPAIGN_DEFAULT,resume=false}={}){
  this.motion.clear();this.pending=null;this.modal=null;this.paused=false;
  if(resume){const s=readArrivalSave(this.storage);if(s.status!=='ready'){this.emit({type:'denied',message:'Сохранение недоступно. Начните заново.'});return false;}this.player=copy(s.save.player);this.progress=copy(s.save.progress);}
  else{this.player={name:String(name).trim().replace(/\s+/g,' ').slice(0,22)||'Странник',appearance:copy(appearance)};this.progress=blank();}
  if(this.progress.items.permit)this.emit({type:'arrival-native-effect',id:'hive_arrival_exit',open:true,restore:true});this.save();this.changed(resume?'Добро пожаловать обратно в Атриум VII.':'Сектор VII. Предъявите наряд регистратору.');return true;
 }
 save(){
  try{if(!this.storage||!this.player)throw Error('no storage');this.storage.setItem(ARRIVAL_SAVE_KEY,JSON.stringify({...ARRIVAL_WORLD,updatedAt:Date.now(),player:this.player,progress:this.progress}));this.saveStatus='saved';return true;}catch{this.saveStatus='unavailable';return false;}
 }
 snapshot(message=''){
  const p=this.progress;
  return {type:'arrival-state',...ARRIVAL_WORLD,stage:p.stage,items:Object.entries(p.items).map(([id,quantity])=>({id,quantity,...ITEM[id]})),reputation:{...p.reputation},credits:p.credits,xp:p.xp,decision:p.decision,flags:{permit:!!p.items.permit,rationReady:!!(p.items.rationReceipt||p.legacyRation),workerAdmitted:p.decision==='witness',auditReady:!!p.items.auditReceipt,hasEvidence:!!(p.items.testimony||p.items.sealEvidence)},completed:p.completed,checkpoint:p.checkpoint,message,saveStatus:this.saveStatus,targets:this.targets()};
 }
 changed(message){const p=this.snapshot(message);this.emit(p);return p;}
 targets(){
  const p=this.progress;if(p.stage==='arrival')return[TARGETS.clerk];
  if(p.stage==='investigate')return[TARGETS.clerk,TARGETS.worker,TARGETS.terminal,TARGETS.engineer,TARGETS.archive];
  if(p.stage==='permit')return p.items.rationReceipt?[TARGETS.ration,TARGETS.exit]:[TARGETS.ration];return[];
 }
 candidate(now=performance.now()){
  const pose=this.motion.current(now);if(!pose||!pose.grounded||this.paused||this.modal)return null;
  const eye=[pose.x,pose.eyeY,pose.z];
  const f=[Math.sin(pose.yaw)*Math.cos(pose.pitch),-Math.sin(pose.pitch),Math.cos(pose.yaw)*Math.cos(pose.pitch)];
  return this.targets().flatMap(t=>{
   if(Math.abs(pose.y-t.y)>.35||dist(pose,t)>t.range)return [];
   const delta=[t.x-eye[0],t.y+t.eye-eye[1],t.z-eye[2]],len=Math.hypot(...delta);
   const aim=delta.reduce((sum,v,i)=>sum+v*f[i],0)/Math.max(.01,len);
   return aim>=.63?[{...t,score:aim-len*.025}]:[];
  }).sort((a,b)=>b.score-a.score)[0]??null;
 }
 observeEngineLine(line,now=performance.now()){
  if(this.motion.observeEngineLine(line,now)){
   const pose=this.motion.current(now);
   if(this.modal&&pose&&dist(pose,this.modal.anchor)>.65)this.close('Отойдя от собеседника, вы завершили разговор.');
   return true;
  }
  const m=line.match(/(?:^|\s)HIVE_NATIVE_TRACE\s+(\d+)\s+([\d.]+)\s+(-?\d+)\s+(0|1)\s*$/);
  if(!m||!this.pending)return false;
  const [,token,fraction,,solid]=m,req=this.pending;this.pending=null;
  const pose=this.motion.current(now),candidate=this.candidate(now);
  if(token!==req.token||!pose||!candidate||candidate.id!==req.target.id||now<req.at||now-req.at>500||dist(pose,req.anchor)>.4||Number(fraction)<.995||solid==='1'){
   this.changed('Не удаётся взаимодействовать: цель закрыта или вы отошли.');return false;
  }
  return this.open(req.target,pose);
 }
 requestInteraction(now=performance.now()){
  if(!this.player||this.pending&&now-this.pending.at<500)return null;
  const target=this.candidate(now),anchor=this.motion.current(now);if(!target||!anchor)return null;
  const token=String(++this.seq);this.pending={target,anchor,token,at:now};
  return {type:'arrival-trace-request',token,coordinates:[target.x*SCALE,-target.z*SCALE,(target.y+target.eye)*SCALE]};
 }
 open(target,anchor){
  this.modal={id:target.id,anchor};const p=this.progress;let title,text,options=[];
  if(target.id==='clerk'){
   title='Регистратор VII';
   if(p.stage==='arrival'){text='Смена уже открыта. Реестр объявил наряды недействительными, и людей оставят без хлебных жетонов. Получите временный наряд. Нужна действительная печать или показание задержанного, а на верхнем сервисном ярусе — сверка времени в архивном терминале.';options=[{id:'accept',label:'Получить временный наряд'}];}
   else{
    text=p.items.auditReceipt?'Сверка принята. Расхождение устранили бы тихо, если оставить запись как есть. Или приложите показание Иво: он пройдёт, но за исправление придётся вычесть десять кредитов из вашего довольствия. Решайте.':'Без отметки сервисного узла я не имею права исправить реестр. Механик Рем на верхней галерее подскажет, как сверить архивный терминал: перейдите мост справа, поднимитесь по лестнице.';
    options=APPROACHES.map(a=>({id:a.id,label:a.label,detail:a.detail,disabled:!p.items[a.needs]||!p.items.auditReceipt}));
   }
  }else if(target.id==='worker'){title='Иво Грант';text='Я стоял здесь с первой сирены. Смена — в шесть, а отметку внесли в 06:14. Теперь меня считают опоздавшим: отберут пайку, а дочери сегодня нечего будет есть. Механик на верхнем ярусе слышал тот же сигнал. Запиши моё показание, если решишь не проходить в одиночку.';options=[{id:'listen',label:'Записать свидетельство'}];}
  else if(target.id==='terminal'){title=SEAL.title;text=SEAL.text;options=SEAL.options.map(o=>({...o}));}
  else if(target.id==='engineer'){
   title='Архивный механик Рем';
   text=p.items.auditReceipt?'Архив подписал сверку. Теперь у регистратора не получится списать всё на рабочих.':'Узел VII не подчиняется реестру. Видишь справа архивную консоль? Сначала найди время, когда счётчик отметил Иво, затем сравни его с регламентом и временем доставки. Без сверки сама печать ничего не доказывает.';
   options=[{id:'brief',label:'Проверю архив'}];
  }else if(target.id==='archive'){
   if(p.items.auditReceipt){title='Архив VII · сверка подписана';text='Запись сохранена. Отметка узла 06:03; доставка 06:14. Вернитесь к регистратору.';options=[{id:'archive-close',label:'Закрыть архив'}];}
   else{this.modal.auditStep=0;this.emitAudit();return true;}
  }else if(target.id==='ration'){
   this.modal.rationStep=p.items.rationReceipt?2:0;this.emitRation();return true;
  }else{
   title=p.decision==='witness'?'Проход VII · исправленная смена':'Проход VII · стандартный допуск';
   text=p.decision==='witness'?'Ворота открыты для Иво: ведомость подтверждает, что его паёк выдан. Теперь он может выйти к рабочему ярусу. Регистратор удержал десять кредитов за переоформление.':'Ворота пропустили только ваш наряд. Иво остался у реестра, ведомость показывает удержанный паёк. Система начислила полное довольствие за соблюдение процедуры.';
   options=[{id:'leave',label:'Продолжить'}];
  }
  this.emit({type:'arrival-modal',open:true,target:target.id,title,text,options});return true;
 }
 emitAudit(){
  const index=this.modal.auditStep,step=AUDIT.steps[index];
  this.emit({type:'arrival-modal',open:true,target:'archive',title:'АРХИВ VII · '+step.title,text:step.text,options:step.options,audit:{index,total:AUDIT.steps.length,rows:AUDIT.rows}});
 }
 emitRation(){
  const p=this.progress,i=this.modal.rationStep,record=rationRecord(p.decision,this.player.name),status=record.admitted?'Выдан':'Удержан';
  const base={type:'arrival-modal',open:true,target:'ration',ration:{index:i,total:2,rows:record.rows}};
  if(i===2){this.emit({...base,title:'ПАЁК VII · квитанция подписана',text:'Ваш наряд отмечен. Запись Иво: '+status.toLowerCase()+'. Списки изменить здесь нельзя.',options:[{id:'ration-close',label:'Закрыть ведомость'}]});return;}
  if(i===0){this.emit({...base,title:'ПАЁК VII · 01 / Получатель',text:'Предъявите пропуск и выберите собственную запись. Чужой паёк нельзя подписать своим нарядом.',options:[{id:'ration-self',label:'Мой наряд · '+this.player.name},{id:'ration-ivo',label:'Чужой наряд · Иво Грант'}]});return;}
  this.emit({...base,title:'ПАЁК VII · 02 / Итог ведомости',text:'Сверьте запись Иво с уже принятым решением у регистратора. Подпись фиксирует результат, но не меняет его.',options:[{id:'ration-witness',label:'Подписать: паёк Иво выдан'},{id:'ration-legal',label:'Подписать: паёк Иво удержан'}]});
 }
 close(message=''){this.modal=null;this.pending=null;this.emit({type:'arrival-modal',open:false});if(message)this.changed(message);}
 answer(option){
  const m=this.modal,p=this.progress;if(!m||this.paused||typeof option!=='string')return false;
  if(m.id==='clerk'&&p.stage==='arrival'&&option==='accept'){giveItem(p,'entrySlip');p.stage='investigate';}
  else if(m.id==='worker'&&p.stage==='investigate'&&option==='listen'){giveItem(p,'testimony');}
  else if(m.id==='terminal'&&p.stage==='investigate'){
   if(option!==SEAL.correct){this.emit({type:'arrival-feedback',message:'Убедитесь, что печать действительна и относится к сектору VII.'});return false;}
   giveItem(p,'sealEvidence');
  }else if(m.id==='engineer'&&p.stage==='investigate'&&option==='brief'){this.close();return true;}
  else if(m.id==='archive'&&p.stage==='investigate'){
   if(p.items.auditReceipt){if(option!=='archive-close')return false;this.close();return true;}
   const step=AUDIT.steps[m.auditStep];
   if(!step||option!==step.correct){this.emit({type:'arrival-feedback',message:step?.hint??'Откройте архив заново.'});return false;}
   if(m.auditStep<AUDIT.steps.length-1){m.auditStep++;this.emitAudit();return true;}
   giveItem(p,'auditReceipt');
  }else if(m.id==='clerk'&&p.stage==='investigate'){
   const a=APPROACHES.find(x=>x.id===option);if(!a||!p.items[a.needs]||!p.items.auditReceipt)return false;
   p.decision=a.id;giveItem(p,'permit');removeItem(p,'entrySlip');awardOnce(p,'permit',a);p.stage='permit';p.checkpoint='checkpoint';
   this.emit({type:'arrival-native-effect',id:'hive_arrival_exit',open:true}); 
  }else if(m.id==='ration'&&p.stage==='permit'){
   if(p.items.rationReceipt){if(option!=='ration-close')return false;this.close();return true;}
   if(m.rationStep===0){
    if(option!=='ration-self'){this.emit({type:'arrival-feedback',message:'Получатель должен соответствовать предъявленному наряду.'});return false;}
    m.rationStep=1;this.emitRation();return true;
   }
   if(m.rationStep!==1||option!=='ration-'+p.decision){this.emit({type:'arrival-feedback',message:'Сверьте строку Иво: система уже зафиксировала решение у регистратора.'});return false;}
   giveItem(p,'rationReceipt');
  }else if(m.id==='exit'&&p.stage==='permit'&&option==='leave'&&p.items.rationReceipt){p.completed=true;p.stage='complete';p.checkpoint='service-passage';}
  else return false;
  this.close();this.save();this.changed(p.stage==='permit'?(p.items.rationReceipt?'Квитанция подписана. Пройдите в служебный проход.':'Пропуск выдан. Сверьте ведомость пайков за воротами.'):p.stage==='complete'?'Прибытие завершено.':'Запись обновлена.');return true;
 }
 pause(value){this.paused=value===true;this.pending=null;}
}
