// R44 Vox repair team: fixed source-pinned existing weighted worker; native presentation only.
// This module cannot write a save, grant a reward, choose an action or move the player.
const VOX44_EAST=-9, VOX44_WEST=-12, VOX44_Y=3, VOX44_Z=-17;
const VOX44_PI=Math.PI, VOX44_SPEED=.92, VOX44_EPS=1e-8;
const VOX44_PIN=Object.freeze({
 uri:'/xash/worlds/hive/epilogue/r37b/a_9cd1cb548d4f016be588.mdl',
 manifest:'/xash/worlds/hive/epilogue/r37b/manifest.json',manifestSHA:'3fbd1a563db8da85fb3d779d8fd459e62f26cb66afa2d0df849422163b5559cb',
 sha:'9cd1cb548d4f016be588771ad479468cdbc6c3d39246d453110bd47ae90f833b',bytes:1451876,
 sourceSHA:'296213445ffb004b9f9a3319bee24f5a39b4ff03c33ac448b366e6373db6a130',file:'a_9cd1cb548d4f016be588.mdl',draw:[2348,5330,3738,1132]
});
const vox44Need=(ok)=>{if(!ok)throw Error('Не удалось проверить ремонтную смену');};
const vox44Has=(s,id)=>s?.used?.[id]===true;
const vox44Rank={fault:0,await:1,verified:2};
export function voxR44Phase(s){
 if(s?.chapter!=='vox'||s.finished||!s.used||typeof s.used!=='object')return null;
 const open=vox44Has(s,'open-vox'),diag=vox44Has(s,'diagnose-vox'),module=vox44Has(s,'take-module'),repair=vox44Has(s,'repair-vox'),signal=vox44Has(s,'check-signal'),decision=s.decisions?.vox;
 if((diag||module)&&!open||repair&&(!open||!diag||!module)||signal&&!repair||decision!=null&&!['official','truth'].includes(decision)||decision!=null&&!signal)return null;
 return signal?'verified':repair?'await':'fault';
}
// Derive only two presentation positions in the runtime copy; the authored layout, route, journal, native BSP are unchanged.
export function voxR44Layout(l){
 if(l?.zoneId!=='vox')return l;
 vox44Need(l.map==='hive_vox'&&l.unitsPerMeter===36&&l.actors?.length===4&&l.actors[3]?.id==='tech'&&l.actors[3].style==='worker'&&JSON.stringify(l.actors[3].position)==='[-12,3,-17]'&&l.interactions?.every(t=>!['tech-east','tech-west'].includes(t.id))&&l.zones?.some(z=>z.id==='relay-upper'&&z.level===VOX44_Y&&z.x[0]<=VOX44_WEST&&z.x[1]>=VOX44_EAST&&z.z[0]<=VOX44_Z&&z.z[1]>=VOX44_Z));
 return {...l,interactions:[...l.interactions,{id:'tech-east',position:[VOX44_EAST,VOX44_Y,VOX44_Z],area:'relay-upper'},{id:'tech-west',position:[VOX44_WEST,VOX44_Y,VOX44_Z],area:'relay-upper'}]};
}
export function voxR44Presentation(s,p){
 const phase=voxR44Phase(s);if(!phase)return [];
 const result=[];
 if(vox44Has(s,'open-vox'))result.push({id:'sigma',description:'Уточнить состояние ремонтной смены'});
 if(s.decisions?.vox)result.push({id:'report',description:'Уточнить содержание принятого доклада'});
 if(p?.settled&&p.phaseState===phase&&p.seq===0&&p.y===VOX44_Y&&p.z===VOX44_Z){
  if(phase==='await'&&p.x===VOX44_EAST)result.push({id:'tech-east',description:'Уточнить состояние линии'});
  if(phase==='verified'&&p.x===VOX44_WEST)result.push({id:'tech-west',description:'Уточнить результат проверки'});
 }
 return result;
}
export function voxR44Dialogue(s,id){
 const phase=voxR44Phase(s);if(!phase)return null;
 if(id==='tech-east'&&phase==='await')return {title:'Дежурный верхнего яруса',text:'«Питание восстановлено по наряду. Контрольный ответ ещё не подтверждён; проверь пакет на ретрансляторе сам. Пока мы не можем закрыть эту строку.»'};
 if(id==='tech-west'&&phase==='verified')return {title:'Дежурный верхнего яруса',text:'«Контрольный ответ VII-24 внесён в наряд. Можно передать доклад. Дополнительная калибровка только если она доступна тебе по наряду.»'};
 if(id==='sigma'&&vox44Has(s,'open-vox')){
  const t=s.decisions?.vox==='truth'?'Показания людей включены в доклад. Запись об ответе остаётся в наряде.':s.decisions?.vox==='official'?'Официальная часть закрыта. Показания о задержке не включены в переданный доклад.':phase==='verified'?'Контрольный ответ VII-24 подтверждён. Теперь передай доклад префекту.':phase==='await'?'Питание, стабилизация и вокс восстановлены. Дежурный на верхнем ярусе ожидает подтверждённый контрольный ответ.':vox44Has(s,'diagnose-vox')?'Диагноз записан: первичный сбой питания. Проверь резерв и подтверди восстановление линии у распределителя.':'Показания, резерв и контрольный ответ — три разные проверки. Сначала осмотри диагностический пульт.';
  return {title:'Сигма · техник',text:'«'+t+'»'};
 }
 if(id==='report'&&s.decisions?.vox)return {title:'Дежурный префект',text:s.decisions.vox==='truth'?'Доклад с показаниями принят. Сведения о задержке ремонтных работ внесены в дело.':'Официальный доклад принят. Неисправность и контрольный ответ зарегистрированы; показания о задержке не переданы.'};
 return null;
}
const vox44Delta=(to,from)=>((to-from+3*VOX44_PI)%(2*VOX44_PI)+2*VOX44_PI)%(2*VOX44_PI)-VOX44_PI;
const vox44Face=(dx,dz)=>Math.atan2(-dz,dx)+VOX44_PI;
const vox44Sample=(v,u)=>{const p=Math.min(1,Math.max(0,u))*(v.length-1),i=Math.floor(p);return v[i]+(v[Math.min(v.length-1,i+1)]-v[i])*(p-i);};
const vox44EndYaw=x=>x===VOX44_EAST?VOX44_PI:0;
const vox44SameDeck=p=>p&&[p.x,p.y,p.z].every(Number.isFinite)&&p.y>=2.65&&p.y<=4.6;
export function createVoxR44Motion(policy,state){
 vox44Need(policy?.stride===1&&policy.durations?.length===17&&[0,1,4,5,6,7,13].every(i=>policy.durations[i]>0&&Array.isArray(policy.profiles[i]?.distance)&&Array.isArray(policy.profiles[i]?.heading)));
 const first=voxR44Phase(state);vox44Need(first!==null);
 let phaseState=first,x=first==='await'?VOX44_EAST:VOX44_WEST,yaw=first==='await'?VOX44_PI:first==='verified'?0:VOX44_PI,dir=first==='await'?1:first==='verified'?-1:1,progress=first==='fault'?0:3;
 let mode=first==='fault'?'rest':'service',age=0,clock=0,distance=0,walkPhase=0,seq=0,nextLaunch=4,stopPending=false,waiting=false,quarters=0,turnStart=0,turnSign=1,metres=0,last=null,prior=null;
 const idle=()=>((age+.61)/policy.durations[0])%1;
 const pose=(i,u,rate=0,label=mode)=>({id:'tech',slot:3,x,y:VOX44_Y,z:VOX44_Z,yaw,seq:i,phase:Math.max(0,Math.min(.999999,u)),rate,mode:label,phaseState,metres,progress,settled:(label==='service'&&i===0&&(phaseState==='await'&&x===VOX44_EAST||phaseState==='verified'&&x===VOX44_WEST)&&Math.abs(vox44Delta(vox44EndYaw(x),yaw))<1e-5)});
 const wanted=()=>phaseState==='await'?VOX44_EAST:phaseState==='verified'?VOX44_WEST:null;
 function advance(d){const endpoint=dir>0?VOX44_EAST:VOX44_WEST;const m=Math.min(Math.max(0,d),Math.abs(endpoint-x));x+=dir*m;metres+=m;progress+=m;if(Math.abs(x-endpoint)<VOX44_EPS)x=endpoint;}
 const start=(i,label)=>{seq=i;mode=label;clock=0;distance=0;};
 const beginWalk=()=>{mode='walk';clock=0;distance=0;};
 const beginBrake=()=>start(walkPhase>.25?5:7,'brake');
 const beginTurn=(label,sign)=>{mode=label;clock=0;turnStart=yaw;turnSign=sign;};
 const turnPose=(dt)=>{const clip=policy.profiles[13],duration=policy.durations[13];clock=Math.min(duration,clock+dt);const u=clock/duration;const delta=turnSign>0?vox44Sample(clip.heading,u):90-vox44Sample(clip.heading,1-u);yaw=turnStart+turnSign*delta*VOX44_PI/180;const p=pose(13,turnSign>0?u:1-u);if(u>=1){yaw=turnStart+turnSign*VOX44_PI/2;return [p,true];}return [p,false];};
 function step(dt,player,talking){
  const same=vox44SameDeck(player),dx=same?player.x-x:Infinity,dz=same?player.z-VOX44_Z:Infinity,range=Math.hypot(dx,dz);
  const after=waiting?1.57:1.28;waiting=range<after||(same&&dir*dx>0&&dir*dx<(waiting?2.45:2.20)&&Math.abs(dz)<.86);
  const hold=(label='yield')=>pose(0,idle(),0,label);
  if(mode==='service'){
   if(wanted()!==x){
    // A real committed later stage requests the opposite station. Finish full planted turnaround at anchor.
    if(waiting)return hold('service-wait');const back=vox44Delta(vox44EndYaw(x),yaw);if(Math.abs(back)>1e-5){beginTurn('focus-quarter',Math.sign(back));return pose(13,turnSign>0?0:.999999);}quarters=0;beginTurn('quarter',1);return pose(13,0);
   }
   const serviceYaw=vox44EndYaw(x),focus=talking&&same&&range>.25&&range<4.2?vox44Face(dx,dz):serviceYaw,angle=vox44Delta(focus,yaw);
   if(talking&&Math.abs(angle)>.94||!talking&&Math.abs(angle)>1e-5){beginTurn('focus-quarter',Math.sign(angle));return pose(13,turnSign>0?0:.999999);}
   return pose(0,idle(),0,talking?'service-talk':'service');
  }
  if(mode==='focus-quarter'){
   const [p,done]=turnPose(dt);if(done){mode='service';clock=0;}return p;
  }
  if(mode==='rest'){
   if(waiting)return hold();clock+=dt;if(clock<.72)return pose(0,idle());
   stopPending=false;walkPhase=nextLaunch===6?.5:0;start(nextLaunch,'launch');return pose(seq,0);
  }
  if(mode==='launch'||mode==='brake'){
   if(waiting)stopPending=true;
   const was=mode,i=seq,clip=policy.profiles[i],duration=policy.durations[i];clock=Math.min(duration,clock+dt);const u=clock/duration,d=vox44Sample(clip.distance,u);advance(d-distance);distance=d;
   const p=pose(i,u);if(u>=1){if(was==='launch'){if(stopPending||3-progress<=.25+VOX44_EPS)beginBrake();else beginWalk();}else{nextLaunch=i===5?6:4;clock=0;if(3-progress<=VOX44_EPS){x=dir>0?VOX44_EAST:VOX44_WEST;progress=3;mode='landing';quarters=0;}else{mode='rest';stopPending=false;}}}return p;
  }
  if(mode==='walk'){
   if(waiting)stopPending=true;const d=Math.min(.5-distance,VOX44_SPEED*dt);distance+=d;advance(d);const u=(walkPhase+distance)%1,endpoint=.5-distance<=VOX44_EPS,brake=endpoint&&(stopPending||3-progress<=.25+VOX44_EPS);const p=pose(1,u,brake?0:Math.min(VOX44_SPEED,Math.max(0,.5-distance)/.15||VOX44_SPEED));if(endpoint){walkPhase=(walkPhase+.5)%1;if(brake)beginBrake();else beginWalk();}return p;
  }
  if(mode==='landing'){
   if(wanted()===x){mode='service';clock=0;return pose(0,idle(),0,'service');}
   if(waiting)return hold();clock+=dt;if(clock<.84)return pose(0,idle());beginTurn('quarter',1);return pose(13,0);
  }
  if(mode==='quarter-pending'){
   if(waiting)return hold('yield-turn');beginTurn('quarter',1);return pose(13,0);
  }
  if(mode==='quarter'){
   const [p,done]=turnPose(dt);if(done){if(++quarters===1)mode='quarter-pending';else{dir*=-1;progress=0;mode='rest';clock=0;}}return p;
  }
  throw Error('Неверное состояние ремонтной смены');
 }
 function tick(now,{state:s,player=null,talking=false,paused=false}={}){
  vox44Need(Number.isFinite(now)&&now>=0&&(!player||[player.x,player.y,player.z].every(Number.isFinite)));
  if(last!==null&&now<last&&prior)return {...prior,rate:0,staleFrame:true};
  const phase=voxR44Phase(s),gap=last===null?0:now-last;last=now;
  if(!phase||vox44Rank[phase]<vox44Rank[phaseState])return prior?{...prior,rate:0,settled:false,invalidState:true}:pose(0,0,0,'invalid-state');
  if(phase!==phaseState){phaseState=phase;}
  if(prior&&(paused||gap>350||gap===0)){if(paused)last=null;return {...prior,phaseState,rate:0,settled:prior.phaseState===phaseState&&prior.settled};}
  const dt=Math.min(gap,160)/1000;age+=dt;prior=step(dt,player,talking);return prior;
 }
 tick.freeze=()=>{last=null;};return tick;
}
const vox44Digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
export function validateVoxR44(item,bytes){
 const P=VOX44_PIN;vox44Need(item.style==='tithe-worker-late37b'&&item.sourceStyle==='tithe-worker'&&item.sourceSHA===P.sourceSHA&&item.file===P.file&&item.hash===P.sha.slice(0,20)&&item.sha===P.sha&&item.bytes===bytes.length&&item.bytes===P.bytes&&item.bones===80&&item.sequences===17&&item.stride===1&&JSON.stringify(item.draw)===JSON.stringify(P.draw));
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),i=n=>v.getInt32(n,true),f=n=>v.getFloat32(n,true);vox44Need(String.fromCharCode(...bytes.slice(0,4))==='IDST'&&i(4)===10&&i(72)===bytes.length&&v.getUint32(136,true)===0xc0000000&&i(140)===80&&i(164)===17&&i(172)===1&&i(204)===P.draw.length&&bytes.length<=2**21);
 for(const [j,limit] of P.draw.entries()){
  const bp=i(208)+j*76,m=i(bp+72);vox44Need(i(bp+64)===1&&i(bp+68)===1&&i(m+80)>0&&i(m+80)<=16384);let count=0;
  for(let k=0;k<i(m+72);k++){const mesh=i(m+76)+k*20;let p=i(mesh+4),tris=0;for(;;){vox44Need(p>=244&&p+2<=bytes.length);const n=Math.abs(v.getInt16(p,true));p+=2;if(!n)break;count+=n;tris+=n-2;p+=8*n;vox44Need(n>=3&&count<=16384&&p<bytes.length);}vox44Need(i(mesh)===tris);}vox44Need(count===limit);
 }
 const offs=i(168);vox44Need(offs>=244&&offs+17*176<=bytes.length);const durations=Array.from({length:17},(_,j)=>{const p=offs+176*j,n=i(p+56),fps=f(p+32);vox44Need(n>=2&&fps>=1&&fps<=120&&(n-1)/fps<=30);return(n-1)/fps;});
 const clips={0:'idle',1:'walk',4:'launch',5:'brake',6:'launch-r',7:'brake-r',13:'turn'};vox44Need(Object.keys(item.clips).length===7&&Object.keys(item.profiles).length===7);
 for(const [j,label] of Object.entries(clips)){const p=offs+176*Number(j),m=item.clips[j],q=item.profiles[j],name=String.fromCharCode(...bytes.slice(p,p+32)).split('\0')[0];vox44Need(m.name===label&&name===label&&m.frames===i(p+56)&&Math.abs(m.fps-f(p+32))<.00001&&i(p+124)>0&&i(p+124)<bytes.length&&i(p+36)===(['0','1'].includes(j)?1:0));for(const key of ['distance','heading'])vox44Need(Array.isArray(q[key])&&q[key].length===m.frames&&q[key][0]===0&&q[key].every((x,k)=>Number.isFinite(x)&&(k===0||x+1e-8>=q[key][k-1])));vox44Need(Math.abs(q.distance.at(-1)-(j==='1'?1:['4','5','6','7'].includes(j)?.25:0))<1e-8&&Math.abs(q.heading.at(-1)-(j==='13'?90:0))<1e-8);}
 return {stride:1,durations,profiles:item.profiles};
}
export async function prepareVoxR44(zone,roster,state,fetcher=fetch){
 if(zone!=='vox')return null;
 const p=roster?.[3];vox44Need(roster.length===4&&p?.[0]==='worker'&&p[1]===VOX44_WEST&&p[2]===VOX44_Y&&p[3]===VOX44_Z&&p[5]==='tech'&&Number.isFinite(p[4])&&roster.filter(x=>x[5]==='tech').length===1&&voxR44Phase(state));
 const P=VOX44_PIN;async function read(uri,sha){const r=await fetcher(uri,{redirect:'error'});vox44Need(r.ok&&!r.redirected);const bytes=new Uint8Array(await r.arrayBuffer());vox44Need(await vox44Digest(bytes)===sha);return bytes;}
 const manifest=JSON.parse(new TextDecoder().decode(await read(P.manifest,P.manifestSHA)));vox44Need(manifest.version===1&&manifest.id==='r37b'&&manifest.models.length===3);const item=manifest.models.filter(x=>x.style==='tithe-worker-late37b');vox44Need(item.length===1);const bytes=await read(P.uri,P.sha),policy=validateVoxR44(item[0],bytes);
 return (fs,command)=>{fs.writeFile('/rodir/valve/models/hive/'+P.file,bytes);const tick=createVoxR44Motion(policy,state),model='a_'+P.sha.slice(0,20);let lastPose=null;
 const probe=globalThis.__HIVE_R44_OBSERVER__===true&&['localhost','127.0.0.1'].includes(globalThis.location?.hostname);if(probe)command('hive_npc_probe 1');
 const submit=(slot,now,current,player,talking,paused)=>{if(slot!==3)return false;const a=tick(now,{state:current,player,talking,paused});lastPose=a;const y=(a.yaw*180/Math.PI-270)%360;command('hive_actor '+[slot,model,(a.x*36).toFixed(4),(-a.z*36).toFixed(4),(a.y*36).toFixed(4),y.toFixed(4),a.seq,a.phase.toFixed(6),a.rate.toFixed(6)].join(' '));if(probe)console.debug('R44_SAMPLE '+JSON.stringify({...a,now,model,nativeYaw:y}));return true;};
 return {submit,freeze:tick.freeze,snapshot:()=>lastPose?{...lastPose}:null};};
}
