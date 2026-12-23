// Schematic journal map uses authored BSP zones and observed native pose.
// It never overrides movement, performs pathfinding or changes quest state.
import layout from './atrium-layout.json' with {type:'json'};
import {ARRIVAL_TARGETS as T} from './arrival-content.mjs';
export const DECKS=Object.freeze([
 {id:'cargo',level:0,name:'Грузовой',label:'0 м'},
 {id:'landing',level:4.5,name:'Посадочный',label:'+4,5 м'},
 {id:'service',level:7.5,name:'Сервисный',label:'+7,5 м'}
]);
const ZONE_LABELS={'lower-cargo':'Грузовая зона','arrival-landing':'Посадочная галерея','checkpoint':'Контроль','crossing':'Мост','service-landing':'Лестничный подход','upper-service':'Сервисный ярус','upper-bridge':'Верхний мост'};
const PIN_NAMES={clerk:'Регистратор',worker:'Иво Грант',terminal:'Реестр',engineer:'Механик Рем',archive:'Архивный терминал',ration:'Ведомость пайков',exit:'Служебный проход'};
export function observedDeck(pose){
 if(!pose||!Number.isFinite(pose.y))return null;
 const nearest=DECKS.reduce((a,b)=>Math.abs(a.level-pose.y)<Math.abs(b.level-pose.y)?a:b);
 return {...nearest,onStair:Math.abs(nearest.level-pose.y)>.45};
}
export function activeMapTargets(state){
 const stage=state?.stage,flags=state?.flags??{};
 const ids=stage==='arrival'?['clerk']:stage==='permit'?(flags.rationReady?['exit']:['ration']):stage==='investigate'?
  !flags.hasEvidence?['worker','terminal']:!flags.auditReady?['engineer','archive']:['clerk']:[];
 return ids.map(id=>({...T[id],label:PIN_NAMES[id]}));
}
// Polylines are the authored service bypass, not a dynamic navigation mesh.
// Signed service opening is authored with the matching native queue rail.
export function deckMap(id,state,pose){
 const deck=DECKS.find(d=>d.id===id)??DECKS[1],loc=observedDeck(pose);
 const r=layout.route;
 const route=deck.id==='landing'?
  [[r.queueCrossing[0],r.queueCrossing[2]],[r.queueOpening[0],r.queueOpening[2]],[r.crossingApproach[0],r.crossingApproach[2]],[r.stairEntry[0],r.crossing[2]],[r.stairEntry[0],r.stairEntry[2]],[layout.stair.x[0]+1,layout.stair.zEnd]]:
  deck.id==='service'?[[r.stairTop[0],layout.stair.zEnd],[r.stairTop[0],T.engineer.z],[T.engineer.x,T.engineer.z],[T.archive.x,T.archive.z]]:[];
 return {deck,zones:layout.zones.filter(z=>z.level===deck.level).map(z=>({...z,label:ZONE_LABELS[z.id]??z.id})),
  stairs:deck.id==='cargo'?null:{...layout.stair},route,
  pins:activeMapTargets(state).filter(t=>t.y===deck.level),
  player:loc?.id===deck.id&&Number.isFinite(pose?.x)&&Number.isFinite(pose?.z)&&Number.isFinite(pose?.yaw)?{x:pose.x,z:pose.z,y:pose.y,yaw:pose.yaw,onStair:loc.onStair}:null,
  location:loc,allTargets:activeMapTargets(state)};
}
const ns='http://www.w3.org/2000/svg';
const html=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
const svg=(tag,attrs={},text)=>{const n=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,String(v));if(text)n.textContent=text;return n;};
function point(x,z){return [x,z];}
function renderSchematic(data){
 const drawing=svg('svg',{viewBox:'-29 -19 58 38',class:'arrival-map-drawing',role:'img','aria-label':'Схема яруса '+data.deck.name,'data-map-level':data.deck.id});
 drawing.append(svg('rect',{x:-18.5,y:-28.5,width:37,height:57,rx:.5,fill:'#131e21',stroke:'#69706b','stroke-width':.18}));
 for(let x=-15;x<=15;x+=5)drawing.append(svg('line',{x1:x,y1:-28,x2:x,y2:28,class:'arrival-map-grid'}));
 for(let z=-25;z<=25;z+=5)drawing.append(svg('line',{x1:-18,y1:z,x2:18,y2:z,class:'arrival-map-grid'}));
 for(const z of data.zones){
  const rect=svg('rect',{x:z.x[0],y:z.z[0],width:z.x[1]-z.x[0],height:z.z[1]-z.z[0],class:z.id==='checkpoint'?'arrival-map-checkpoint':'arrival-map-zone'});
  rect.append(svg('title',{},z.label));drawing.append(rect);
 }
 if(data.route.length)drawing.append(svg('polyline',{points:data.route.map(([x,z])=>point(x,z).join(',')).join(' '),class:'arrival-map-route'}));
 if(data.stairs){
  const s=data.stairs,z=Math.min(s.zStart,s.zEnd),h=Math.abs(s.zStart-s.zEnd);
  drawing.append(svg('rect',{x:s.x[0],y:z,width:s.x[1]-s.x[0],height:h,class:'arrival-map-stairs'}));
  for(let i=1;i<s.steps;i++)drawing.append(svg('line',{x1:s.x[0],y1:z+i*h/s.steps,x2:s.x[1],y2:z+i*h/s.steps,class:'arrival-map-stair-tread'}));
 }
 for(const t of data.pins){
  const g=svg('g',{transform:'translate('+t.x+' '+t.z+')','data-map-target':t.id});
  g.append(svg('circle',{r:1.55,class:'arrival-map-target-ring'}),svg('path',{d:'M -0.75 0 L 0 -0.75 L 0.75 0 L 0 0.75 Z',class:'arrival-map-target'}),svg('title',{},t.label));drawing.append(g);
 }
 if(data.player){
  const p=data.player,deg=180-p.yaw*180/Math.PI;
  const g=svg('g',{transform:'translate('+p.x+' '+p.z+') rotate('+deg+')','data-map-player':'true','data-native-x':p.x.toFixed(3),'data-native-z':p.z.toFixed(3),'data-native-y':p.y.toFixed(3)});
  g.append(svg('circle',{r:1.45,class:'arrival-map-player-halo'}),svg('path',{d:'M 0 -1.5 L 1 1 L 0 .58 L -1 1 Z',class:'arrival-map-player'}),svg('title',{},'Вы — нативная позиция'));drawing.append(g);
 }
 // Rotate the long nave on the plan so a desktop journal uses its width.
 const extent=svg('g',{transform:'rotate(-90)'});while(drawing.firstChild)extent.append(drawing.firstChild);drawing.append(extent);
 drawing.append(svg('text',{x:-27.5,y:-16.5,class:'arrival-map-label'},'VII'));
 return drawing;
}
export function createArrivalMap(state,pose){
 let selected=observedDeck(pose)?.id??'landing',snapshot=state,position=pose;
 const root=html('section','arrival-map-panel');
 root.setAttribute('aria-label','План Атриума VII');
 const top=html('div','arrival-map-top','АТРИУМ VII  /  СХЕМА ПРОХОДОВ');
 const tabs=html('div','arrival-map-tabs');tabs.setAttribute('role','tablist');tabs.setAttribute('aria-label','Ярусы');
 const cards=DECKS.map((d,i)=>{const b=html('button','arrival-map-tab');b.type='button';b.setAttribute('role','tab');b.id='arrival-map-tab-'+d.id;b.dataset.mapDeck=d.id;b.setAttribute('aria-controls','arrival-map-panel');b.append(html('span','',d.name),html('small','',d.label));b.addEventListener('click',()=>select(d.id));return b;});
 tabs.append(...cards);
 const display=html('div','arrival-map-body');display.id='arrival-map-panel';display.setAttribute('role','tabpanel');
 const legend=html('div','arrival-map-legend'),where=html('p','arrival-map-location');
 const targets=html('div','arrival-map-target-list');
 legend.append(html('span','map-legend-you','▲ Вы'),html('span','map-legend-target','◆ Цель'),html('span','map-legend-route','┄ Сервисный обход'));
 root.append(top,tabs,display,legend,where,targets);
 function render(){
  const data=deckMap(selected,snapshot,position);
  for(const b of cards){const active=b.dataset.mapDeck===selected;b.setAttribute('aria-selected',String(active));b.tabIndex=active?0:-1;}
  display.setAttribute('aria-labelledby','arrival-map-tab-'+selected);display.replaceChildren(renderSchematic(data));
  where.textContent=data.location?'Положение: '+data.location.name+' '+data.location.label+(data.location.onStair?' · лестница':''):'Позиция временно недоступна';
  targets.replaceChildren(...data.allTargets.map(t=>{const d=DECKS.find(x=>x.level===t.y);return html('div','arrival-map-target-row',t.label+' · '+(d?.label??''));}));
  if(!data.allTargets.length)targets.append(html('div','arrival-map-target-row','Активных целей нет'));
 }
 function select(id,focus=false){if(!DECKS.some(x=>x.id===id))return false;selected=id;render();if(focus)cards.find(b=>b.dataset.mapDeck===id)?.focus();return true;}
 function navigate(code){
  const i=DECKS.findIndex(d=>d.id===selected);
  if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End'].includes(code))return false;
  const next=code==='Home'?0:code==='End'?DECKS.length-1:(i+(['ArrowRight','ArrowDown'].includes(code)?1:DECKS.length-1))%DECKS.length;
  return select(DECKS[next].id,true);
 }
 function update(nextState,nextPose){
  snapshot=nextState;position=nextPose;render();
 }
 render();
 return {root,select,navigate,update,selected:()=>selected};
}
