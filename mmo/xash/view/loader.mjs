import {unzipSync} from 'fflate';
import {getAppearance,asPlayerModel} from '../../../src/goldsrc/transfer.mjs';
import {createOnlineGame} from './online.mjs';
import {setupCampaignMenu} from './campaign-menu.mjs';
import {readSettings} from './campaign-settings.mjs';
import {createCampaignAudio} from './campaign-audio.mjs';
import {Xash3D} from './runtime/upstream/xash3d.js';
const $=id=>document.getElementById(id), canvas=$('canvas'), status=$('status');
const runtime=name=>new URL(name,import.meta.url).href;
const mapUrl=new URL('../hive_sector_07.bsp',import.meta.url);
const mappings={
 'cl_dlls/menu_emscripten_wasm32.wasm':'libmenu.wasm',
 'dlls/hl_emscripten_wasm32.wasm':'hl_emscripten_wasm32.wasm',
 'cl_dlls/client_emscripten_wasm32.wasm':'client_emscripten_wasm32.wasm'
};
let engine,starting=false,onlineGame,reloadRequired=false;const params=new URLSearchParams(location.search),avatarRequested=params.get('avatar')==='1',onlineRequested=params.get('online')==='1',soloRequested=params.get('solo')==='1',campaignRequested=soloRequested&&params.get('campaign')==='1',gameRequested=onlineRequested||soloRequested,bridgeRequested=params.get('bridge')==='1'||gameRequested;let playerModel=false;
if(onlineRequested){document.querySelector('header .mode').textContent='НИЖНИЙ УЛЕЙ · СЕТЕВАЯ ИГРА';document.querySelector('header a').href='/atelier/v10/?game=1&online=1';$('join-fields').hidden=false;$('demo').textContent='Войти в сектор';document.querySelector('.panel h1').textContent='УЛЕЙ · Сетевой эксперимент';document.querySelector('.panel p').textContent='Подключение к оригинальному серверу Hive через новый визуализатор Xash3D. Эксперимент: проверяем движение, персонажей и поручения.';}
if(soloRequested){document.title='УЛЕЙ · Одиночная игра';document.querySelector('header .mode').textContent='СЕКТОР VII · ОДИНОЧНАЯ ИГРА';document.querySelector('header a').href='/atelier/v10/?game=1&solo=1';document.querySelector('header a[href="/original/"]').hidden=true;document.querySelector('#online-panel strong').textContent='СЕКТОР VII · ОДИНОЧНАЯ ИГРА';$('join-fields').hidden=false;$('access').hidden=true;document.querySelector('label[for=access]').hidden=true;$('demo').textContent='Играть';document.querySelector('.panel small').textContent='НИЖНИЙ УЛЕЙ · СЕКТОР VII';document.querySelector('.panel h1').textContent='УЛЕЙ';document.querySelector('.panel p').textContent='Исследуйте сектор, разговаривайте с жителями и выполняйте поручения префекта. Одиночная игра без сервера и регистрации.';$('status').textContent='Сектор готов к запуску';document.querySelector('.keys').textContent='WASD — движение · мышь — обзор · пробел — прыжок · F — действие · J — журнал';}
const settings=readSettings(),audio=createCampaignAudio(settings);
let menu=null,resumeMode=false;
if(campaignRequested){menu=setupCampaignMenu(settings,resume=>{resumeMode=resume;audio.init();if(reloadRequired){location.reload();return;}if(onlineGame)onlineGame.join();else start(loadDemo);});}
if(bridgeRequested)mappings['cl_dlls/client_emscripten_wasm32.wasm']='hive_client.wasm';
function append(s){const log=$('log');log.textContent=(log.textContent+'\n'+s).slice(-180000);log.scrollTop=log.scrollHeight;}
async function bytes(url){const r=await fetch(url,{signal:typeof AbortSignal.timeout==='function'?AbortSignal.timeout(90000):undefined});if(!r.ok)throw Error('HTTP '+r.status+' '+url);return new Uint8Array(await r.arrayBuffer());}
function write(fs,path,data){fs.mkdirTree(path.slice(0,path.lastIndexOf('/')));fs.writeFile(path,data);}
function clean(name){const p=name.replaceAll('\\','/').replace(/^\.\//,'');if(p.startsWith('/')||p.split('/').includes('..'))throw Error('Недопустимый путь в ZIP');return p;}
function busy(on){if(menu)menu.setBusy(on);$('demo').disabled=on;$('game').disabled=on;$('start').disabled=on||!$('game').files.length;if(!menu)$('demo').textContent=on?'Загрузка…':soloRequested?'Играть':onlineRequested?'Войти в сектор':'Запустить карту';}
async function authorize(){
 const r=await fetch('/xash/auth',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:$('access').value})});
 if(!r.ok)throw Error(r.status===401?'Неверный код сектора':r.status===429?'Слишком много попыток. Повторите через минуту.':'Не удалось получить доступ к сектору');
}
async function loadDemo(){
 try{if(soloRequested)throw Error('external demo only');return await bytes(runtime('demo.zip'));}
 catch{
  status.textContent='Загрузка демоверсии Uplink из исходного репозитория…';
  const data=await bytes('https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip');
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),v=>v.toString(16).padStart(2,'0')).join('');
  if(hash!=='3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088')throw Error('Контрольная сумма демоверсии не совпадает');
  return data;
 }
}
async function start(load){
 if(starting||engine)return;starting=true;busy(true);$('error').textContent='';status.textContent='Загрузка карты и движка…';
 try{
  if(onlineRequested)await authorize();
  if(campaignRequested){
    const probe=document.createElement('canvas');const gl=probe.getContext('webgl2',{failIfMajorPerformanceCaveat:false});
    if(!gl)throw Error('WebGL 2 недоступен. Откройте игру в Chrome или Edge на компьютере с аппаратным ускорением.');
    gl.getExtension('WEBGL_lose_context')?.loseContext();
  }
  let [zip,extra,map,appearance]=await Promise.all([load(),bytes(runtime('extras.pk3')),bytes(mapUrl),avatarRequested?getAppearance():Promise.resolve(null)]);
  if(avatarRequested&&!appearance)throw Error('Сначала подготовьте образ в редакторе');playerModel=!!appearance;
  let mapName='hive_sector_07',art=[];
  if(gameRequested&&params.get('art')!=='0'){
    try{
      const assets=await fetch(new URL('../art/manifest.json',import.meta.url)).then(r=>{if(!r.ok)throw Error('art manifest unavailable');return r.json();});
      if(!Array.isArray(assets)||assets.length>48||assets.some(a=>!/^art_[0-9]{2}$/.test(a.name)||![a.x,a.y,a.z].every(Number.isFinite)))throw Error('invalid art manifest');
      const loaded=await Promise.all(assets.map(async a=>{const data=await bytes(new URL('../art/'+a.name+'.mdl',import.meta.url));if(data.length>2**21||String.fromCharCode(...data.subarray(0,4))!=='IDST')throw Error('invalid art MDL');return {...a,data};}));
      if(campaignRequested){try{map=await bytes(new URL('../hive_sector_07_rpg.bsp',import.meta.url));mapName='hive_sector_07_rpg';}catch{map=await bytes(new URL('../hive_sector_07_art.bsp',import.meta.url));mapName='hive_sector_07_art';}}else{map=await bytes(new URL('../hive_sector_07_art.bsp',import.meta.url));mapName='hive_sector_07_art';}art=loaded;
    }catch(error){append('Authored assets not ready; using base layout: '+error.message);}
  }
  if(zip.length>256*1024*1024)throw Error('Слишком большой архив');let total=0;
  const files=unzipSync(zip,{filter(entry){const p=clean(entry.name);if(!p.startsWith('valve/')||p.endsWith('/'))return false;total+=entry.originalSize;if(total>512*1024*1024)throw Error('Слишком большие ресурсы');return true;}});
  if(!Object.keys(files).length)throw Error('В ZIP нужна папка valve/');
  engine=new Xash3D({canvas,renderer:'gles3compat',module:{
   arguments:['-windowed','-ref','webgl2','-width',String(Math.max(320,Math.round(Math.min(innerWidth,1920)*(campaignRequested?settings.quality:1)))),'-height',String(Math.max(240,Math.round(Math.min(innerHeight,1080)*(campaignRequested?settings.quality:1)))),'-console','-dev',campaignRequested&&params.get('debug')!=='1'?'0':'2',...(playerModel?['+model','hive']:[]),'+map',mapName],
   locateFile:p=>runtime(mappings[p]??p),
   print:s=>{append(s);if(/Can't initialize any renderer/i.test(s)){reloadRequired=true;$('status').textContent='Графический движок не запустился';$('error').textContent='Нет подходящего графического контекста WebGL. Попробуйте открыть игру в Chrome или Edge на компьютере с включённым аппаратным ускорением.';menu?.setBusy(false);$('demo').disabled=false;$('demo').textContent='Попробовать снова';}if(/client connected at/i.test(s)){document.body.dataset.running='true';$('launch').hidden=!gameRequested;status.textContent=soloRequested?'Карта отправлена в одиночный режим…':onlineRequested?'Карта загружена. Подключаемся к серверу…':'Карта загружена. Нажмите на игровую область.';queueMicrotask(()=>{try{for(const cmd of ['con_notifytime 0',...(playerModel&&!bridgeRequested?['thirdperson','cam_idealyaw 0','cam_idealpitch 10','cam_idealdist 96','cam_snapto 1']:[])])engine.em.command(cmd);}catch{/* optional */}
    if(gameRequested){
      engine.em.command('hive_ping');
      createOnlineGame(engine,appearance,canvas,art,{solo:soloRequested,campaign:campaignRequested,resume:resumeMode,settings,audio,applyAppearance:params.get('appearanceEdited')==='1'}).then(game=>{onlineGame=game;game.join();}).catch(e=>{$('error').textContent='Не удалось запустить игру: '+e.message;append(String(e));reloadRequired=true;menu?.setBusy(false);$('demo').disabled=false;status.textContent='Ошибка запуска. Попробуйте войти заново.';});
    }else if(bridgeRequested){
      engine.em.command('hive_ping');engine.em.command('hive_begin');
      if(playerModel)engine.em.command('hive_actor 0 local 0 -288 0 0 0');
      engine.em.command('hive_camera 0 -435 105 15 90');engine.em.command('hive_commit');
    }
   });canvas.focus();
  }},
   printErr:s=>append('! '+s)
  }});
  await engine.init();
  const fs=engine.em.FS;fs.mkdirTree('/rodir/valve');
  for(const [name,data] of Object.entries(files))write(fs,'/rodir/'+clean(name),data);
  if(appearance){const player=asPlayerModel(appearance.bytes);write(fs,'/rodir/valve/models/player.mdl',player);write(fs,'/rodir/valve/models/player/hive/hive.mdl',player);if(bridgeRequested)write(fs,'/rodir/valve/models/hive/local.mdl',appearance.bytes);document.body.dataset.avatar=appearance.state.head;}
  write(fs,'/rodir/valve/extras.pk3',extra);write(fs,'/rodir/valve/maps/'+mapName+'.bsp',map);for(const asset of art)write(fs,'/rodir/valve/models/hive/'+asset.name+'.mdl',asset.data);document.body.dataset.art=String(art.length);document.body.dataset.hiveMap=mapName;
  write(fs,'/rodir/valve/maps/'+mapName+'_load.cfg',new TextEncoder().encode('bind w +forward\nbind a +moveleft\nbind s +back\nbind d +moveright\nbind SPACE +jump\n'));
  fs.chdir('/rodir');engine.main();
 }catch(error){append(String(error));$('error').textContent='Не удалось запустить: '+error.message;status.textContent='Ошибка запуска';if(campaignRequested&&!/WebGL|графическ/i.test(error.message))menu?.showRecovery();if(engine)reloadRequired=true;engine=undefined;}
 finally{starting=false;if(!engine)busy(false);}
}
if(!campaignRequested)$('demo').addEventListener('click',()=>{if(reloadRequired){location.reload();return;}if(onlineGame)onlineGame.join();else start(loadDemo);});$('game').addEventListener('change',()=>{$('start').disabled=!$('game').files.length;});$('start').addEventListener('click',()=>{if(campaignRequested)audio.init();start(async()=>new Uint8Array(await $('game').files[0].arrayBuffer()));});
$('fullscreen').addEventListener('click',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}catch{status.textContent='Полноэкранный режим недоступен в этом окне. Откройте страницу в браузере.';}});
document.addEventListener('fullscreenchange',()=>{$('fullscreen').textContent=document.fullscreenElement?'Выйти из полного экрана':'На весь экран';});
for(const type of ['keydown','keyup','keypress'])window.addEventListener(type,event=>{if(event.target instanceof HTMLElement&&event.target.closest('button,input,a,summary,select,textarea')&&!(campaignRequested&&event.code==='Escape'))event.stopImmediatePropagation();},true);
