import {writeSettings} from './campaign-settings.mjs';
// Native GoldSrc chase camera. Game movement and interaction remain tied to
// the player's eye, not the displaced render camera. Cutscenes own the view.
export function nativeCamera(engine,settings){
 let mode=settings.camera==='third'?'third':'first',active=false;
 const apply=()=>{
  const third=active&&mode==='third';
  engine.em.command('hive_camera_mode '+(third?'1':'0'));
  document.body.dataset.cameraMode=third?'third':'first';
 };
 function set(value){mode=value==='third'?'third':'first';settings.camera=mode;writeSettings(settings);apply();}
 function control(){const row=document.createElement('label');row.className='arrival-setting';const title=document.createElement('span');title.textContent='Вид камеры (V)';const select=document.createElement('select');for(const [value,text] of [['first','От первого лица'],['third','От третьего лица']]){const option=document.createElement('option');option.value=value;option.textContent=text;select.append(option);}select.value=mode;select.onchange=()=>set(select.value);row.append(title,select);return row;}
 return {control,toggle:()=>set(mode==='first'?'third':'first'),resume(){active=true;apply();},suspend(){active=false;apply();}};
}
