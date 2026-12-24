// One safe keyboard profile across native worlds. Actual movement remains
// GoldSrc bind commands; no synthetic input or JS physics.
export const STORY_DEFAULT_BINDINGS=Object.freeze({forward:'KeyW',back:'KeyS',left:'KeyA',right:'KeyD',jump:'Space',crouch:'ControlLeft',slow:'ShiftLeft',interact:'KeyE',talk:'KeyF',journal:'KeyI',camera:'KeyV'});
const allowed=Object.freeze([...Array.from('ABCDEFGHIJKLMNOPQRSTUVWXYZ').filter(c=>c!=='P').map(c=>'Key'+c),'Space','ControlLeft','ShiftLeft']);
const labels={forward:'Вперёд',back:'Назад',left:'Шаг влево',right:'Шаг вправо',jump:'Прыжок',crouch:'Присед',slow:'Медленно',interact:'Действие',talk:'Быстрый разговор',journal:'Дело',camera:'Вид камеры'};
const engine={forward:'+forward',back:'+back',left:'+moveleft',right:'+moveright',jump:'+jump',crouch:'+duck',slow:'+speed'};
const nativeKey=code=>code==='Space'?'SPACE':code==='ControlLeft'?'CTRL':code==='ShiftLeft'?'SHIFT':code.slice(3).toLowerCase();
const normal=code=>code==='ControlRight'?'ControlLeft':code==='ShiftRight'?'ShiftLeft':code;
export const keyLabel=code=>({Space:'Space',ControlLeft:'Ctrl',ShiftLeft:'Shift'}[code]??(code?.startsWith('Key')?code.slice(3):code));
export function normalizeStoryBindings(raw){
 const v={...STORY_DEFAULT_BINDINGS};if(raw&&typeof raw==='object')for(const id of Object.keys(v))if(allowed.includes(raw[id]))v[id]=raw[id];
 return new Set(Object.values(v)).size===Object.keys(v).length?v:{...STORY_DEFAULT_BINDINGS};
}
export function setStoryBinding(profile,id,code){const old=normalizeStoryBindings(profile);if(!Object.hasOwn(old,id)||!allowed.includes(code))return null;if(Object.keys(old).some(k=>k!==id&&old[k]===code))return null;return {...old,[id]:code};}
export function isCustomStoryBindings(profile){const v=normalizeStoryBindings(profile);return Object.keys(v).some(k=>v[k]!==STORY_DEFAULT_BINDINGS[k]);}
export function canonicalStoryCode(code,profile){
 const n=normal(code),v=normalizeStoryBindings(profile);
 if(!isCustomStoryBindings(v))return code;
 for(const [id,k] of Object.entries(v))if(k===n)return STORY_DEFAULT_BINDINGS[id];
 if(n==='KeyC'&&v.crouch==='ControlLeft')return 'KeyC';
 if(n==='KeyJ'&&v.journal==='KeyI')return 'KeyJ';
 return Object.values(STORY_DEFAULT_BINDINGS).includes(n)||n==='KeyC'||n==='KeyJ'?'UnboundStoryKey':code;
}
export function nativeStoryBindingCommands(profile){
 const v=normalizeStoryBindings(profile);
 if(!isCustomStoryBindings(v))return [];
 // Drop old action/movement bindings, then bind only verified engine tokens.
 const keys=new Set([...Object.values(STORY_DEFAULT_BINDINGS),...Object.values(v),'KeyC','KeyJ']);
 const cmds=[...keys].map(code=>'unbind '+nativeKey(code));
 for(const [id,command] of Object.entries(engine))cmds.push('bind '+nativeKey(v[id])+' '+command);
 if(v.crouch==='ControlLeft'&&!Object.values(v).includes('KeyC'))cmds.push('bind c +duck');
 return cmds;
}
export function storyBindingLegend(v){v=normalizeStoryBindings(v);return [v.forward,v.left,v.back,v.right].map(keyLabel).join('')+' · движение   '+keyLabel(v.jump)+' · прыжок   '+keyLabel(v.crouch)+' · присед   '+keyLabel(v.interact)+' · действие   '+keyLabel(v.talk)+' · разговор   '+keyLabel(v.camera)+' · камера   '+keyLabel(v.journal)+' · дело';}
export function storyBindingControls(settings,save){
 const details=document.createElement('details');details.className='story-key-details';const summary=document.createElement('summary');summary.textContent='Переназначить клавиши (со следующего входа)';const group=document.createElement('fieldset');group.className='story-bindings';details.append(summary,group);
 const msg=document.createElement('small');msg.setAttribute('role','status');const selects={};
 function sync(){const current=normalizeStoryBindings(settings.bindings);for(const [id,s] of Object.entries(selects))s.value=current[id];}
 for(const [id,label] of Object.entries(labels)){const row=document.createElement('label');row.className='arrival-setting';const span=document.createElement('span');span.textContent=label;const select=document.createElement('select');select.setAttribute('aria-label','Клавиша: '+label);
 for(const key of allowed){const o=document.createElement('option');o.value=key;o.textContent=keyLabel(key);select.append(o);}selects[id]=select;row.append(span,select);group.append(row);select.onchange=()=>{const next=setStoryBinding(settings.bindings,id,select.value);if(!next){msg.textContent='Эта клавиша уже назначена. Выберите другую.';sync();return;}settings.bindings=next;save(settings);msg.textContent='Применится при следующем запуске.';sync();};}
 const reset=document.createElement('button');reset.type='button';reset.className='arrival-close';reset.textContent='Сбросить клавиши';reset.onclick=()=>{settings.bindings={...STORY_DEFAULT_BINDINGS};save(settings);sync();msg.textContent='Восстановлены стандартные клавиши.';};group.append(reset,msg);sync();return details;
}
