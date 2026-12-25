// Presentation only. No new history event, item, award, movement, or target
// anchor; signed responses are contingent on acknowledged native allocations.
const NAME={mara:'Мара · старшая кладовщица',sari:'Сари · грузчица',ledger:'Окно учёта'};
const OUTCOME={
 report:{mara:'Оставили под официальным учётом. Теперь я хотя бы знаю, за что отвечать. Людям пока придётся ждать.',sari:'Значит, мешок пока останется здесь. Лишь бы при проверке опять не решили, что это мы его потеряли.',ledger:'Доклад принят. Партия остаётся под официальным учётом до проверки.'},
 redistribute:{mara:'А-17 выделена жителям. Погрузка ещё впереди — мне надо проследить, чтобы этот мешок больше нигде не посчитали дважды.',sari:'Значит, провизия всё-таки пойдёт людям. Спасибо, что не забыли про наш мешок.',ledger:'Выделение жителям занесено. Подтверждена ровно одна физическая партия А-17.'},
 negotiated:{mara:'Исправленная ведомость и совместный учёт. Вот теперь можно закрывать смену, не оставляя людям чужой долг.',sari:'Исправили строку, а не нас наказали. Редко здесь такое бывает.',ledger:'Дублированная строка исправлена. Совместное назначение партии утверждено.'}
};
const accepted=(s,id)=>Boolean(s?.used?.[id]);
export function titheRevisitTargets(s){if(!s||s.finished)return[];return [accepted(s,'tithe-open')&&{id:'mara',description:'Поговорить с Марой'},(accepted(s,'tithe-witness')||s.decision)&&{id:'sari',description:'Поговорить с Сари'}].filter(Boolean);}
export function titheLivingDialogue(target,s,acknowledged){
 if(!NAME[target]||!s)return null;
 if(s.decision&&acknowledged&&OUTCOME[s.decision])return{title:NAME[target],text:OUTCOME[s.decision][target]};
 if(s.decision)return{title:NAME[target],text:target==='mara'?'Подпись есть. Подождём, пока склад подтвердит назначение партии.':target==='sari'?'Ведомость уже подписана? Пока не скажу, что будет с мешком.':'Подпись принята. Физические отметки склада ещё проверяются.'};
 if(target==='mara'&&accepted(s,'tithe-open')){
  const both=accepted(s,'tithe-inspect-west')&&accepted(s,'tithe-inspect-east');
  const measured=accepted(s,'tithe-measure')||accepted(s,'tithe-measure-assisted');
  return{title:NAME[target],text:measured?'Контрольный замер есть. Держи его отдельно от слов Сари; так у учётчика будет два независимых основания.':both?'Обе партии осмотрели? Хорошо. Сравни их с накладной, а не друг с другом.':'Сначала посмотри на пломбы обеих партий. Одних моих слов для ведомости мало.'};
 }
 if(target==='sari'&&accepted(s,'tithe-witness'))return{title:NAME[target],text:'Я тебе рассказала всё, что видела. Теперь сверяй вес и ведомость, не записывай моё слово вместо измерения.'};
 if(target==='ledger'&&(accepted(s,'tithe-reconcile')||accepted(s,'tithe-reconcile-assisted')))return{title:NAME[target],text:'Учётчик: строки сверены. Не смешивайте показания свидетеля и контрольный замер — это разные основания для решения.'};
 return null;
}
const role={mara:'mara',sari:'sari',ledger:'clerk'};
const clip=3;
export class TitheLivingScene{
 constructor(){this.current=null;}
 open(target){this.current=role[target]?{actor:role[target],elapsed:0,open:true,done:false}:null;}
 close(){if(this.current)this.current.open=false;}
 // Only the original gesture clip, phase driven by its verified MDL duration.
 // Finish a started gesture after Close while nearby; never loop or rotate.
 apply(id,a,dt,{player,paused=false}={}){
  const s=this.current;if(!s||s.actor!==id||s.done)return a;
  if(!s.open&&(!player||Math.abs(player.y-a.y)>.35||Math.hypot(player.x-a.x,player.z-a.z)>(id==='clerk'?4.5:3.6))){s.done=true;return a;}
  if(a.turnPhase!=null||a.sequence===13)return a;
  const duration=a.gestureDuration;
  if(!Number.isFinite(duration)||duration<.5||duration>6){s.done=true;return a;}
  if(!paused)s.elapsed+=Math.max(0,Math.min(.25,Number.isFinite(dt)?dt:0));
  if(s.elapsed>=duration){s.done=true;return a;}
  return {...a,sequence:clip,sequenceDuration:duration,speechPhase:Math.min(.999,s.elapsed/duration)};
 }
}

// Native yaw uses world front [sin(yaw),cos(yaw)]. Screen right is
// [-cos(yaw),sin(yaw)]; panel occupies the opposite side of the speaker.
export function titheConversationSide(player,anchor){
 if(!player||!Array.isArray(anchor)||anchor.length!==3||![player.x,player.z,player.yaw,anchor[0],anchor[2]].every(Number.isFinite))return 'left';
 const dx=anchor[0]-player.x,dz=anchor[2]-player.z,d=Math.hypot(dx,dz);
 if(d<.05)return 'left';
 const lateral=(-Math.cos(player.yaw)*dx+Math.sin(player.yaw)*dz)/d;
 return lateral<-.12?'right':'left';
}
