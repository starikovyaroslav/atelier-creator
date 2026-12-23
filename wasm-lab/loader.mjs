import {patchLabMapModel} from '../src/goldsrc/map.mjs';
import {getAppearance,selectModelAnimation,asPlayerModel} from '../src/goldsrc/transfer.mjs';
import {unzipSync} from 'fflate';
import {Xash3D} from './runtime/upstream/xash3d.js';
const $=id=>document.getElementById(id);
const log=$('log'),status=$('status');
const canvas=$('canvas');
// Do not let SDL's global keydown handler consume keyboard activation of HTML controls.
for(const type of ['keydown','keyup','keypress'])window.addEventListener(type,event=>{
 if(event.target instanceof HTMLElement&&event.target.closest('button,input,select,a,summary'))event.stopImmediatePropagation();
},true);
let engine,baseMap,current,pending;
let reloadCounter=0;
let playerMode=false;
const mappings={
 'xash.wasm':'xash.wasm','filesystem_stdio.wasm':'filesystem_stdio.wasm',
 'libref_webgl2.wasm':'libref_webgl2.wasm',
 'cl_dlls/menu_emscripten_wasm32.wasm':'libmenu.wasm',
 'dlls/hl_emscripten_wasm32.wasm':'hl_emscripten_wasm32.wasm',
 'cl_dlls/client_emscripten_wasm32.wasm':'client_emscripten_wasm32.wasm'
};
const dir=new URL('./',import.meta.url);
const hostedAssets=typeof __ATELIER_HOSTED_ASSETS__==='undefined'?null:__ATELIER_HOSTED_ASSETS__;
const runtime=name=>new URL(name,dir).href;
const remoteRuntime=new Map();
async function runtimeBytes(name){
 const remote=hostedAssets?.[name];if(!remote)return fetchBytes(runtime(name));
 const bytes=await fetchBytes(remote.url);
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
 if(hash!==remote.hash)throw new Error('SHA-256: '+name);
 return bytes;
}
async function prepareHostedRuntime(){
 if(!hostedAssets||remoteRuntime.size)return;
 const entries=await Promise.all([...new Set(Object.values(mappings))].map(async name=>[name,await runtimeBytes(name)]));
 for(const [name,bytes] of entries)remoteRuntime.set(name,URL.createObjectURL(new Blob([bytes],{type:'application/wasm'})));
}
const playEntry=new URLSearchParams(location.search).get('play')==='1';
$('player-mode').checked=playEntry;
if(hostedAssets)$('download-hint').textContent='Первый запуск: около 40 МБ ресурсов из сети.';
if(playEntry)$('launch-description').textContent='Ваш образ уже сохранён. Начните игру и управляйте персонажем от третьего лица.';
function launchState(mode){
 document.body.classList.toggle('status-error',mode==='error');
 $('launch-panel').hidden=mode==='running';$('focus-game').hidden=mode!=='running';
 $('demo').textContent=mode==='loading'?'Загрузка…':mode==='error'?'Повторить запуск':'Начать игру';
 $('launch-title').textContent=mode==='loading'?'Загружаем комнату':mode==='error'?'Не удалось запустить игру':'Ваш персонаж готов';
 $('demo').disabled=mode==='loading'||mode==='running';
 if(mode==='error'){$('advanced').open=true;$('launch-description').textContent=status.textContent;}
 if(mode==='loading')$('launch-description').textContent='Подождите немного. Загружаем ресурсы и запускаем движок.';
}
if(!playEntry){getAppearance().then(a=>{if(!a)$('launch-description').textContent='Доступна демонстрационная комната. Чтобы играть своим образом, сначала выберите персонажа в редакторе.';}).catch(()=>{});}


const fetchBytes=async url=>{const res=await fetch(url);if(!res.ok)throw new Error(res.status+' '+url);return new Uint8Array(await res.arrayBuffer());};
function append(line){log.textContent+=(log.textContent?'\n':'')+line; log.scrollTop=log.scrollHeight;}
function write(fs,path,bytes){fs.mkdirTree(path.slice(0,path.lastIndexOf('/')));fs.writeFile(path,bytes);}
function sanitize(name){
 const p=name.replaceAll('\\','/').replace(/^\.\//,'');
 if(p.startsWith('/')||p.split('/').some(part=>part==='..'))throw new Error('Недопустимый путь в архиве: '+p);
 return p;
}
function appearanceLabel(appearance,animation){
 return appearance?'Текущий образ: '+(appearance.state?.head==='robot'?'синтетик':'человек')+' · '+appearance.stats.triangles+' треугольников · '+(animation==='walk'?'ходьба':'ожидание'):'Демонстрационный статичный образ';
}
function setActive(entry){
 current=entry;document.body.dataset.appearance=entry.appearance?'custom':'baseline';
 document.body.dataset.animation=entry.animation;document.body.dataset.revision=String(entry.appearance?.savedAt??0);
 document.body.dataset.map=entry.mapName;$('appearance').textContent=appearanceLabel(entry.appearance,entry.animation);
}
function installPlayerModel(fs,appearance,name){
 if(!playerMode||!appearance||appearance.stats?.bones<10)return;
 const model=asPlayerModel(appearance.bytes);
 write(fs,'/rodir/valve/models/player.mdl',model);
 write(fs,'/rodir/valve/models/player/'+name+'/'+name+'.mdl',model);
}
function onConnected(){
 if(pending&&!pending.spawned)return;
 if(pending){
  const old=current;clearTimeout(pending.timer);const entry=pending;pending=undefined;setActive(entry);
  if(old?.temporary){try{engine.em.FS.unlink(old.modelPath);engine.em.FS.unlink(old.mapPath);}catch{/* map already released */}}
 }
 status.textContent='Игра запущена. Нажмите на сцену, чтобы управлять.';launchState('running');
 document.body.dataset.running='true';
 if(playerMode&&current?.appearance){
  queueMicrotask(()=>{try{for(const cmd of ['thirdperson','cam_idealyaw 0','cam_idealpitch 10','cam_idealdist 96','cam_snapto 1'])engine.em.command(cmd);}
  catch(error){append('Камера третьего лица: '+error.message);}});
 }
 $('animation').disabled=false;$('apply-latest').disabled=false;canvas.focus();
}
async function applyLatest(){
 if(!engine?.running||pending||!current)return;
 $('apply-latest').disabled=true;$('animation').disabled=true;
 let newEntry;
 try{
  const appearance=await getAppearance();if(!appearance)throw new Error('Сначала сохраните образ в редакторе');
  const animation=appearance.stats?.sequences>1?$('animation').value:'idle';
  if(current.appearance?.savedAt===appearance.savedAt&&current.animation===animation){status.textContent='Этот образ и анимация уже открыты.';return;}
  const id=String(++reloadCounter).padStart(6,'0'),mapName='atelier_u'+id;
  const modelName='models/atelier_'+id+'.mdl',modelPath='/rodir/valve/'+modelName,mapPath='/rodir/valve/maps/'+mapName+'.bsp';
  newEntry={appearance,animation,mapName,modelPath,mapPath,temporary:true,spawned:false};
  const fs=engine.em.FS;
  write(fs,newEntry.modelPath,selectModelAnimation(appearance.bytes,animation));
  write(fs,newEntry.mapPath,patchLabMapModel(baseMap,modelName));
  if(playerMode){const name='atelier'+id;installPlayerModel(fs,appearance,name);engine.em.command('model '+name);}
  pending=newEntry;
  status.textContent='Перезагрузка сцены с новым образом…';document.body.dataset.running='false';
  engine.em.command('map '+mapName);
  newEntry.timer=setTimeout(()=>{
   if(pending!==newEntry)return;
   pending=undefined;
   status.textContent='Не дождались загрузки. Восстанавливаем предыдущую сцену.';
   try{engine.em.command('map '+current.mapName);}catch(e){status.textContent='Ошибка восстановления: '+e.message;}
   $('apply-latest').disabled=false;$('animation').disabled=false;
  },20000);
 }catch(error){
  if(pending===newEntry)pending=undefined;
  status.textContent='Не удалось применить образ. Предыдущая модель сохранена. '+error.message;
 }finally{if(!pending){$('apply-latest').disabled=false;$('animation').disabled=false;}}
}
async function run(zip){
 if(engine)return;
 launchState('loading');delete window.atelierLabError;
 $('start').disabled=true;$('demo').disabled=true;$('game').disabled=true;$('animation').disabled=true;$('player-mode').disabled=true; status.textContent='Подготовка WebAssembly…';
 try{
  if(zip.byteLength>256*1024*1024)throw new Error('ZIP превышает 256 МиБ; используйте минимальный набор игровых ресурсов.');
  let expanded=0;
  const files=unzipSync(zip,{filter:entry=>{
   const name=sanitize(entry.name);
   if(!name.startsWith('valve/')||name.endsWith('/'))return false;
   expanded+=entry.originalSize;
   if(!Number.isSafeInteger(expanded)||expanded>512*1024*1024)throw new Error('Размер распакованных ресурсов превышает 512 МиБ.');
   return true;
  }}), names=Object.keys(files).map(sanitize);
  if(!names.some(name=>name.startsWith('valve/')&&!name.endsWith('/')))throw new Error('В корне ZIP должна быть папка valve/');
  await prepareHostedRuntime();
  const [extras,map,fallback,appearance]=await Promise.all([
    runtimeBytes('extras.pk3'),fetchBytes(new URL('../game/maps/atelier_lab.bsp',dir)),
    fetchBytes(new URL('../game/models/atelier_statue.mdl',dir)),getAppearance().catch(error=>{append('Сохранённый образ недоступен: '+error.message);return null;})
  ]);
  const wanted=$('animation').value;
  const actual=appearance?.stats?.sequences>1?wanted:'idle';
  const model=appearance?selectModelAnimation(appearance.bytes,actual):fallback;
  playerMode=$('player-mode').checked&&!!appearance&&appearance.stats?.bones>=10;
  document.body.dataset.playerMode=playerMode?'thirdperson':'firstperson';
  baseMap=map;setActive({appearance,animation:actual,mapName:'atelier_lab',temporary:false});
  engine=new Xash3D({canvas,renderer:'gles3compat',module:{
    arguments:['-windowed','-ref','webgl2','-width','960','-height','600','-console','-dev','2',... (playerMode?['+model','atelier']:[]),'+map','atelier_lab'],
    locateFile:path=>remoteRuntime.get(mappings[path]??path)??runtime(mappings[path]??path),
    print:line=>{append(line);if(pending&&line.includes('Spawn Server: '+pending.mapName))pending.spawned=true;if(/client connected at/i.test(line))onConnected();},
    printErr:line=>{append('! '+line)}
  }});
  await engine.init();
  const fs=engine.em.FS;fs.mkdirTree('/rodir/valve');
  for(const [name,content] of Object.entries(files)){
    const p=sanitize(name); if(p.startsWith('valve/')&&!p.endsWith('/'))write(fs,'/rodir/'+p,content);
  }
  write(fs,'/rodir/valve/extras.pk3',extras);
  write(fs,'/rodir/valve/maps/atelier_lab.bsp',map);
  write(fs,'/rodir/valve/models/atelier_statue.mdl',model);
  installPlayerModel(fs,appearance,'atelier');
  write(fs,'/rodir/valve/maps/atelier_lab_load.cfg',new TextEncoder().encode('bind w +forward\nbind a +moveleft\nbind s +back\nbind d +moveright\nbind SPACE +jump\n'));
  fs.chdir('/rodir');
  status.textContent='Запуск карты atelier_lab…';
  engine.main();
  // Expose verified game commands to the local integration test only.
  window.atelierLab=Object.freeze({get running(){return engine.running;}});
 }catch(error){
  window.atelierLabError=String(error);append(String(error));status.textContent='Не удалось запустить игру. '+(hostedAssets?'Проверьте соединение с GitHub и повторите.':'Проверьте архив и повторите.');launchState('error');
  $('game').disabled=false;$('animation').disabled=false;$('player-mode').disabled=false;$('start').disabled=!$('game').files.length;$('demo').disabled=false;engine=undefined;
 }
}
$('apply-latest').addEventListener('click',applyLatest);
$('game').addEventListener('change',()=>{$('start').disabled=!$('game').files.length;});
$('start').addEventListener('click',async()=>run(new Uint8Array(await $('game').files[0].arrayBuffer())));
$('demo').addEventListener('click',async()=>{
 try{launchState('loading');$('game').disabled=true;$('start').disabled=true;status.textContent='Загрузка ресурсов игры…';await run(await runtimeBytes('demo.zip'));}
 catch(error){status.textContent=hostedAssets?'Не удалось загрузить демоверсию. Проверьте доступ к GitHub или выберите свой ZIP в настройках.':'Локальная демоверсия не подготовлена. Выберите свой ZIP в настройках.';append(String(error));launchState('error');$('game').disabled=false;$('start').disabled=!$('game').files.length;}
});
