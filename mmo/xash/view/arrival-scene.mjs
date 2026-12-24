// Authored scene contract usable by production chapter runtimes. Camera
// samples must remain tied to the measured physical lift, not invented time.
export const ARRIVAL_INTRO=Object.freeze({
 id:'hive.atrium-vii.arrival-lift',version:1,
 timeoutMs:22000,dockHoldMs:1900,actorRefreshMs:250,liftPollMs:90,
 cues:Object.freeze({
  waiting:'Кабина грузового лифта · Ожидание швартовки',
  moving:'Грузовой лифт · Спуск на посадочную галерею VII',
  landed:'Громкоговоритель · Сектор VII. Граждане, приготовьте наряды.'
 }),
 skipLabel:'Пропустить вступление'
});
export class NativeLiftScene{
 constructor(spec,begin){
  if(!spec||typeof spec.id!=='string'||!Number.isFinite(begin)||
   !Number.isFinite(spec.timeoutMs)||!Number.isFinite(spec.dockHoldMs)||
   spec.dockHoldMs<=0||spec.timeoutMs<=spec.dockHoldMs)throw Error('Invalid scene contract');
  this.spec=spec;this.begin=begin;this.lastAt=begin;this.dockAt=null;this.result=null;
 }
 step(now,lift,{skip=false,liftStarted=false}={}){
  if(!Number.isFinite(now)||now<this.lastAt)throw Error('Non-monotonic scene clock');
  this.lastAt=now;
  if(this.result)return {result:this.result};
  if(skip){this.result='skipped';return {result:this.result,start:!liftStarted};}
  const start=Boolean(lift?.latest&&!liftStarted);
  let view=lift?.camera(now)??null,cue=this.spec.cues.waiting,brake=false;
  if(lift?.landed){
   if(this.dockAt===null){this.dockAt=now;brake=true;}
   cue=this.spec.cues.landed;
   view=lift.dockCamera((now-this.dockAt)/this.spec.dockHoldMs);
   if(now-this.dockAt>=this.spec.dockHoldMs)this.result='landed';
  }else if(lift?.movingObserved)cue=this.spec.cues.moving;
  // Never claim landing when telemetry did not reach its destination.
  if(!this.result&&now-this.begin>this.spec.timeoutMs)this.result='timeout';
  return {cue,view,start:start||this.result==='timeout'&&!liftStarted,brake,result:this.result};
 }
}
