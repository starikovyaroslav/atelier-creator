// Read-only journal schematic generated from native zone contract and
// last fresh native hull. It never supplies movement or quest authority.
const LABELS={mara:'Мара',sari:'Сари','cargo-west':'А–17','cargo-east':'Б–04',ledger:'Учёт','freight-lift':'Лифт',sigma:'Сигма',diagnostic:'Диагностика',reserve:'Резерв','filter-rack':'Фильтры',distribution:'Питание',relay:'Ретранслятор',report:'Доклад',docket:'Дело',raven:'Равен',ivo:'Иво',allocation:'Резерв',council:'Совет',threshold:'Выход',square:'Ведомость',vista:'Галерея',water:'Вода',guide:'Проводник',shelter:'Укрытие','shade-route':'Метка в тени','direct-route':'Метка перехода',lookout:'Уступ',station:'Станция',exit:'Выход'};
const NS='http://www.w3.org/2000/svg';
const svg=(tag,attrs={},text)=>{const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,String(v));if(text)n.textContent=text;return n;};
export function createZoneJournalMap(layout,pose,targets,routeControl=null){
 const section=document.createElement('section');section.className='chapter-map';const tabs=document.createElement('div');tabs.className='chapter-map-tabs';
 const drawing=svg('svg',{viewBox:'0 0 440 320',role:'img','aria-label':'Схема '+layout.zoneId});
 const active=layout.decks.reduce((a,b)=>Math.abs((pose?.y??0)-a.level)<Math.abs((pose?.y??0)-b.level)?a:b);
 let route=routeControl?.snapshot??null,shownDeck=active;
 const routeView=!!route?.groups?.length;if(routeView)drawing.setAttribute('viewBox','40 0 360 320');
 const [xmin,xmax]=layout.bounds.x,[zmin,zmax]=layout.bounds.z,scale=Math.min(370/(xmax-xmin),250/(zmax-zmin)),x=v=>220+(v-(xmin+xmax)/2)*scale,z=v=>35+(v-zmin)*scale;
 function render(deck){
  shownDeck=deck;drawing.replaceChildren();drawing.setAttribute('data-map-level',deck.id);
  drawing.append(svg('rect',{x:0,y:0,width:440,height:320,fill:'#121a1e'}));
  for(const q of layout.zones.filter(q=>q.level===deck.level))drawing.append(svg('rect',{x:x(q.x[0]),y:z(q.z[0]),width:(q.x[1]-q.x[0])*scale,height:(q.z[1]-q.z[0])*scale,rx:2,fill:'#25383b',stroke:'#78918c','stroke-width':1}));
  for(const p of Object.values(layout.heroProps??{})){const f=p.foundation;if(Math.abs(f.y[0]-deck.level)<.1)drawing.append(svg('rect',{x:x(f.x[0]),y:z(f.z[0]),width:(f.x[1]-f.x[0])*scale,height:(f.z[1]-f.z[0])*scale,fill:'#65706a',stroke:'#b29b71'}));}
  if(layout.stair&&(deck.level===layout.stair.base||deck.level===layout.stair.base+layout.stair.rise)){
   const s=layout.stair;drawing.append(svg('rect',{x:x(s.x[0]),y:z(Math.min(s.zStart,s.zEnd)),width:(s.x[1]-s.x[0])*scale,height:Math.abs(s.zEnd-s.zStart)*scale,fill:'#aa925b',stroke:'#e8c886','stroke-dasharray':'3 2'}));
  }
  for(const t of targets.filter(t=>Math.abs(t.y-deck.level)<.2)){
   const g=svg('g',{'data-target':t.id});const pinned=route?.selected?.id===t.id;if(pinned){g.setAttribute('data-route-selected','true');g.append(svg('rect',{x:x(t.x)-9,y:z(t.z)-9,width:18,height:18,rx:2,fill:'none',stroke:'#a6e7d5','stroke-width':2.5}));}g.append(svg('circle',{cx:x(t.x),cy:z(t.z),r:5,fill:'#edc67b',stroke:'#131a1d','stroke-width':1.5}));g.append(svg('title',{},t.description));g.append(svg('text',{x:x(t.x)+(routeView&&t.x>6?-8:8),y:z(t.z)-7,fill:'#e5d5b5','font-size':routeView?15:12,stroke:'#121a1e','stroke-width':2,'paint-order':'stroke',...(routeView&&t.x>6?{'text-anchor':'end'}:{})},routeView&&t.id==='allocation'?'Провизия':LABELS[t.id]??t.description.slice(0,18)));drawing.append(g);
  }
  if(pose&&Math.abs(pose.y-deck.level)<.5){const px=x(pose.x),py=z(pose.z),dx=Math.sin(pose.yaw)*12,dy=Math.cos(pose.yaw)*12,g=svg('g',{'data-native-player':'true'});g.append(svg('circle',{cx:px,cy:py,r:5,fill:'#a6e7d5',stroke:'#151b19'}),svg('line',{x1:px,y1:py,x2:px+dx,y2:py+dy,stroke:'#a6e7d5','stroke-width':2}));drawing.append(g);}
  drawing.append(svg('text',{x:routeView?53:15,y:20,fill:'#e0cba2','font-size':routeView?13:11},deck.name+' · '+(routeView?'ярус ':'')+deck.label),svg('text',{x:routeView?375:412,y:25,fill:'#e0cba2','font-size':routeView?15:12},'С'));
  for(const b of tabs.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.level===deck.id));
 }
 for(const deck of layout.decks){const b=document.createElement('button');b.type='button';b.textContent=deck.name;b.dataset.level=deck.id;b.className='arrival-option';b.onclick=()=>render(deck);tabs.append(b);}
 if(route?.groups?.length){
  section.classList.add('chapter-map-r49');const panel=document.createElement('section');panel.className='r49-route-panel';panel.setAttribute('aria-label','Маршрут наряда');
  const title=document.createElement('h3');title.textContent='Маршрут наряда';title.tabIndex=-1;title.dataset.routeHeading='true';const instruction=document.createElement('p');instruction.className='r49-route-instruction';instruction.textContent='Выберите доступный пост. Действие выполняется только на месте.';
  const list=document.createElement('div');list.className='r49-route-list';const status=document.createElement('p');status.className='r49-route-status';status.setAttribute('role','status');status.setAttribute('aria-live','polite');
  const buttons=[];const clear=document.createElement('button');clear.type='button';clear.className='arrival-option r49-route-clear';clear.textContent='Снять маршрут';
  function updateRoute(){for(const [button,row] of buttons)button.setAttribute('aria-pressed',String(route.selected?.id===row.id));status.textContent=route.selected?route.selected.title+' · ярус '+route.selected.deckLabel+'. '+route.selected.clue:'Маршрут не выбран.';}
  for(const row of route.groups){const b=document.createElement('button');b.type='button';b.className='arrival-option r49-route-pick';b.dataset.routeTarget=row.id;b.textContent=row.title+' · ярус '+row.deckLabel;buttons.push([b,row]);b.onclick=()=>{const next=routeControl.choose(row.id,row.signature,route.revision);if(!next)return;route=next;updateRoute();render(layout.decks.find(d=>d.id===route.selected?.deckId)??shownDeck);};list.append(b);}
  clear.onclick=()=>{const next=routeControl.clear(route.revision);if(!next)return;route=next;updateRoute();render(shownDeck);};
  panel.append(title,instruction,list,status,clear);section.append(panel);updateRoute();
 }
 section.append(tabs,drawing);render(route?.selected?layout.decks.find(d=>d.id===route.selected.deckId)??active:active);return section;
}
