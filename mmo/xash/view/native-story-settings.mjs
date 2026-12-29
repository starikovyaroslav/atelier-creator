import {movementSettingsControls} from './native-movement-profile.mjs';
import {nativeCamera} from './native-camera.mjs';
import {readSettings,writeSettings,applyPresentationPreferences,presentationPreferencesControls} from './campaign-settings.mjs';
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
export function nativeStorySettings(engine,{onApply=()=>{},soundAvailable=null,audioCategories=null}={}){
 const settings=readSettings(),camera=nativeCamera(engine,settings);
 const apply=()=>{for(const [name,value] of [['sensitivity',settings.sensitivity*2],['default_fov',settings.fov],['m_pitch',settings.invertY?-.022:.022]])engine.em.command(name+' '+Number(value).toFixed(3));writeSettings(settings);applyPresentationPreferences(settings);onApply(settings);};
 apply();
 const panel=()=>{
  const form=el('div','arrival-settings');form.append(camera.control(),movementSettingsControls(settings,writeSettings),presentationPreferencesControls(settings,writeSettings));
  const add=(name,key,type,min,max,step)=>{const row=el('label','arrival-setting'),input=el('input');input.type=type;row.append(el('span','',name),input);
   if(type==='checkbox')input.checked=settings[key];else{input.min=min;input.max=max;input.step=step;input.value=settings[key];}
   input.oninput=()=>{settings[key]=type==='checkbox'?input.checked:Number(input.value);apply();};form.append(row);};
  add('Чувствительность мыши','sensitivity','range',.4,2,.1);add('Угол обзора','fov','range',75,110,1);add('Инверсия мыши','invertY','checkbox');add('Уменьшить движение камеры','reduceMotion','checkbox');add('Динамические свет и эффекты','atriumEffects','checkbox');if(soundAvailable!==null){form.append(el('p','arrival-control-legend',soundAvailable?'Звуковые категории':'Оригинальные звуковые материалы пока не подключены.'));add('Без звука','muted','checkbox');if(soundAvailable){add('Общая громкость','volume','range',0,1,.05);add('Окружение','audioAmbience','range',0,1,.05);add('Эффекты','audioEffects','range',0,1,.05);if(audioCategories===null||audioCategories.includes('voice'))add('Речь','audioVoice','range',0,1,.05);}}
  const row=el('label','arrival-setting'),quality=el('select');row.append(el('span','','Разрешение при следующем запуске'),quality);
  for(const [v,name] of [[.6,'60%'],[.85,'85%'],[1,'100%']]){const opt=el('option','',name);opt.value=v;quality.append(opt);}quality.value=settings.quality;quality.onchange=()=>{settings.quality=Number(quality.value);writeSettings(settings);};form.append(row);
  return form;
 };
 const fullscreen=()=>{const b=el('button','arrival-option',document.fullscreenElement?'Выйти из полного экрана':'На весь экран');b.type='button';b.onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();b.textContent=document.fullscreenElement?'Выйти из полного экрана':'На весь экран';}catch{b.textContent='Полноэкранный режим недоступен';}};return b;};
 return{settings,panel,fullscreen,camera};
}
