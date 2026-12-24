import {shiftEvidence} from './shift-evidence.mjs';
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
export function evidenceUI(state){
 const graph=shiftEvidence(state),section=el('section','shift-evidence-journal'),list=el('div','shift-evidence-records');
 for(const r of graph.records){const card=el('article','shift-evidence-record');card.append(el('small','shift-evidence-source',r.source),el('h3','',r.title),el('p','',r.record));list.append(card);}
 if(!graph.records.length)list.append(el('p','','Дело пока пусто. Получите временный наряд.'));
 section.append(list);
 const status=el('p','shift-evidence-status',graph.missing.length?'Не хватает: '+graph.missing.join(', ')+'.':graph.corroborated?'Наряд, печать и независимая запись сопоставлены.':'Источники ещё не подтверждают друг друга.');
 section.append(status);
 return section;
}
