const KEY='hive.campaign.settings.v1';
export const DEFAULT_SETTINGS={quality:0.85,volume:0.55,muted:false,sensitivity:1,subtitles:true,reduceMotion:false};
export function readSettings(){
 try{const p=JSON.parse(localStorage.getItem(KEY)||'{}');return {quality:[.6,.85,1].includes(p.quality)?p.quality:.85,volume:Number.isFinite(p.volume)?Math.max(0,Math.min(1,p.volume)):.55,muted:p.muted===true,sensitivity:Number.isFinite(p.sensitivity)?Math.max(.4,Math.min(2,p.sensitivity)):1,subtitles:p.subtitles!==false,reduceMotion:p.reduceMotion===true};}
 catch{return {...DEFAULT_SETTINGS};}
}
export function writeSettings(settings){try{localStorage.setItem(KEY,JSON.stringify(settings));}catch{/* browser storage disabled */}}
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
export function settingsControls(settings,onChange=()=>{}){
 const form=el('div','camp-settings');
 const update=(key,value)=>{settings[key]=value;writeSettings(settings);document.body.classList.toggle('camp-reduce-motion',settings.reduceMotion);onChange(settings);};
 const row=(name,input,note)=>{const label=el('label','camp-setting'),wrap=el('span','',name);label.append(wrap,input);if(note)label.append(el('small','',note));form.append(label);return label;};
 const quality=el('select');for(const [value,title] of [[.6,'Низкое (60%)'],[.85,'Среднее (85%)'],[1,'Высокое (100%)']]){const opt=el('option','',title);opt.value=value;quality.append(opt);}quality.value=settings.quality;quality.addEventListener('change',()=>update('quality',Number(quality.value)));row('Разрешение рендера',quality,'Применится при следующем входе.');
 const volume=el('input');volume.type='range';volume.min=0;volume.max=1;volume.step=.05;volume.value=settings.volume;volume.addEventListener('input',()=>update('volume',Number(volume.value)));row('Громкость',volume);
 const sens=el('input');sens.type='range';sens.min=.4;sens.max=2;sens.step=.1;sens.value=settings.sensitivity;sens.addEventListener('input',()=>update('sensitivity',Number(sens.value)));row('Чувствительность камеры',sens);
 for(const [key,title] of [['muted','Без звука'],['reduceMotion','Уменьшить эффекты и движение интерфейса']]){const input=el('input');input.type='checkbox';input.checked=settings[key];input.addEventListener('change',()=>update(key,input.checked));row(title,input);}
 return form;
}
