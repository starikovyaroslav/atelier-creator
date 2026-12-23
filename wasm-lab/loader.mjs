import {getAppearance,selectModelAnimation} from '../src/goldsrc/transfer.mjs';
import {unzipSync} from 'fflate';
import {Xash3D} from './runtime/upstream/xash3d.js';
const $=id=>document.getElementById(id);
const log=$('log'),status=$('status');
const canvas=$('canvas');
let engine;
const mappings={
 'xash.wasm':'xash.wasm','filesystem_stdio.wasm':'filesystem_stdio.wasm',
 'libref_webgl2.wasm':'libref_webgl2.wasm',
 'cl_dlls/menu_emscripten_wasm32.wasm':'libmenu.wasm',
 'dlls/hl_emscripten_wasm32.wasm':'hl_emscripten_wasm32.wasm',
 'cl_dlls/client_emscripten_wasm32.wasm':'client_emscripten_wasm32.wasm'
};
const dir=new URL('./',import.meta.url);
const runtime=name=>new URL(name,dir).href;
const fetchBytes=async url=>{const res=await fetch(url);if(!res.ok)throw new Error(res.status+' '+url);return new Uint8Array(await res.arrayBuffer());};
function append(line){log.textContent+=(log.textContent?'\n':'')+line; log.scrollTop=log.scrollHeight;}
function write(fs,path,bytes){fs.mkdirTree(path.slice(0,path.lastIndexOf('/')));fs.writeFile(path,bytes);}
function sanitize(name){
 const p=name.replaceAll('\\','/').replace(/^\.\//,'');
 if(p.startsWith('/')||p.split('/').some(part=>part==='..'))throw new Error('Недопустимый путь в архиве: '+p);
 return p;
}
async function run(zip){
 if(engine)return;
 $('start').disabled=true;$('demo').disabled=true;$('game').disabled=true;$('animation').disabled=true; status.textContent='Подготовка WebAssembly…';
 try{
  const files=unzipSync(zip), names=Object.keys(files).map(sanitize);
  if(!names.some(name=>name.startsWith('valve/')&&!name.endsWith('/')))throw new Error('В корне ZIP должна быть папка valve/');
  const [extras,map,fallback,appearance]=await Promise.all([
    fetchBytes(runtime('extras.pk3')),fetchBytes(new URL('../game/maps/atelier_lab.bsp',dir)),
    fetchBytes(new URL('../game/models/atelier_statue.mdl',dir)),getAppearance()
  ]);
  const wanted=$('animation').value;
  const actual=appearance?.stats?.sequences>1?wanted:'idle';
  const model=appearance?selectModelAnimation(appearance.bytes,actual):fallback;
  document.body.dataset.animation=actual;
  $('appearance').textContent=appearance?'Текущий образ: '+(appearance.state?.head==='robot'?'синтетик':'человек')+' · '+appearance.stats.triangles+' треугольников · '+(actual==='walk'?'ходьба':'ожидание'):'Демонстрационный статичный образ';
  document.body.dataset.appearance=appearance?'custom':'baseline';
  engine=new Xash3D({canvas,renderer:'gles3compat',module:{
    arguments:['-windowed','-ref','webgl2','-width','960','-height','600','-console','-dev','2','+map','atelier_lab'],
    locateFile:path=>runtime(mappings[path]??path),
    print:line=>{append(line); if(/client connected at/i.test(line)){status.textContent='Сцена запущена. Щёлкните внутри окна.';document.body.dataset.running='true';canvas.focus();}},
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
  write(fs,'/rodir/valve/maps/atelier_lab_load.cfg',new TextEncoder().encode('bind w +forward\nbind a +moveleft\nbind s +back\nbind d +moveright\nbind SPACE +jump\n'));
  fs.chdir('/rodir');
  status.textContent='Запуск карты atelier_lab…';
  engine.main();
  // Expose verified game commands to the local integration test only.
  window.atelierLab=Object.freeze({get running(){return engine.running;}});
 }catch(error){
  window.atelierLabError=String(error);append(String(error));status.textContent='Ошибка запуска: '+error.message;
  $('game').disabled=false;$('animation').disabled=false;$('start').disabled=!$('game').files.length;$('demo').disabled=false;engine=undefined;
 }
}
$('game').addEventListener('change',()=>{$('start').disabled=!$('game').files.length;});
$('start').addEventListener('click',async()=>run(new Uint8Array(await $('game').files[0].arrayBuffer())));
$('demo').addEventListener('click',async()=>{
 try{status.textContent='Загрузка локальной демоверсии…';await run(await fetchBytes(runtime('demo.zip')));}
 catch(error){status.textContent='Локальная демоверсия не подготовлена. Используйте ZIP с вашей копией Half-Life.';append(String(error));}
});
