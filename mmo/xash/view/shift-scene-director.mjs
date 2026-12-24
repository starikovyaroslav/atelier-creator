// R4.02: camera-only, committed-outcome presentation. The player hull,
// quest ledger and native gate are never changed by this module.
const shot=(at,eye,look,caption,actor=null)=>({at,eye,look,caption,actor});
const acts={
 legal:[
  shot(0,[0,1.8,4.7],[0,1.48,2],'РЕГИСТРАТОР · Ваш наряд закрыт. Следующий.','clerk'),
  shot(2350,[-2.7,1.85,11.2],[-4.8,1.48,9],'ИВО · А моё имя?.. Ладно. Я подожду.','worker'),
  shot(4850,[0,2.2,-2.9],[0,1.45,-8.2],'Проход открыт. В реестре осталась одна пустая строка.'),
  {at:6900,caption:'К окну пайка.'}],
 witness:[
  shot(0,[0,1.8,4.7],[0,1.48,2],'РЕГИСТРАТОР · Исключение записано. Под вашим именем.','clerk'),
  shot(2350,[-2.7,1.85,11.2],[-4.8,1.48,9],'ИВО · Моё имя? Оно там есть?','worker'),
  shot(4850,[0,2.2,-2.9],[0,1.45,-8.2],'Проход открыт для обоих.'),
  {at:6900,caption:'К окну пайка.'}],
 ration:[
  shot(0,[-4,1.9,-12.4],[-4,1.35,-15.7],'РАЗДАЧА · Отметка принята.'),
  shot(1550,[0,2.1,-18],[0,1.9,-26.5],'Дальше — следующая смена.'),
  {at:3300,caption:'Пройдите к выходу.'}]
};
export function createShiftScene(kind,state,{gateNative=false}={}){
 if(!state||!gateNative||!state.decision||!acts[kind]||kind!=='ration'&&kind!==state.decision||kind==='ration'&&!state.used?.ration)return null;
 const beats=acts[kind],duration=beats.at(-1).at;
 return {id:'shift-consequence-'+kind,kind,duration,sample(ms,actors=[]){
  if(!Number.isFinite(ms)||ms>=duration)return{done:true,view:null,caption:beats.at(-1).caption,index:beats.length-1};
  const t=Math.max(0,ms);let index=0;while(index+1<beats.length&&t>=beats[index+1].at)index++;
  const a=beats[index],eye=a.eye,subject=a.actor&&actors.find(v=>v.id===a.actor);
  // Fixed physical camera placements, cuts between shots; only aim at an
  // actor if they remain in the local open framing volume.
  const look=subject&&Math.abs(subject.y)<.25&&Math.hypot(subject.x-a.look[0],subject.z-a.look[2])<3.2?[subject.x,subject.y+1.48,subject.z]:a.look;
  const dx=look[0]-eye[0],dy=look[1]-eye[1],dz=look[2]-eye[2];
  return{done:false,index,caption:a.caption,view:[eye[0]*36,-eye[2]*36,eye[1]*36,-Math.atan2(dy,Math.hypot(dx,dz))*180/Math.PI,Math.atan2(-dz,dx)*180/Math.PI]};
 }};
}
