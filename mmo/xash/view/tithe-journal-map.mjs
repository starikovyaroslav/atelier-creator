// Read-only Tithe journal projection. Only available real native targets
// and locations already recorded by accepted domain actions are labelled.
// This never supplies a quest, movement, or interaction authority.
import {TITHE_ACTIONS} from './tithe-shift-domain.mjs';
const NS='http://www.w3.org/2000/svg';
const labels=Object.freeze({mara:'Мара',sari:'Сари','cargo-west':'A-17 · провизия','cargo-east':'Б-04 · фильтры',ledger:'Реестр','freight-lift':'Подъёмник'});
const shortLabels=Object.freeze({'cargo-west':'A-17','cargo-east':'Б-04'});
export const titheMapVisibleLabel=(id,label)=>shortLabels[id]??label;
const svg=(tag,attrs={},text='')=>{const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,String(v));if(text)n.textContent=text;return n;};
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
export function titheKnownLocations(layout,state,activeTargets=[]){
 const active=new Set(activeTargets.map(t=>t.id)),visited=new Set(TITHE_ACTIONS.filter(a=>state?.used?.[a.id]).map(a=>a.target));
 return layout.interactions.filter(t=>active.has(t.id)||visited.has(t.id)).map(t=>({id:t.id,label:labels[t.id]??t.id,x:t.position[0],y:t.position[1],z:t.position[2],status:active.has(t.id)?'active':'visited'}));
}
export function titheMapTransform(layout,deck){
 const [xmin,xmax]=layout.bounds.x,[zmin,zmax]=layout.bounds.z,w=300,h=400,scale=Math.min(250/(xmax-xmin),326/(zmax-zmin));
 return{width:w,height:h,scale,x:v=>w/2+(v-(xmin+xmax)/2)*scale,z:v=>h/2+(v-(zmin+zmax)/2)*scale};
}
export function createTitheJournalMap(layout,pose,state,targets,{selectedDeck=null,onDeck=()=>{}}={}){
 const section=el('section','tithe-journal-map'),tabs=el('div','chapter-map-tabs'),drawing=svg('svg',{viewBox:'0 0 300 400',role:'img','aria-label':'Схема известных мест склада'}),legend=el('div','tithe-map-legend');
 const known=titheKnownLocations(layout,state,targets),current=layout.decks.reduce((a,b)=>Math.abs((pose?.y??0)-a.level)<Math.abs((pose?.y??0)-b.level)?a:b);
 for(const [cls,label] of [['active','Текущая цель'],['visited','Осмотрено'],['player','Вы здесь']]){const n=el('span','tithe-map-key '+cls,label);legend.append(n);}
 function render(deck){
  const {x,z,scale,width,height}=titheMapTransform(layout,deck);drawing.replaceChildren();drawing.setAttribute('data-map-level',deck.id);
  drawing.append(svg('rect',{x:0,y:0,width,height,fill:'#121a1e'}));
  for(const q of layout.zones.filter(q=>q.level===deck.level)){drawing.append(svg('rect',{x:x(q.x[0]),y:z(q.z[0]),width:(q.x[1]-q.x[0])*scale,height:(q.z[1]-q.z[0])*scale,rx:3,fill:q.id==='central-nave'?'#26383b':'#304448',stroke:'#78918c','stroke-width':1.2}));}
  // The actual known floor plan shows structure, not undiscovered quest labels.
  for(const p of Object.values(layout.heroProps??{})){const f=p.foundation;if(Math.abs(f.y[0]-deck.level)<.1)drawing.append(svg('rect',{x:x(f.x[0]),y:z(f.z[0]),width:(f.x[1]-f.x[0])*scale,height:(f.z[1]-f.z[0])*scale,fill:'#65706a',stroke:'#b29b71'}));}
  if(layout.stair&&(deck.level===layout.stair.base||deck.level===layout.stair.base+layout.stair.rise)){const s=layout.stair;drawing.append(svg('rect',{x:x(s.x[0]),y:z(Math.min(s.zStart,s.zEnd)),width:(s.x[1]-s.x[0])*scale,height:Math.abs(s.zEnd-s.zStart)*scale,fill:'#aa925b',stroke:'#e8c886','stroke-dasharray':'3 2'}));}
  for(const t of known.filter(t=>Math.abs(t.y-deck.level)<.2)){
   const px=x(t.x),py=z(t.z),end=t.x>5,ink=t.status==='active'?'#edc67b':'#b0c1a8',g=svg('g',{'data-target':t.id,'data-known-status':t.status});
   g.append(svg('circle',{cx:px,cy:py,r:5,fill:t.status==='active'?ink:'#243a3a',stroke:ink,'stroke-width':2}),svg('title',{},t.label+' · '+(t.status==='active'?'текущая цель':'осмотрено')),svg('text',{x:px+(end?-9:9),y:py-9,fill:ink,'font-size':14,'font-weight':600,'text-anchor':end?'end':'start',stroke:'#121a1e','stroke-width':3,'paint-order':'stroke'},titheMapVisibleLabel(t.id,t.label)));drawing.append(g);
  }
  if(pose&&Math.abs(pose.y-deck.level)<.5){const px=x(pose.x),py=z(pose.z),dx=Math.sin(pose.yaw)*14,dy=Math.cos(pose.yaw)*14,g=svg('g',{'data-native-player':'true'});g.append(svg('circle',{cx:px,cy:py,r:6,fill:'#a6e7d5',stroke:'#151b19','stroke-width':1.4}),svg('line',{x1:px,y1:py,x2:px+dx,y2:py+dy,stroke:'#a6e7d5','stroke-width':2.8}));drawing.append(g);}
  drawing.append(svg('text',{x:14,y:24,fill:'#e0cba2','font-size':14,'font-weight':600},deck.name+' · '+deck.label),svg('text',{x:277,y:23,fill:'#e0cba2','font-size':14},'С'));
  for(const b of tabs.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.level===deck.id));
 }
 for(const deck of layout.decks){const b=el('button','arrival-option',deck.name+' · '+deck.label);b.type='button';b.dataset.level=deck.id;b.onclick=()=>{render(deck);onDeck(deck.id);};tabs.append(b);}
 section.append(tabs,drawing,legend);render(layout.decks.find(d=>d.id===selectedDeck)??current);return section;
}
