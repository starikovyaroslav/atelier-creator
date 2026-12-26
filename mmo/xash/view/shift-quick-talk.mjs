import {memoryReaction} from './shift-actor-memory.mjs';
const lines={
 clerk:['Следующий наряд. Не стойте у окна.','Ваши записи в порядке.'],worker:['Держат без пайка третью смену.','Спасибо, что выслушали.'],
 'queue-witness':['Очередь двигалась до сигнала.','Теперь есть кому верить.'],engineer:['Не трогайте узел без наряда.','Верные данные облегчают смену.'],
 guard:['Не перекрывайте проход.','Проход по утверждённой ведомости.'],'queue-resident':['Каждая смена как предыдущая.','Иногда кто-то решается помочь.'],
 'ration-keeper':['Пайки только по ведомости.','Очередь сегодня движется.']
};
export function quickTalkLine(id,memory){
 const role=lines[id];if(!role)return null;
 if(id==='worker'&&memory[id]?.events?.some(e=>e.action==='share-personal-ration'))return 'Половина пайка у меня. Спасибо. Отойду чуть в сторону, к площади. Моего имени всё ещё нет в ведомости.';
 if(id==='worker'&&memory[id]?.events?.some(e=>e.action==='keep-personal-ration'))return 'Ваш паёк — ваше дело. Я ещё подожду сверку.';
 if(id==='queue-witness'&&memory[id]?.events?.some(e=>e.action==='return-witness-copy'))return 'Копия снова у меня. Спасибо. Сверюсь с регламентом — подпись в деле остаётся.';
 if(id==='queue-witness'&&memory[id]?.events?.some(e=>e.action==='retain-witness-copy'))return 'Оставьте копию у себя. Подпись уже в деле. Если спросят, я повторю то, что видел.';
 const reaction=memoryReaction(memory,id),event=memory[id]?.events?.find(e=>e.action==='legal'||e.action==='witness');
 if(event?.action==='witness'&&['worker','queue-witness','queue-resident','ration-keeper'].includes(id))return 'Я видел, как вы восстановили запись Иво. Это важно.';
 if(event?.action==='legal'&&['worker','queue-witness','queue-resident','ration-keeper'].includes(id))return 'Я видел, что вы выбрали личный допуск. Остальные всё ещё ждут.';
 if(event?.action==='witness'&&reaction==='suspicious')return 'Я запомнил отклонение от обычного порядка.';
 if(event?.action==='legal'&&reaction==='trusting')return 'Вы соблюли порядок. Я это запомнил.';
 return reaction==='trusting'?role[1]:reaction==='suspicious'?'Я пока не уверен в ваших намерениях.':role[0];
}
export class QuickTalk{
 constructor({cooldown=4500,duration=2400,durationByRole={}}={}){this.cooldown=cooldown;this.duration=duration;this.durationByRole=durationByRole;this.until=new Map();this.active=null;}
 ready(id,now){return !!lines[id]&&Number.isFinite(now)&&now>=(this.until.get(id)??-Infinity)&&(!this.active||now>=this.active.end);}
 start(id,memory,now){if(!this.ready(id,now))return null;const line=quickTalkLine(id,memory);this.until.set(id,now+this.cooldown);return this.active={id,line,end:now+(this.durationByRole[id]??this.duration)};}
 // This is an immediate reply after an already accepted native choice.
 // No extra trace, story event, reward or cooldown bypass for normal F.
 startRationReply(memory,now){if(!Number.isFinite(now)||this.active)return null;this.until.set('worker',now+this.cooldown);return this.active={id:'worker',line:quickTalkLine('worker',memory),end:now+12000};}
 startWitnessCopyReply(memory,now){if(!Number.isFinite(now)||this.active)return null;this.until.set('queue-witness',now+this.cooldown);return this.active={id:'queue-witness',line:quickTalkLine('queue-witness',memory),end:now+12000};}
 // Finite presentation may finish early after its actual native gesture.
 // Never extend the original hard maximum or change another role's timer.
 completeAfter(id,now,quiet=900){const a=this.active;if(!a||a.id!==id||a.settleScheduled||!Number.isFinite(now)||!Number.isFinite(quiet)||quiet<0)return false;a.settleScheduled=true;a.end=Math.min(a.end,now+quiet);return true;}
 tick(now){if(this.active&&now>=this.active.end){const ended=this.active.id;this.active=null;return ended;}return null;}
 cancel(){const ended=this.active?.id??null;this.active=null;return ended;}
}
