// Offline transport with the original Hive rules. The server transport remains untouched.
import world from '../../client/world.json' with {type:'json'};
import data from './solo-data.json' with {type:'json'};
const {quests,npcs,questRange,npcRange}=data, obstacles=[...world.buildings,...world.barriers,...(world.props||[])];
const clear=(x,z)=>Math.abs(x)<=world.size/2-.45&&Math.abs(z)<=world.size/2-.45&&obstacles.every(([bx,bz,w,d])=>Math.abs(x-bx)>w/2+.45||Math.abs(z-bz)>d/2+.45);
const targetID=(q,s)=>'contract-'+(q+1)+':'+(s+1);
const roster=()=>({type:'npcs',range:npcRange,npcs:Object.entries(npcs).map(([id,{name,role,x,z,yaw,style}])=>({id,name,role,x,z,yaw,style}))});
export class SoloWorld {
 constructor(emit){this.emit=emit;this.player=null;}
 createPlayer({name,appearance,color='amber'}){
  const [x,z]=world.spawn;
  return {id:'solo',name:((typeof name==='string'?name:'').trim().replace(/\s+/g,' ').slice(0,22)||'Странник'),color,x,z,y:0,vy:0,yaw:0,pose:'idle',move:[0,0],running:false,kneeling:false,jumpPending:false,appearance,quest:0,step:0,credits:0,xp:0};
 }
 join(options){
  this.player=this.createPlayer(options);
  this.emit({type:'welcome',id:'solo',tick:.05});this.emit(this.snapshot('Вокс-узел префекта ждёт вас.'));this.emit(roster());this.state();
 }
 snapshot(message='',ok=true){
  const p=this.player, q=p.quest,s=p.step,source=quests[q]?.steps[s];
  const target=source?{id:targetID(q,s),range:questRange,...Object.fromEntries(['action','detail','name','x','z','kind'].map(k=>[k,source[k]]))}:null;
  return {type:'quest',ok,message,credits:p.credits,xp:p.xp,completed:q,total:quests.length,target,journal:quests.map((item,i)=>({...Object.fromEntries(['title','description','credits','xp'].map(k=>[k,item[k]])),status:i<q?'done':i===q?'active':'locked',steps:item.steps.map(({detail},j)=>({detail,status:i<q||i===q&&j<s?'done':i===q&&j===s?'active':'pending'}))}))};
 }
 quest(target){
  const p=this.player,q=quests[p.quest],s=q?.steps[p.step];
  if(!s)return this.snapshot('Все поручения сектора уже выполнены.',false);
  if(target!==targetID(p.quest,p.step))return this.snapshot('Эта цель больше не актуальна. Следуйте журналу поручений.',false);
  if(p.y>.3||Math.hypot(p.x-s.x,p.z-s.z)>questRange)return this.snapshot('Подойдите к цели вплотную и встаньте на землю.',false);
  p.step++;let message=s.response;
  if(p.step===q.steps.length){p.credits+=q.credits;p.xp+=q.xp;p.quest++;p.step=0;message+='  +'+q.credits+' кр.  ·  +'+q.xp+' опыта';}
  return this.snapshot(message);
 }
 dialogue(id,choice){
  const p=this.player,n=typeof id==='string'&&Object.hasOwn(npcs,id)?npcs[id]:null,error=message=>({type:'npc-dialogue',ok:false,message});
  if(!n)return error('Здесь нет такого собеседника.');
  if(p.y>.3||Math.hypot(p.x-n.x,p.z-n.z)>npcRange)return error('Подойдите к собеседнику ближе и встаньте на землю.');
  let message=n.greeting;
  if(choice!=null){
   if(typeof choice!=='string'||!Object.hasOwn(n.choices,choice))return error('Такого вопроса нет.');
   if(id==='prefect'&&choice==='quests'){
    const q=quests[p.quest];
    message=q?q.title+'. '+q.steps[p.step].detail+' Следуйте к золотому маркеру. Нажмите F для взаимодействия; J открывает журнал.':'Все три поручения исполнены. Сектор снова стабилен. Вы свободны, гражданин.';
   }else message=n.choices[choice][1];
  }
  return {type:'npc-dialogue',ok:true,id,name:n.name,role:n.role,message,choices:Object.entries(n.choices).map(([id,[label]])=>({id,label}))};
 }
 receive(d){
  if(d.type==='join'&&!this.player){this.join(d);return;}
  const p=this.player;if(!p)return;
  if(d.type==='move'&&[d.dx,d.dz].every(n=>Number.isFinite(n)&&Math.abs(n)<=1)){p.move=[d.dx,d.dz];p.running=d.run===true;if(Math.abs(d.dx)+Math.abs(d.dz)>.01)p.kneeling=false;}
  else if(d.type==='action'&&p.y<=.001){
   if(d.action==='jump'&&!p.kneeling)p.jumpPending=true;
   if(d.action==='kneel'){p.kneeling=!p.kneeling;p.move=[0,0];}
  }else if(d.type==='quest')this.emit(this.quest(d.target));
  else if(d.type==='npc')this.emit(this.dialogue(d.id,d.choice));
 }
 canOccupy(x,z){return clear(x,z);}
 tick(dt=.05){
  const p=this.player;if(!p)return;
  let [dx,dz]=p.move;const norm=Math.max(1,Math.hypot(dx,dz));dx/=norm;dz/=norm;
  if(p.kneeling)dx=dz=0;if(Math.hypot(dx,dz)>.01)p.yaw=Math.atan2(dx,dz);
  let {x,z}=p;const speed=p.running?7:4.2;
  if(this.canOccupy(x+dx*speed*dt,z))x+=dx*speed*dt;if(this.canOccupy(x,z+dz*speed*dt))z+=dz*speed*dt;
  const moved=Math.hypot(x-p.x,z-p.z)>.001;p.x=x;p.z=z;
  if(p.jumpPending&&p.y<=.001&&!p.kneeling)p.vy=5.4;p.jumpPending=false;
  if(p.y>0||p.vy>0){p.vy-=15*dt;p.y+=p.vy*dt;if(p.y<=0)p.y=p.vy=0;}
  p.pose=p.y>0?'jump':p.kneeling?'kneel':moved?(p.running?'run':'walk'):'idle';this.state();
 }
 state(){const p=this.player;this.emit({type:'state',players:[Object.fromEntries(['id','name','color','x','z','yaw','y','pose','appearance'].map(k=>[k,p[k]]))]});}
}
export class SoloSocket extends EventTarget {
 constructor(){
  super();this.readyState=0;this.core=new (this.constructor.World??SoloWorld)(packet=>{if(this.readyState===1)this.dispatchEvent(new MessageEvent('message',{data:JSON.stringify(packet)}));});
  queueMicrotask(()=>{if(this.readyState!==0)return;this.readyState=1;this.dispatchEvent(new Event('open'));this.timer=setInterval(()=>this.core.tick(),50);});
 }
 send(raw){if(this.readyState===1){try{this.core.receive(JSON.parse(raw));}catch(e){console.error('Solo session',e);}}}
 close(){clearInterval(this.timer);this.readyState=3;this.dispatchEvent(new Event('close'));}
}
