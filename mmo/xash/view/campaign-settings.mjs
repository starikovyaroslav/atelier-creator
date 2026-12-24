import {normalizeStoryBindings} from './story-bindings.mjs';
const KEY='hive.campaign.settings.v1';
export const DEFAULT_SETTINGS={quality:0.85,volume:0.55,audioAmbience:1,audioEffects:1,audioVoice:1,muted:false,sensitivity:1,fov:90,invertY:false,subtitles:true,reduceMotion:false,atriumEffects:true,camera:'first',movement:'measured',wheelJump:false,bindings:normalizeStoryBindings(null),subtitleScale:1,highContrast:false};
export function readSettings(){
 try{const p=JSON.parse(localStorage.getItem(KEY)||'{}');return {quality:[.6,.85,1].includes(p.quality)?p.quality:.85,volume:Number.isFinite(p.volume)?Math.max(0,Math.min(1,p.volume)):.55,audioAmbience:Number.isFinite(p.audioAmbience)?Math.max(0,Math.min(1,p.audioAmbience)):1,audioEffects:Number.isFinite(p.audioEffects)?Math.max(0,Math.min(1,p.audioEffects)):1,audioVoice:Number.isFinite(p.audioVoice)?Math.max(0,Math.min(1,p.audioVoice)):1,muted:p.muted===true,sensitivity:Number.isFinite(p.sensitivity)?Math.max(.4,Math.min(2,p.sensitivity)):1,fov:Number.isFinite(p.fov)?Math.max(75,Math.min(110,Math.round(p.fov))):90,invertY:p.invertY===true,subtitles:p.subtitles!==false,reduceMotion:p.reduceMotion===true,atriumEffects:p.atriumEffects!==false,camera:p.camera==='third'?'third':'first',movement:p.movement==='classic'?'classic':'measured',wheelJump:p.wheelJump===true,bindings:normalizeStoryBindings(p.bindings),subtitleScale:[.9,1,1.2,1.4].includes(p.subtitleScale)?p.subtitleScale:1,highContrast:p.highContrast===true};}
 catch{return {...DEFAULT_SETTINGS};}
}
export function writeSettings(settings){try{localStorage.setItem(KEY,JSON.stringify(settings));}catch{/* browser storage disabled */}}
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
export function applyPresentationPreferences(settings,body=globalThis.document?.body){if(!body)return;body.classList.toggle('camp-reduce-motion',settings.reduceMotion===true);body.classList.toggle('story-high-contrast',settings.highContrast===true);body.style.setProperty('--story-subtitle-scale',String(settings.subtitleScale??1));}
export function presentationPreferencesControls(settings,save){
 const set=el('fieldset','story-bindings'),legend=el('legend','','Читаемость');set.append(legend);
 const row=(label,control)=>{const n=el('label','arrival-setting');n.append(el('span','',label),control);set.append(n);};
 const size=el('select');for(const [v,ln] of [[.9,'Компактный'],[1,'Обычный'],[1.2,'Крупный'],[1.4,'Очень крупный']]){const o=el('option','',ln);o.value=v;size.append(o);}size.value=settings.subtitleScale??1;size.onchange=()=>{settings.subtitleScale=Number(size.value);applyPresentationPreferences(settings);save(settings);};row('Размер текста реплик',size);
 const contrast=el('input');contrast.type='checkbox';contrast.checked=settings.highContrast;contrast.onchange=()=>{settings.highContrast=contrast.checked;applyPresentationPreferences(settings);save(settings);};row('Высокий контраст текста',contrast);
 return set;
}
export function settingsControls(settings,onChange=()=>{}){
 const form=el('div','camp-settings');
 const update=(key,value)=>{settings[key]=value;writeSettings(settings);applyPresentationPreferences(settings);onChange(settings);};
 const row=(name,input,note)=>{const label=el('label','camp-setting'),wrap=el('span','',name);label.append(wrap,input);if(note)label.append(el('small','',note));form.append(label);return label;};
 const quality=el('select');for(const [value,title] of [[.6,'Низкое (60%)'],[.85,'Среднее (85%)'],[1,'Высокое (100%)']]){const opt=el('option','',title);opt.value=value;quality.append(opt);}quality.value=settings.quality;quality.addEventListener('change',()=>update('quality',Number(quality.value)));row('Разрешение рендера',quality,'Применится при следующем входе.');
 const volume=el('input');volume.type='range';volume.min=0;volume.max=1;volume.step=.05;volume.value=settings.volume;volume.addEventListener('input',()=>update('volume',Number(volume.value)));row('Громкость',volume);
 const sens=el('input');sens.type='range';sens.min=.4;sens.max=2;sens.step=.1;sens.value=settings.sensitivity;sens.addEventListener('input',()=>update('sensitivity',Number(sens.value)));row('Чувствительность камеры',sens);
 if(new URLSearchParams(location.search).get('fps')==='1'){
  const fov=el('input');fov.type='range';fov.min=75;fov.max=110;fov.step=1;fov.value=settings.fov;row('Угол обзора (FOV)',fov,'75–110° по горизонтали в базовом формате.');fov.addEventListener('input',()=>update('fov',Number(fov.value)));
  const invert=el('input');invert.type='checkbox';invert.checked=settings.invertY;row('Инверсия вертикали мыши',invert);invert.addEventListener('change',()=>update('invertY',invert.checked));
 }
 for(const [key,title] of [['muted','Без звука'],['reduceMotion','Уменьшить эффекты и движение интерфейса']]){const input=el('input');input.type='checkbox';input.checked=settings[key];input.addEventListener('change',()=>update(key,input.checked));row(title,input);}
 form.append(presentationPreferencesControls(settings,writeSettings));return form;
}
