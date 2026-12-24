import layout from './shift-vii-layout.json' with {type:'json'};
import {PanelSession,PANEL_CHANNELS} from './shift-panel-contract.mjs';
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
export async function loadShiftIndicator(engine,{directory,foundation,prefix,slot,modes}){
 const base='/xash/shift/'+directory+'/',manifest=await fetch(base+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет панели');return r.json();}),f=foundation;
 const anchor=[(f.x[0]+f.x[1])/2,f.y[1]+.13,(f.z[0]+f.z[1])/2];
 if(manifest.version!==1||!Array.isArray(manifest.entries)||manifest.entries.length!==modes.length||new Set(manifest.entries.map(e=>e.mode)).size!==modes.length)throw Error('Неверный набор панели');
 const fs=engine.em.FS,dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 for(const entry of manifest.entries){
  const id=prefix+entry.mode;
  if(!modes.includes(entry.mode)||entry.id!==id||entry.file!==id+'.mdl'||!Array.isArray(entry.anchor)||entry.anchor.length!==3||entry.anchor.some((x,i)=>Math.abs(x-anchor[i])>.001)||!Number.isInteger(entry.bytes)||entry.bytes<244||entry.bytes>1048576||!/^[a-f0-9]{64}$/.test(entry.sha256))throw Error('Неверная модель панели');
  const bytes=new Uint8Array(await fetch(base+entry.file).then(r=>{if(!r.ok)throw Error('Нет модели панели');return r.arrayBuffer();})),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join(''),d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  if(bytes.length!==entry.bytes||String.fromCharCode(...bytes.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes.length||hash!==entry.sha256)throw Error('Модель панели не прошла проверку');
  fs.writeFile(dir+'/'+entry.file,bytes);
 }
 let current=null;
 return{show(mode){if(!modes.includes(mode)||mode===current)return;current=mode;engine.em.command('hive_static '+slot+' '+prefix+mode+' '+[anchor[0]*36,-anchor[2]*36,anchor[1]*36,0,0].map(n=>n.toFixed(3)).join(' '));document.body.dataset[directory==='panel'?'shiftPanelMode':'shiftRationMode']=mode;}};
}
export const loadShiftPanel=engine=>loadShiftIndicator(engine,{directory:'panel',foundation:layout.heroProps.panel.foundation,prefix:'shift_panel_',slot:0,modes:['idle','mismatch','matched']});
export const loadShiftRation=engine=>loadShiftIndicator(engine,{directory:'ration',foundation:layout.heroProps.ration.foundation,prefix:'shift_ration_',slot:1,modes:['wait','legal','witness','legal_paid','witness_paid']});
export function createPanelUI(onCommit,onMode,{assisted=false}={}){
 const session=new PanelSession(),root=el('section','shift-panel-workbench'),title=el('h3','shift-object-title','Сигнальный узел VII'),channels=el('div','shift-panel-channels'),turns=el('div','shift-panel-multipliers'),display=el('div','shift-panel-reading'),feedback=el('p','shift-object-feedback'),confirm=el('button','arrival-option','Сверить показания');
 feedback.setAttribute('aria-live','polite');confirm.type='button';confirm.dataset.panelConfirm='true';
 const choose=(label,key,value,change)=>{const b=el('button','arrival-option',label);b.type='button';b.dataset[key]=String(value);b.onclick=()=>{change(value);onMode('idle');render();feedback.textContent='Настройка изменена. Сверьте показания.';};return b;};
 for(const c of PANEL_CHANNELS)channels.append(choose(c.id+' · сектор '+c.sector,'panelChannel',c.id,v=>session.select(v)));
 for(const v of [1,2,3,4])turns.append(choose('×'+v,'panelMultiplier',v,v=>session.turn(v)));
 function render(){const row=session.reading;display.textContent='Импульсы: '+row.pulses+' / расчёт: '+row.measured.toFixed(1)+' / ожидаемая отметка: '+row.expected;for(const b of channels.children)b.setAttribute('aria-pressed',String(b.dataset.panelChannel===session.channel));for(const b of turns.children)b.setAttribute('aria-pressed',String(Number(b.dataset.panelMultiplier)===session.multiplier));}
 confirm.onclick=()=>{const ok=session.confirm();onMode(session.result);feedback.textContent=ok?'Отметка подтверждена.':'Сигнал не совпал. Проверьте сектор и кратность; можно повторить.';if(ok&&!onCommit(session.proof()))feedback.textContent='Не удалось сохранить. Повторите сверку.';};
 if(assisted){const diagnose=el('button','arrival-option','Самодиагностика линии VII');diagnose.type='button';diagnose.onclick=()=>{session.select('B');session.turn(2);render();feedback.textContent='Диагностика настроила линию и делитель. Проверьте показания и подтвердите.';};root.append(diagnose);}
 root.append(title,el('p','','Выберите линию нужного сектора и делитель импульсов, при котором расчёт совпадёт с контрольной отметкой.'),el('small','','Линия сигнала'),channels,el('small','','Делитель импульсов'),turns,display,feedback,confirm);render();onMode('idle');return{element:root,close:()=>session.close()};
}
