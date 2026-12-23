import {settingsControls} from './campaign-settings.mjs';
import {DISTRICTS} from './campaign-content.mjs';
import world from '../../client/world.json' with {type:'json'};
import rpgLayout from './rpg-layout.json' with {type:'json'};
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n;};
const $=id=>document.getElementById(id);
const button=(label,handler,cls='camp-btn')=>{const b=el('button',cls,label);b.type='button';b.addEventListener('click',handler);return b;};
const svg=(tag,props={})=>{const n=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(props))n.setAttribute(k,v);return n;};
export function createCampaignUI({send,canvas,settings,audio,onClearKeys=()=>{}}){
 document.body.classList.add('campaign-running');
 document.body.classList.toggle('camp-reduce-motion',settings.reduceMotion);
 const hud=el('section','camp-hud');hud.id='campaign-hud';hud.setAttribute('aria-label','Состояние персонажа');hud.hidden=true;
 const district=el('small','camp-kicker','СЕКТОР VII'),name=el('strong','camp-player','Пилигрим'),rep=el('div','camp-rep'),status=el('p','camp-save-state','');
 hud.append(district,name,rep,status);document.body.append(hud);
 const isTouch=window.matchMedia?.('(pointer: coarse)').matches;
 const toolbar=el('nav','camp-tools');toolbar.setAttribute('aria-label','Игровые инструменты');toolbar.hidden=true;
 const note=el('div','camp-toast');note.hidden=true;note.setAttribute('role','status');document.body.append(note);
 let toastTimer=null;
 const toast=text=>{if(!text)return;note.textContent=text;note.hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>{note.hidden=true},5000);};
 const overlay=el('div','camp-modal');overlay.hidden=true;const panel=el('section','camp-dialog');panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');const kicker=el('small','camp-kicker'),title=el('h2','camp-heading'),close=button('×',()=>hide(),'camp-close');
 close.setAttribute('aria-label','Закрыть');const head=el('div','camp-dialog-head');head.append(kicker,title,close);
 const content=el('div','camp-content'),feedback=el('p','camp-feedback');feedback.setAttribute('role','status');panel.append(head,content,feedback);overlay.append(panel);document.body.append(overlay);
 let data=null,position=null,mode=null,mapMarker=null,mapObjectives=null,activeModal=null,selected=[],lastState='';
 const clearInput=()=>{onClearKeys();};
 function show(kind,heading,section='СЕКТОР VII'){
  if(mode&&mode!=='interaction'&&mode!==kind)send({type:'campaign-pause',paused:false});
  mode=kind;clearInput();overlay.hidden=false;panel.classList.toggle('camp-map-panel',kind==='map');kicker.textContent=section;title.textContent=heading;feedback.textContent='';content.replaceChildren();mapMarker=mapObjectives=null;
  if(kind!=='interaction')send({type:'campaign-pause',paused:true});
  close.focus({preventScroll:true});
 }
 function hide(notify=true){
  if(!mode)return;
  const previous=mode;mode=null;overlay.hidden=true;activeModal=null;mapMarker=mapObjectives=null;clearInput();
  if(notify){if(previous==='interaction')send({type:'campaign-close'});else send({type:'campaign-pause',paused:false});}
  if(canvas.isConnected)canvas.focus({preventScroll:true});
 }
 function inventory(){
  show('inventory','Инвентарь','ЛИЧНОЕ СНАРЯЖЕНИЕ');const grid=el('div','camp-inventory');
  const items=data?.items??[];
  if(!items.length)grid.append(el('p','camp-muted','У вас пока нет предметов. Получайте их во время поручений.'));
  for(const item of items){const card=el('article','camp-item');card.append(el('small','camp-kicker',item.kind==='equipment'?'СНАРЯЖЕНИЕ':item.kind==='document'?'ДОКУМЕНТ':'ГРУЗ / КОМПОНЕНТ'),el('h3','',item.name),el('p','',item.description),el('span','camp-quantity','× '+item.quantity));grid.append(card);}
  const money=el('p','camp-balance','Кредиты: '+(data?.credits??0)+' · Опыт: '+(data?.xp??0));content.append(money,grid);
 }
 function map(){
  show('map','Карта сектора','НАВИГАЦИЯ');const map=svg('svg',{viewBox:'-45 -45 90 90',role:'img','aria-label':'Карта Сектора VII'});
  map.append(svg('rect',{x:-43,z:-43,y:-43,width:86,height:86,fill:'#151a1b',stroke:'#997b4d','stroke-width':.2}));
  for(const [y,h,color] of [[-43,22,'#263538'],[-21,14,'#292d30'],[-7,25,'#3b3025'],[18,25,'#282c28']])map.append(svg('rect',{x:-43,y,width:86,height:h,fill:color}));
  for(const [x,z,w,d] of world.buildings)map.append(svg('rect',{x:x-w/2,y:z-d/2,width:w,height:d,fill:'#0c1013',stroke:'#887657','stroke-width':.17}));
  for(const [x,z,w,d] of [...world.barriers,...world.props,...rpgLayout.colliders])map.append(svg('rect',{x:x-w/2,y:z-d/2,width:w,height:d,fill:'#756249',opacity:.75}));
  if(!data?.flags?.permit)map.append(svg('path',{d:'M-43 -19 H43',stroke:'#bd795c','stroke-width':.6,'stroke-dasharray':'1 1'}));
  if(!data?.flags?.filter)map.append(svg('rect',{x:-4,y:-43,width:8,height:11,fill:'#bd795c',opacity:.22}));
  map.append(svg('path',{d:'M0 -40 V40',stroke:'#978766','stroke-width':.35,'stroke-dasharray':'1 1',opacity:.55}));
  for(const d of DISTRICTS){const t=svg('text',{x:0,y:d.z-2.5,'text-anchor':'middle','font-size':2.35,fill:'#e5d7ae'});t.textContent=d.title.toUpperCase();map.append(t);}
  mapObjectives=svg('g');map.append(mapObjectives);mapMarker=svg('circle',{r:1.4,fill:'#68d5d2',stroke:'#e7ffff','stroke-width':.4});map.append(mapMarker);
  const legend=el('div','camp-map-legend','● Вы · ◆ Задание · Север наверху');legend.append(el('p','camp-muted',data?.flags?.permit?'Северный проход открыт.':'Северный проход: требуется пропуск VII.'));
  content.append(map,legend);updateMap();
 }
 function updateMap(){
  if(!mapMarker||!position)return;
  mapMarker.setAttribute('cx',position.x);mapMarker.setAttribute('cy',position.z);
  mapObjectives.replaceChildren();for(const t of data?.objectives??[]){const marker=svg('rect',{x:t.x-1,y:t.z-1,width:2,height:2,fill:'#e1b969',transform:'rotate(45 '+t.x+' '+t.z+')'});mapObjectives.append(marker);}
 }
 function options(){
  show('settings','Настройки','ПАУЗА');content.append(settingsControls(settings,()=>audio.apply()),button('Сохранить игру',()=>send({type:'save'})),button('Вернуться в главное меню',()=>{
   send({type:'save'});location.assign('/xash/?solo=1&campaign=1');
  }));
 }
 function showInteraction(packet){
  if(!packet.open){if(mode==='interaction')hide(false);return;}
  activeModal=packet;show('interaction',packet.title,'ВЗАИМОДЕЙСТВИЕ');selected=[];content.append(el('p','camp-dialog-text',packet.text));
  const evidenceId=packet.target==='seal'?'entrySlip':packet.target?.startsWith('cargo-')?'invoice':packet.target==='repair'?'maintenance':null;
  const evidence=data?.items?.find(item=>item.id===evidenceId);
  if(evidence){const details=el('details','camp-evidence');const summary=el('summary','',evidence.name+' · посмотреть документ');details.append(summary,el('p','',evidence.description));content.append(details);}
  const hint=packet.hint?el('p','camp-hint',packet.hint):null;if(hint){hint.hidden=true;content.append(button('Показать подсказку',()=>{hint.hidden=!hint.hidden;},'camp-btn camp-secondary'),hint);}
  if(packet.kind==='sequence'){
   const chain=el('div','camp-chain'),grid=el('div','camp-options');const draw=()=>{chain.replaceChildren();for(let i=0;i<3;i++){const node=packet.nodes.find(n=>n.id===selected[i]);chain.append(el('span','camp-slot',node?.label??('Шаг '+(i+1))));}
    for(const b of grid.querySelectorAll('button'))b.disabled=selected.includes(b.dataset.node)||selected.length>=3;check.disabled=selected.length!==3;};
   for(const n of packet.nodes){const b=button(n.label,()=>{if(selected.length<3&&!selected.includes(n.id)){selected.push(n.id);draw();}},'camp-node');b.dataset.node=n.id;grid.append(b);}
   const check=button('Проверить контур',()=>{send({type:'campaign-answer',answer:[...selected]});},'camp-btn camp-primary');content.append(chain,grid,button('Сбросить цепь',()=>{selected=[];feedback.textContent='';draw();},'camp-btn camp-secondary'),check);draw();
  }else{
   const list=el('div','camp-options');for(const option of packet.options??[]){const b=button(option.label,()=>{send({type:'campaign-answer',answer:option.id});},'camp-option');b.append(el('small','',option.detail));list.append(b);}content.append(list);
  }
 }
 function epilogue(){
  if(!data?.completed)return;
  show('epilogue','Сектор стабилизирован','ЭПИЗОД ЗАВЕРШЁН');content.append(el('h3','camp-ending',data.ending),el('p','camp-dialog-text','Вокс-сеть снова работает. Последствия ваших решений останутся с жителями сектора.'),el('p','camp-balance',data.credits+' кр. · '+data.xp+' XP'),el('p','', 'Десятина: '+({report:'официальный доклад',bargain:'согласованный возврат',mercy:'помощь жителям'}[data.decisions.tithe]||'—')),el('p','','Итог: '+(data.decisions.report==='truth'?'правдивый отчёт':'официальный отчёт')),button('Исследовать сектор',()=>hide(),'camp-btn camp-primary'));
 }
 function toggle(kind,fn){if(mode==='interaction')return;if(mode===kind){hide();return;}fn();}
 toolbar.append(button(isTouch?'Инвентарь':'I · Инвентарь',()=>toggle('inventory',inventory)),button(isTouch?'Карта':'M · Карта',()=>toggle('map',map)),button('Сохранить',()=>send({type:'save'})),button('Настройки',()=>toggle('settings',options)));
 document.body.append(toolbar);
 function receive(packet){
  if(packet.type==='campaign-modal'){showInteraction(packet);return;}
  if(packet.type==='campaign-feedback'){feedback.textContent=packet.message;audio.notify('failure');return;}
  if(packet.type==='campaign-notice'){toast(packet.message);return;}
  if(packet.type!=='campaign')return;
  const previous=data;data=packet;hud.hidden=toolbar.hidden=false;document.body.dataset.campaignStage=packet.stage??'complete';document.body.dataset.campaignPower=String(packet.flags?.power===true);document.body.dataset.campaignPermit=String(packet.flags?.permit===true);document.body.dataset.campaignFilter=String(packet.flags?.filter===true);
  rep.textContent='Администратум '+(packet.reputation.authority>=0?'+':'')+packet.reputation.authority+' · Жители '+(packet.reputation.residents>=0?'+':'')+packet.reputation.residents;
  status.textContent=packet.saveStatus==='saved'?'Сохранено':packet.saveStatus==='unavailable'?'Сохранение недоступно':'';
  if(packet.message){toast(packet.message);if(previous&&previous.stage!==packet.stage)audio.notify('success');}
  if(mode==='inventory')inventory();if(mode==='map')updateMap();
  if(packet.completed&&previous&&!previous.completed)epilogue();
 }
 function update(p){
  position=p;if(new URLSearchParams(location.search).get('debug')==='1'){document.body.dataset.campaignX=p.x.toFixed(3);document.body.dataset.campaignZ=p.z.toFixed(3);document.body.dataset.campaignPose=p.pose;}if(name.textContent!==p.name)name.textContent=p.name;const districtName=p.z<-21?'МАНУФАКТОРИУМ':p.z<-7?'ВОРОТА VII':p.z<18?'НИЖНИЙ РЫНОК':'ТРАНЗИТНЫЙ ЯРУС';
  if(districtName!==lastState){district.textContent=districtName;document.body.dataset.campaignDistrict=districtName;lastState=districtName;}
  if(mode==='map')updateMap();audio.state(p,data?.flags);
 }
 function key(e){
  if(e.repeat||e.ctrlKey||e.altKey||e.metaKey)return false;
  if(mode){if(e.code==='Escape'){hide();return true;}return ['KeyW','KeyA','KeyS','KeyD','KeyQ','KeyE','KeyF','KeyR','KeyJ','KeyI','KeyM','Space','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)&&!e.target?.closest?.('button,input,select');}
  if(e.target?.closest?.('input,select,textarea'))return false;
  if(e.code==='KeyI'){inventory();return true;}
  if(e.code==='KeyM'){map();return true;}
  if(e.code==='Escape'&&!document.querySelector('.npc-panel:not([hidden])')){options();return true;}
  return false;
 }
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&data){send({type:'save'});clearInput();}});
 return {receive,update,key,blocked:()=>Boolean(mode),get data(){return data;}};
}
