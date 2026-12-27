import {shiftMapBounds,shiftMapProjection} from './shift-map.mjs';
import {shiftEvidence,evidenceHint} from './shift-evidence.mjs';
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
export function evidenceUI(state,{navigation=false,visited=[],position=null}={}){
 const graph=shiftEvidence(state),section=el('section','shift-evidence-journal'),list=el('div','shift-evidence-records');
 for(const r of graph.records){const card=el('article','shift-evidence-record');card.append(el('small','shift-evidence-source',r.source),el('h3','',r.title),el('p','',r.record));if(r.id==='witness'&&state.witnessCopyCustody)card.append(el('p','shift-evidence-status',state.witnessCopyCustody.returned?'Историческая запись сохранена; бумажная копия возвращена свидетелю.':'Историческая запись сохранена; бумажная копия у вас.'));list.append(card);}
 if(!graph.records.length)list.append(el('p','','Дело пока пусто. Получите временный наряд.'));
 const recordColumn=navigation?el('div','shift-journal-record-column'):section;if(navigation)section.append(recordColumn);recordColumn.append(list);
 const status=el('p','shift-evidence-status',graph.missing.length?'Не хватает: '+graph.missing.join(', ')+'.':graph.corroborated?'Наряд, печать и независимая запись сопоставлены.':'Источники ещё не подтверждают друг друга.');
 recordColumn.append(status);
 if(navigation){
  const map=shiftMapProjection(state,visited,position),local=el('section','shift-map-panel');local.append(el('h3','','Известная местность'));
  const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),bounds=shiftMapBounds(map);
  svg.setAttribute('viewBox',bounds.join(' '));svg.setAttribute('role','img');svg.setAttribute('aria-label','Схема только известных помещений');
  function make(tag,props,text,parent=svg){const n=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(props))n.setAttribute(k,String(v));if(text)n.textContent=text;parent.append(n);return n;}
  function mapLabel(z,lines,color){
   const x=(z.x[0]+z.x[1])/2,y=(z.z[0]+z.z[1])/2;
   const node=make('text',{x,y:y-(lines.length-1)*.86,'font-size':'1.65','font-weight':'600','text-anchor':'middle',fill:color});
   for(const [i,line] of lines.entries())make('tspan',{x,dy:i?'1.72':'0'},line+(i<lines.length-1?' ':''),node);
  }
  for(const z of map.zones.filter(z=>z.level===0)){
   const current=z.id===map.current;make('rect',{x:z.x[0],y:z.z[0],width:z.x[1]-z.x[0],height:z.z[1]-z.z[0],rx:'.3',fill:current?'#315654':'#26343b',stroke:current?'#beddc9':'#899b98','stroke-width':'.26'});
   mapLabel(z,z.name.split(' '),'#f4e3ba');
  }
  for(const z of map.zones.filter(z=>z.level>0)){
   const current=z.id===map.current;make('rect',{x:z.x[0],y:z.z[0],width:z.x[1]-z.x[0],height:z.z[1]-z.z[0],rx:'.3',fill:current?'#50452b':'#23333bd9',stroke:'#d2bd83','stroke-width':'.35','stroke-dasharray':'1 .5'});
   mapLabel(z,['Архив','+3 м'],'#f5d894');
  }
  if(map.stairs){
   const x=(map.stairs.x[0]+map.stairs.x[1])/2;
   make('path',{d:`M ${x} ${map.stairs.z[1]} L ${x} ${map.stairs.z[0]}`,fill:'none',stroke:'#e8c67b','stroke-width':'.42','stroke-dasharray':'.7 .45'});
  }
  if(map.position)make('circle',{cx:map.position.x,cy:map.position.z,r:.65,fill:'#fff2bf',stroke:'#121b1f','stroke-width':'.25'});
  local.append(svg);
  if(map.current){const current=map.zones.find(z=>z.id===map.current);local.append(el('p','shift-map-current','● Вы здесь: '+current.name));}
  local.append(el('p','shift-map-note','Только известные помещения. Пунктир — лестница и верхний уровень (+3 м).'));
  if(state.decision)local.append(el('p','shift-map-note','Решение: '+(state.decision==='witness'?'Подтверждение дела Иво':'Личный допуск')));
  section.append(local);const hints=el('details','shift-evidence-notes'),summary=el('summary','','Подсказки (необязательно)'),next=el('button','arrival-option','Показать следующую подсказку'),text=el('p','shift-evidence-status','');let level=0;next.type='button';next.onclick=()=>{text.textContent=evidenceHint(state,level);level=Math.min(2,level+1);if(level===2)next.textContent='Уточнить известный источник';};hints.append(summary,next,text);section.append(hints);
 }

 return section;
}
