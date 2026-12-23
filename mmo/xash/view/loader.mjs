import {unzipSync} from 'fflate';
import {getAppearance,asPlayerModel} from '../../../src/goldsrc/transfer.mjs';
import {createOnlineGame} from './online.mjs';
import {Xash3D} from './runtime/upstream/xash3d.js';
const $=id=>document.getElementById(id), canvas=$('canvas'), status=$('status');
const runtime=name=>new URL(name,import.meta.url).href;
const mapUrl=new URL('../hive_sector_07.bsp',import.meta.url);
const mappings={
 'cl_dlls/menu_emscripten_wasm32.wasm':'libmenu.wasm',
 'dlls/hl_emscripten_wasm32.wasm':'hl_emscripten_wasm32.wasm',
 'cl_dlls/client_emscripten_wasm32.wasm':'client_emscripten_wasm32.wasm'
};
let engine,starting=false,onlineGame;const params=new URLSearchParams(location.search),avatarRequested=params.get('avatar')==='1',onlineRequested=params.get('online')==='1',bridgeRequested=params.get('bridge')==='1'||onlineRequested;let playerModel=false;
if(onlineRequested){$('join-fields').hidden=false;$('demo').textContent='Войти в сектор';document.querySelector('.panel h1').textContent='УЛЕЙ · Сетевой эксперимент';document.querySelector('.panel p').textContent='Подключение к оригинальному серверу Hive через новый визуализатор Xash3D. Эксперимент: проверяем движение, персонажей и поручения.';}
if(bridgeRequested)mappings['cl_dlls/client_emscripten_wasm32.wasm']='hive_client.wasm';
function append(s){const log=$('log');log.textContent=(log.textContent+'\n'+s).slice(-180000);log.scrollTop=log.scrollHeight;}
async function bytes(url){const r=await fetch(url);if(!r.ok)throw Error('HTTP '+r.status+' '+url);return new Uint8Array(await r.arrayBuffer());}
function write(fs,path,data){fs.mkdirTree(path.slice(0,path.lastIndexOf('/')));fs.writeFile(path,data);}
function clean(name){const p=name.replaceAll('\\','/').replace(/^\.\//,'');if(p.startsWith('/')||p.split('/').includes('..'))throw Error('Недопустимый путь в ZIP');return p;}
function busy(on){$('demo').disabled=on;$('game').disabled=on;$('start').disabled=on||!$('game').files.length;$('demo').textContent=on?'Загрузка…':onlineRequested?'Войти в сектор':'Запустить карту';}
async function start(load){
 if(starting||engine)return;starting=true;busy(true);$('error').textContent='';status.textContent='Загрузка карты и движка…';
 try{
  const [zip,extra,map,appearance]=await Promise.all([load(),bytes(runtime('extras.pk3')),bytes(mapUrl),avatarRequested?getAppearance():Promise.resolve(null)]);
  if(avatarRequested&&!appearance)throw Error('Сначала подготовьте образ в редакторе');playerModel=!!appearance;
  if(zip.length>256*1024*1024)throw Error('Слишком большой архив');let total=0;
  const files=unzipSync(zip,{filter(entry){const p=clean(entry.name);if(!p.startsWith('valve/')||p.endsWith('/'))return false;total+=entry.originalSize;if(total>512*1024*1024)throw Error('Слишком большие ресурсы');return true;}});
  if(!Object.keys(files).length)throw Error('В ZIP нужна папка valve/');
  engine=new Xash3D({canvas,renderer:'gles3compat',module:{
   arguments:['-windowed','-ref','webgl2','-width',String(Math.min(innerWidth,1920)),'-height',String(Math.min(innerHeight,1080)),'-console','-dev','2',...(playerModel?['+model','hive']:[]),'+map','hive_sector_07'],
   locateFile:p=>runtime(mappings[p]??p),
   print:s=>{append(s);if(/client connected at/i.test(s)){document.body.dataset.running='true';$('launch').hidden=!onlineRequested;status.textContent=onlineRequested?'Карта загружена. Подключаемся к серверу…':'Карта загружена. Нажмите на игровую область.';queueMicrotask(()=>{try{for(const cmd of ['con_notifytime 0',...(playerModel&&!bridgeRequested?['thirdperson','cam_idealyaw 0','cam_idealpitch 10','cam_idealdist 96','cam_snapto 1']:[])])engine.em.command(cmd);}catch{/* optional */}
    if(onlineRequested){
      engine.em.command('hive_ping');
      createOnlineGame(engine,appearance,canvas).then(game=>{onlineGame=game;game.join();}).catch(e=>{$('error').textContent='Не удалось запустить онлайн-клиент: '+e.message;append(String(e));$('demo').disabled=false;});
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
  write(fs,'/rodir/valve/extras.pk3',extra);write(fs,'/rodir/valve/maps/hive_sector_07.bsp',map);
  write(fs,'/rodir/valve/maps/hive_sector_07_load.cfg',new TextEncoder().encode('bind w +forward\nbind a +moveleft\nbind s +back\nbind d +moveright\nbind SPACE +jump\n'));
  fs.chdir('/rodir');engine.main();
 }catch(error){append(String(error));$('error').textContent='Не удалось запустить: '+error.message;status.textContent='Ошибка запуска';engine=undefined;}
 finally{starting=false;if(!engine)busy(false);}
}
$('demo').addEventListener('click',()=>{if(onlineGame)onlineGame.join();else start(()=>bytes(runtime('demo.zip')));});$('game').addEventListener('change',()=>{$('start').disabled=!$('game').files.length;});$('start').addEventListener('click',()=>start(async()=>new Uint8Array(await $('game').files[0].arrayBuffer())));
$('fullscreen').addEventListener('click',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}catch{status.textContent='Полноэкранный режим недоступен в этом окне. Откройте страницу в браузере.';}});
document.addEventListener('fullscreenchange',()=>{$('fullscreen').textContent=document.fullscreenElement?'Выйти из полного экрана':'На весь экран';});
for(const type of ['keydown','keyup','keypress'])window.addEventListener(type,event=>{if(event.target instanceof HTMLElement&&event.target.closest('button,input,a,summary'))event.stopImmediatePropagation();},true);
