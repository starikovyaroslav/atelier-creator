import {shiftMapProjection} from './shift-map.mjs';
import {shiftEvidence,evidenceHint} from './shift-evidence.mjs';
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
export function evidenceUI(state,{presentation=false,visited=[],position=null}={}){
 const graph=shiftEvidence(state),section=el('section','shift-evidence-journal'),list=el('div','shift-evidence-records');
 for(const r of graph.records){const card=el('article','shift-evidence-record');card.append(el('small','shift-evidence-source',r.source),el('h3','',r.title),el('p','',r.record));list.append(card);}
 if(!graph.records.length)list.append(el('p','','Дело пока пусто. Получите временный наряд.'));
 section.append(list);
 const status=el('p','shift-evidence-status',graph.missing.length?'Не хватает: '+graph.missing.join(', ')+'.':graph.corroborated?'Наряд, печать и независимая запись сопоставлены.':'Источники ещё не подтверждают друг друга.');
 section.append(status);
 if(presentation){
  const map=shiftMapProjection(state,visited,position),local=el('section','shift-map-panel');local.append(el('h3','','Известная местность'));
  const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','-19 -29 38 58');svg.setAttribute('role','img');svg.setAttribute('aria-label','Схема только известных помещений');
  function make(tag,props,text){const n=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(props))n.setAttribute(k,String(v));if(text)n.textContent=text;svg.append(n);return n;}
  for(const z of map.zones.filter(z=>z.level===0)){make('rect',{x:z.x[0],y:z.z[0],width:z.x[1]-z.x[0],height:z.z[1]-z.z[0],fill:z.id===map.current?'#2d5354':'#26343b',stroke:'#a3a894','stroke-width':'.35'});make('text',{x:(z.x[0]+z.x[1])/2,y:(z.z[0]+z.z[1])/2,'font-size':'1.22','text-anchor':'middle',fill:'#ebddba'},z.name.split(' ')[0]);}
  for(const z of map.zones.filter(z=>z.level>0)){make('rect',{x:z.x[0],y:z.z[0],width:z.x[1]-z.x[0],height:z.z[1]-z.z[0],fill:'none',stroke:'#d2bd83','stroke-width':'.4','stroke-dasharray':'1 .5'});make('text',{x:(z.x[0]+z.x[1])/2,y:(z.z[0]+z.z[1])/2,'font-size':'1.1','text-anchor':'middle',fill:'#edc982'},'+3 м');}
  if(map.stairs)make('path',{d:'M -16 7 L -14 7 L -14 3',fill:'none',stroke:'#d0b575','stroke-width':'.5','stroke-dasharray':'.7 .5'});
  if(map.position)make('circle',{cx:map.position.x,cy:map.position.z,r:.72,fill:'#eac980',stroke:'#101b20','stroke-width':'.3'});
  local.append(svg,el('p','shift-map-note','Только посещённые помещения и подтверждённые источники. +3 м — верхний уровень.'));
  if(state.decision)local.append(el('p','shift-map-note','Решение: '+(state.decision==='witness'?'Подтверждение дела Иво':'Личный допуск')));
  section.append(local);const hints=el('details','shift-evidence-notes'),summary=el('summary','','Подсказки (необязательно)'),next=el('button','arrival-option','Показать следующую подсказку'),text=el('p','shift-evidence-status','');let level=0;next.type='button';next.onclick=()=>{text.textContent=evidenceHint(state,level);level=Math.min(2,level+1);if(level===2)next.textContent='Уточнить известный источник';};hints.append(summary,next,text);section.append(hints);
 }

 return section;
}
