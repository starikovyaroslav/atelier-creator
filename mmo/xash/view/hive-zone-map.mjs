// Read-only journal schematic generated from native zone contract and
// last fresh native hull. It never supplies movement or quest authority.
const LABELS={mara:'Мара',sari:'Сари','cargo-west':'А–17','cargo-east':'Б–04',ledger:'Учёт','freight-lift':'Лифт',sigma:'Сигма',diagnostic:'Диагностика',reserve:'Резерв','filter-rack':'Фильтры',distribution:'Питание',relay:'Ретранслятор',report:'Доклад',docket:'Дело',raven:'Равен',ivo:'Иво',allocation:'Резерв',council:'Совет',threshold:'Выход',square:'Ведомость',vista:'Галерея',water:'Вода',guide:'Проводник',shelter:'Укрытие','shade-route':'Метка в тени','direct-route':'Метка перехода',lookout:'Уступ',station:'Станция',exit:'Выход'};
const NS='http://www.w3.org/2000/svg';
const svg=(tag,attrs={},text)=>{const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,String(v));if(text)n.textContent=text;return n;};
export function createZoneJournalMap(layout,pose,targets){
 const section=document.createElement('section');section.className='chapter-map';const tabs=document.createElement('div');tabs.className='chapter-map-tabs';
 const drawing=svg('svg',{viewBox:'0 0 440 320',role:'img','aria-label':'Схема '+layout.zoneId});
 const active=layout.decks.reduce((a,b)=>Math.abs((pose?.y??0)-a.level)<Math.abs((pose?.y??0)-b.level)?a:b);
 const [xmin,xmax]=layout.bounds.x,[zmin,zmax]=layout.bounds.z,scale=Math.min(370/(xmax-xmin),250/(zmax-zmin)),x=v=>220+(v-(xmin+xmax)/2)*scale,z=v=>35+(v-zmin)*scale;
 function render(deck){
  drawing.replaceChildren();drawing.setAttribute('data-map-level',deck.id);
  drawing.append(svg('rect',{x:0,y:0,width:440,height:320,fill:'#121a1e'}));
  for(const q of layout.zones.filter(q=>q.level===deck.level))drawing.append(svg('rect',{x:x(q.x[0]),y:z(q.z[0]),width:(q.x[1]-q.x[0])*scale,height:(q.z[1]-q.z[0])*scale,rx:2,fill:'#25383b',stroke:'#78918c','stroke-width':1}));
  for(const p of Object.values(layout.heroProps??{})){const f=p.foundation;if(Math.abs(f.y[0]-deck.level)<.1)drawing.append(svg('rect',{x:x(f.x[0]),y:z(f.z[0]),width:(f.x[1]-f.x[0])*scale,height:(f.z[1]-f.z[0])*scale,fill:'#65706a',stroke:'#b29b71'}));}
  if(layout.stair&&(deck.level===layout.stair.base||deck.level===layout.stair.base+layout.stair.rise)){
   const s=layout.stair;drawing.append(svg('rect',{x:x(s.x[0]),y:z(Math.min(s.zStart,s.zEnd)),width:(s.x[1]-s.x[0])*scale,height:Math.abs(s.zEnd-s.zStart)*scale,fill:'#aa925b',stroke:'#e8c886','stroke-dasharray':'3 2'}));
  }
  for(const t of targets.filter(t=>Math.abs(t.y-deck.level)<.2)){
   const g=svg('g',{'data-target':t.id});g.append(svg('circle',{cx:x(t.x),cy:z(t.z),r:5,fill:'#edc67b',stroke:'#131a1d','stroke-width':1.5}));g.append(svg('title',{},t.description));g.append(svg('text',{x:x(t.x)+8,y:z(t.z)-7,fill:'#e5d5b5','font-size':12,stroke:'#121a1e','stroke-width':2,'paint-order':'stroke'},LABELS[t.id]??t.description.slice(0,18)));drawing.append(g);
  }
  if(pose&&Math.abs(pose.y-deck.level)<.5){const px=x(pose.x),py=z(pose.z),dx=Math.sin(pose.yaw)*12,dy=Math.cos(pose.yaw)*12,g=svg('g',{'data-native-player':'true'});g.append(svg('circle',{cx:px,cy:py,r:5,fill:'#a6e7d5',stroke:'#151b19'}),svg('line',{x1:px,y1:py,x2:px+dx,y2:py+dy,stroke:'#a6e7d5','stroke-width':2}));drawing.append(g);}
  drawing.append(svg('text',{x:15,y:20,fill:'#e0cba2','font-size':11},deck.name+' · '+deck.label),svg('text',{x:412,y:25,fill:'#e0cba2','font-size':12},'С'));
  for(const b of tabs.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.level===deck.id));
 }
 for(const deck of layout.decks){const b=document.createElement('button');b.type='button';b.textContent=deck.name;b.dataset.level=deck.id;b.className='arrival-option';b.onclick=()=>render(deck);tabs.append(b);}
 section.append(tabs,drawing);render(active);return section;
}
