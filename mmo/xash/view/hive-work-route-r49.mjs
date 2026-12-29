import {HIVE_CHAPTER_INDEX} from './hive-chapter-data.mjs';
// R49: player-selected, transient physical work post. This projection has no
// storage/native command/domain mutations, no default and no answer authority.
const R49_EMPTY=Object.freeze([]);
const r49Post=(position,deck,title,landmark,clue)=>Object.freeze({position:Object.freeze(position),deck,title,landmark,clue});
const R49_POSTS=Object.freeze({
 tithe:Object.freeze({
  mara:r49Post([-10,0,9],'warehouse','Мара','западный отсек','Мара находится в западном отсеке склада.'),
  'cargo-west':r49Post([-12,0,1.5],'warehouse','Партия А-17','западный отсек','Стеллаж партии А-17 — с западной стороны центрального прохода.'),
  'cargo-east':r49Post([12,0,1.5],'warehouse','Партия Б-04','восточный отсек','Стеллаж партии Б-04 — с восточной стороны центрального прохода.'),
  sari:r49Post([10,0,10],'warehouse','Сари','восточный отсек','Сари находится в восточном отсеке склада.'),
  ledger:r49Post([0,0,-10],'warehouse','Окно учёта','северный центральный проход','Окно учёта находится в северной части центрального прохода.'),
  'freight-lift':r49Post([0,0,-20],'warehouse','Грузовой лифт','северный конец склада','Грузовой лифт — дальше на север от окна учёта.')
 }),
 vox:Object.freeze({
  sigma:r49Post([-10,0,10],'floor','Сигма','запад у входа','Сигма находится в западной части машинного зала, ближе ко входу.'),
  diagnostic:r49Post([-10,0,2],'floor','Диагностический пульт','западный пульт','От входа держитесь западной стороны машинного зала — диагностический пульт на нижнем уровне.'),
  reserve:r49Post([10,0,10],'floor','Резервный модуль','восточный отсек','Резервный модуль находится в восточном отсеке ближе ко входу.'),
  'filter-rack':r49Post([15,0,4],'floor','Защитный фильтр','дальний восточный стеллаж','Фильтр — у дальнего стеллажа восточной стороны зала.'),
  distribution:r49Post([-12,0,-6],'floor','Распределитель','запад машинного зала','Распределитель находится на нижнем уровне в западной части машинного зала.'),
  relay:r49Post([0,3,-18],'relay-deck','Ретранслятор','центральная лестница','Из машинного зала поднимитесь по центральной лестнице. От верхней площадки — к северному пульту галереи.'),
  report:r49Post([9,0,-3],'floor','Пост доклада','восточный отсек','Пост доклада на нижнем уровне, восточнее прохода. С верхней галереи спуститесь по центральной лестнице.'),
  'freight-lift':r49Post([16,0,-20],'floor','Грузовой выход','северо-восточный отсек','Грузовой выход — на северной стороне восточного отсека, на нижнем уровне.')
 }),
 verdict:Object.freeze({
  docket:r49Post([0,0,11],'council-hall','Личное дело','передний центральный стол','Стол с личным делом — по центру, ближе ко входу.'),
  raven:r49Post([-13,0,1],'council-hall','Равен','западная сторона','Префект находится у западной стороны зала.'),
  ivo:r49Post([13,0,1],'council-hall','Иво','восточная сторона','Представитель жителей находится у восточной стороны зала.'),
  allocation:r49Post([10,0,-8],'council-hall','Сверка провизии','северо-восточный пост','Ведомость провизии находится у северо-восточного поста учёта.'),
  council:r49Post([0,0,-13],'council-hall','Стол совета','северный центр','Стол совета — в северной части главного прохода. Подойдите к нему с южной стороны.'),
  threshold:r49Post([0,0,-21],'council-hall','Порог','восточный обход стола','Порог находится за столом совета. Обойдите стол по восточному проходу и выйдите к северному порогу.')
 }),
 epilogue:Object.freeze({
  square:r49Post([0,0,9],'residential-square','Доска квартала','передний центральный проход','Доска квартала находится по центру, ближе ко входу.'),
  ivo:r49Post([-12,0,0],'residential-square','Иво','западная часть квартала','Иво находится в западной части жилого квартала.'),
  vista:r49Post([0,0,-20],'residential-square','Панорама','западный проход к галерее','Панорама — в северном конце квартала. От Иво пройдите через западный проход, затем в центральную галерею.')
 })
});
const R49_DECKS=Object.freeze({tithe:Object.freeze({warehouse:0,supervision:3}),vox:Object.freeze({floor:0,'relay-deck':3}),verdict:Object.freeze({'council-hall':0}),epilogue:Object.freeze({'residential-square':0})});
const r49Own=(o,k)=>o!=null&&Object.hasOwn(o,k);
const r49Point=(a,b)=>Array.isArray(a)&&a.length===3&&a.every((v,i)=>Number.isFinite(v)&&v===b[i]);
const r49DeckLabel=y=>y===0?'0 м':y===3?'+3 м':null;
function r49LayoutPosts(layout){
 if(!layout||layout.worldId!=='hive'||layout.unitsPerMeter!==36||!r49Own(R49_POSTS,layout.zoneId)||layout.map!=='hive_'+layout.zoneId||!Array.isArray(layout.interactions)||!Array.isArray(layout.decks))return null;
 const posts=R49_POSTS[layout.zoneId],decks=R49_DECKS[layout.zoneId],ids=Object.keys(posts),seen=new Set(),deckIds=new Set();if(layout.interactions.length!==ids.length||layout.decks.length!==Object.keys(decks).length)return null;
 for(const deck of layout.decks){if(!deck||!r49Own(decks,deck.id)||deckIds.has(deck.id)||deck.level!==decks[deck.id]||deck.label!==r49DeckLabel(deck.level))return null;deckIds.add(deck.id);}
 for(const row of layout.interactions){if(!row||!r49Own(posts,row.id)||seen.has(row.id)||!r49Point(row.position,posts[row.id].position))return null;seen.add(row.id);}
 for(const p of Object.values(posts)){const list=layout.decks.filter(d=>d?.id===p.deck);if(list.length!==1||list[0].level!==p.position[1]||list[0].label!==r49DeckLabel(p.position[1]))return null;}
 if(layout.zoneId==='vox'){const s=layout.stair;if(!s||!Array.isArray(s.x)||s.x.length!==2||s.x[0]!==-2||s.x[1]!==2||s.zStart!==-5||s.zEnd!==-12||s.base!==0||s.rise!==3)return null;}
 return posts;
}
export function projectWorkRoute49(layout,state,targets,actions){
 const posts=r49LayoutPosts(layout);if(!posts||state?.chapter!==layout.zoneId||state.finished!==false||!Array.isArray(targets)||!Array.isArray(actions))return R49_EMPTY;
 const declared=HIVE_CHAPTER_INDEX[layout.zoneId].actions;
 const signed=new Map();for(const a of declared){if(!a||typeof a.id!=='string'||!r49Own(posts,a.target)||typeof a.label!=='string'||signed.has(a.id))return R49_EMPTY;signed.set(a.id,a);}
 const grouped=new Map(),usedIds=new Set();for(const a of actions){const original=a&&signed.get(a.id);if(!original||a.target!==original.target||a.label!==original.label||usedIds.has(a.id))return R49_EMPTY;usedIds.add(a.id);if(!grouped.has(a.target))grouped.set(a.target,[]);grouped.get(a.target).push(a);}
 if(targets.length!==grouped.size)return R49_EMPTY;
 const result=[],targetIds=new Set();for(const t of targets){const post=t&&r49Own(posts,t.id)?posts[t.id]:null,available=t&&grouped.get(t.id);if(!post||!available?.length||targetIds.has(t.id)||!r49Point([t.x,t.y,t.z],post.position)||t.eye!==1.35||t.range!==2.8||t.presentation||t.description!==available[0].label)return R49_EMPTY;targetIds.add(t.id);
  const actionIds=Object.freeze(available.map(a=>a.id).sort()),signature=JSON.stringify(actionIds),deckLabel=r49DeckLabel(post.position[1]);
  result.push(Object.freeze({id:t.id,zone:layout.zoneId,actionIds,signature,deckId:post.deck,deckLabel,title:post.title,clue:post.clue,hud:'Маршрут: '+post.title+' · ярус '+deckLabel+' · '+post.landmark}));
 }
 return Object.freeze(result);
}
export function createWorkRoute49(layout,getState,getAvailable){
 let stateRef=Symbol('initial'),groups=R49_EMPTY,groupKey='',revision=0,pin=null;
 const selected=()=>pin&&groups.find(g=>g.id===pin.id&&g.signature===pin.signature)||null;
 function refresh(force=false){const state=getState();if(!force&&state===stateRef)return;let next=R49_EMPTY;
  try{const source=getAvailable();next=projectWorkRoute49(layout,state,source?.targets,source?.actions);}catch{/* invalid context fails closed */}
  const nextKey=JSON.stringify(next.map(g=>[g.id,g.signature]));if(state!==stateRef||nextKey!==groupKey)revision++;
  stateRef=state;groups=next;groupKey=nextKey;if(!selected())pin=null;
 }
 function snapshot(){refresh();return Object.freeze({revision,groups,selected:selected()});}
 return Object.freeze({snapshot,selected(){refresh();return selected();},choose(id,signature,seenRevision){refresh(true);if(seenRevision!==revision||!groups.some(g=>g.id===id&&g.signature===signature))return null;pin={id,signature};return snapshot();},clear(seenRevision){refresh(true);if(seenRevision!==revision)return null;pin=null;return snapshot();}});
}

// Scoped R49 journal keyboard traversal; other modal focus policy unchanged.
const R49_FOCUS_SELECTOR='button:not([disabled]),a[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled]),summary,[tabindex="0"]';
function routeDetailsVisible49(element){
 for(let d=element.closest('details');d;d=d.parentElement?.closest('details')){
  const firstSummary=Array.from(d.children).find(child=>child.tagName==='SUMMARY');
  // Only the first summary is the native disclosure control. A closed
  // details descendant may expose a layout box but cannot receive focus.
  if(element.tagName==='SUMMARY'&&element.parentElement===d&&firstSummary!==element)return false;
  if(!d.open&&(!firstSummary||!firstSummary.contains(element)))return false;
 }
 return true;
}
export function cycleRouteJournalFocus49(panel,backward=false){
 const list=[...panel.querySelectorAll(R49_FOCUS_SELECTOR)].filter(e=>e.tabIndex>=0&&!e.closest('[hidden],[inert]')&&routeDetailsVisible49(e)&&e.getClientRects().length);
 if(!list.length)return false;const initial=document.activeElement,at=list.indexOf(initial),step=backward?-1:1;
 for(let offset=0;offset<list.length;offset++){
  const i=at<0?(backward?list.length-1-offset:offset):(at+step*(offset+1)+list.length*2)%list.length;
  const next=list[i];if(next===initial&&list.length>1)continue;
  try{next.focus({preventScroll:true});}catch{continue;}
  if(document.activeElement===next)return true;
 }
 // Don't trap by reporting success if browser refused every target.
 return false;
}
