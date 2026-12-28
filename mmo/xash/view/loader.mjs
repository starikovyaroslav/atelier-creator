import {SHIFT_MATERIALS,loadShiftMaterialPack} from './shift-material-pack.mjs';
import {createAssetGate,loadAssetInventory} from './asset-gate.mjs';
import {openMaterialTransport} from './material-transport.mjs';
import {planR42AtriumMaterials} from './material-plan-r42.mjs';
import {canonicalStoryCode,normalizeStoryBindings} from './story-bindings.mjs';
import {MOVE_KEYS,RELEASE_NATIVE_MOVEMENT,nativeMovementCommands} from './native-movement-profile.mjs';
import {activateChapterLights} from './hive-chapter-lights.mjs';
import {activateChapterDecor} from './hive-chapter-decor.mjs';
import {loadVoxR33Kit,activateVoxR33Kit} from './vox-r33-machine-kit.mjs';
import {loadShiftHero,activateShiftHero} from './shift-hero-runtime.mjs';
import {loadShiftReadyProps,activateShiftReadyProps} from './shift-ready-props.mjs';
import {loadShiftLore,activateShiftLore} from './shift-lore-runtime.mjs';
import {loadShiftIndustrial,activateShiftIndustrial} from './shift-industrial-runtime.mjs';
import {loadShiftServiceKit,activateShiftServiceKit} from './shift-r14-service-kit.mjs';
import {loadShiftRecordsKit,activateShiftRecordsKit} from './shift-r19-records-kit.mjs';
import {loadShiftAuthorityKit,activateShiftAuthorityKit} from './shift-r18-authority-kit.mjs';
import {loadWeighHall,activateWeighHall} from './shift-weigh-hall.mjs';
import {loadShiftGallery,activateShiftGallery} from './shift-gallery-runtime.mjs';
import {readShift} from './shift-vii-domain.mjs';
import {shiftSlotStorage,backupShiftSlot} from './shift-save-slots.mjs';
import {shiftSlotMenu} from './shift-slot-ui.mjs';
import {setupShiftPresentation} from './shift-ui.mjs';
import {setupShiftReplay} from './shift-replay-ui.mjs';
import {readTithe} from './tithe-shift-domain.mjs';
import {prepareTitheVisuals,createTitheVisualController} from './tithe-native-visuals.mjs';
import {createTitheShiftRuntime} from './tithe-shift-runtime.mjs';
import {setupShiftTitheContinuation,SHIFT_R7_URL} from './tithe-shift-launch.mjs';
import {shiftLaunchCopy,shiftDiagnostics} from './shift-launch-ui.mjs';
import {createShiftRuntime} from './shift-vii-runtime.mjs';
import {playShiftIntro} from './shift-vii-intro-runtime.mjs';
import shiftLayout from './shift-vii-layout.json' with {type:'json'};
import arrakisLayout from './arrakis-layout.json' with {type:'json'};
import {readArrakis,writeArrakis,newArrakis} from './arrakis-state.mjs';
import {createArrakisRuntime,loadArrakisWorm} from './arrakis-runtime.mjs';
import {loadChapterHero,activateChapterHero} from './hive-chapter-hero.mjs';
import {NATIVE_HIVE_LAYOUTS,continuation,enterCampaign,nativeChapterUrl} from './hive-chapter-launch.mjs';
import {createHiveChapterRuntime} from './hive-chapter-runtime.mjs';
import {readHiveCampaign,HIVE_CAMPAIGN_KEY} from './hive-campaign-state.mjs';
import {SHIFT_CAMPAIGN_KEY,SHIFT_CAMPAIGN_CHAPTERS,readShiftCampaign,shiftCampaignState} from './shift-campaign-domain.mjs';
import {R34_HUB_URL,r34LateUrl,r34SetupHub,r34OpenLateSession} from './shift-campaign-launch.mjs';
import {HIVE_CHAPTER_INDEX} from './hive-chapter-data.mjs';
import {loadArrivalPermit} from './arrival-permit.mjs';
import {loadAtriumDecor,activateAtriumDecor} from './atrium-decor.mjs';
import {loadAtriumFx} from './atrium-fx.mjs';
import {loadAuthorityScatter} from './authority-scatter.mjs';
import {unzipSync,zipSync} from 'fflate';
import {standaloneConfig} from './standalone-bootstrap.mjs';
import {ORIGINS,DEFAULT_ORIGIN} from './rpg-persona.mjs';
import {getAppearance,asPlayerModel} from '../../../src/goldsrc/transfer.mjs';
import {installFPSLookCapture} from './fps-input.mjs';
import {createOnlineGame} from './online.mjs';
import {createArrivalRuntime} from './arrival-runtime.mjs';
import {installArrivalLookGate} from './arrival-input.mjs';
import {loadAtriumHero,activateAtriumHero} from './atrium-hero.mjs';
import {ArrivalLiftMotion} from './arrival-lift.mjs';
import {readArrivalSave} from './arrival-chapter.mjs';
import {setupCampaignMenu} from './campaign-menu.mjs';
import {readSettings,applyPresentationPreferences} from './campaign-settings.mjs';
import {createCampaignAudio} from './campaign-audio.mjs';
import {Xash3D} from './runtime/upstream/xash3d.js';
const $=id=>document.getElementById(id), canvas=$('canvas'), status=$('status');
let assetGate=null,materialTransport=null;const runtime=name=>{const url=new URL(name,import.meta.url).href;return assetGate?assetGate.versioned(url):url;};
const mapUrl=new URL('../hive_sector_07.bsp',import.meta.url);
const mappings={
 'cl_dlls/menu_emscripten_wasm32.wasm':'libmenu.wasm',
 'dlls/hl_emscripten_wasm32.wasm':'hl_emscripten_wasm32.wasm',
 'cl_dlls/client_emscripten_wasm32.wasm':'client_emscripten_wasm32.wasm'
};
let activeLaunchBindings=normalizeStoryBindings(null);let engine,starting=false,onlineGame,reloadRequired=false,atriumHero=[],atriumDecor=[],chapterHero=[],voxR33Kit=[];const params=new URLSearchParams(location.search),avatarRequested=params.get('avatar')==='1',onlineRequested=params.get('online')==='1',soloRequested=params.get('solo')==='1',campaignRequested=soloRequested&&params.get('campaign')==='1',movementLab=!soloRequested&&!onlineRequested&&params.get('movement-lab')==='1',shiftStoryRequested=!movementLab&&!soloRequested&&!onlineRequested&&params.get('shift-story')==='1',shiftArtRequested=shiftStoryRequested&&params.get('art-pass')==='1',shiftIntroRequested=!movementLab&&!soloRequested&&!onlineRequested&&(params.get('shift-intro')==='1'||shiftStoryRequested),shiftRequested=!soloRequested&&!onlineRequested&&(params.get('shift-graybox')==='1'||movementLab||shiftIntroRequested),labRequested=!shiftRequested&&!soloRequested&&!onlineRequested&&params.get('lab')==='1',arrakisRequested=!shiftRequested&&params.get('world')==='arrakis'&&!soloRequested&&!onlineRequested&&!labRequested,chapterId=arrakisRequested?'basin':params.get('chapter'),chapterLayout=arrakisRequested?arrakisLayout:Object.hasOwn(NATIVE_HIVE_LAYOUTS,chapterId)?NATIVE_HIVE_LAYOUTS[chapterId]:null,chapterRequested=!shiftRequested&&Boolean(chapterLayout)&&!soloRequested&&!onlineRequested&&!labRequested,atriumRequested=!shiftRequested&&!chapterRequested&&!soloRequested&&!onlineRequested&&!labRequested&&params.get('atrium')==='1',storyRequested=atriumRequested&&params.get('story')==='1',spaceRequested=shiftRequested||labRequested||atriumRequested||chapterRequested,gameRequested=onlineRequested||soloRequested,bridgeRequested=params.get('bridge')==='1'||gameRequested||spaceRequested;let playerModel=false,storyRuntime=null,storyResume=false,storyStarting=false,resetCampaignOnJoin=false,arrakisFresh=false;
const titheContinuationRequested=chapterRequested&&!arrakisRequested&&chapterId==='tithe'&&params.get('shift-continuation')==='1';
const r34Flag=params.get('shift-campaign')==='1',r34LateRequested=r34Flag&&chapterRequested&&!arrakisRequested&&!titheContinuationRequested&&SHIFT_CAMPAIGN_CHAPTERS.includes(chapterId),r34HubRequested=params.get('shift-hub')==='1'&&!spaceRequested&&!gameRequested,r34InvalidRoute=r34Flag&&!r34LateRequested;
let r34Lease=null,r34Opening=false,r34ExpectedRaw=null;
let titheVisualEntries=[],titheVisuals=null,shiftTitheMenu=null,titheLaunchLabel='';
const debugRequested=params.get('debug')==='1',shiftDiagnostic=shiftDiagnostics({story:shiftStoryRequested||titheContinuationRequested,debug:debugRequested,probe:params.get('npcProbe')==='1',perf:params.get('perf')==='1'});
let shiftLaunchLabel='';
// The static page is a neutral loading shell; expose controls only after the
// module is running and then apply their actual mode-specific visibility.
$('demo').disabled=false;$('demo').textContent='Запустить карту';
for(const link of document.querySelectorAll('header a'))link.hidden=false;
$('game').closest('details').hidden=false;document.querySelector('.bottom details').hidden=false;
if(!spaceRequested&&!gameRequested){document.title='УЛЕЙ — WASM: проверка карты';document.querySelector('header .mode').textContent='СЕКТОР VII · ПРОВЕРКА КАРТЫ WASM';document.querySelector('.panel small').textContent='ЭТАП ПОРТА · КАРТА';document.querySelector('.panel h1').textContent='Нижний улей';document.querySelector('.panel p').textContent='Карта собрана из исходной геометрии коллизий игры Маши. Это проверка перемещения в Xash3D; сетевой режим, NPC и задания ещё не подключены к этому экрану.';status.textContent='Подготовьте runtime и BSP.';}
if(onlineRequested){document.querySelector('header .mode').textContent='НИЖНИЙ УЛЕЙ · СЕТЕВАЯ ИГРА';document.querySelector('header a').href='/atelier/v10/?game=1&online=1';$('join-fields').hidden=false;$('demo').textContent='Войти в сектор';document.querySelector('.panel h1').textContent='УЛЕЙ · Сетевой эксперимент';document.querySelector('.panel p').textContent='Подключение к оригинальному серверу Hive через новый визуализатор Xash3D. Эксперимент: проверяем движение, персонажей и поручения.';}
if(soloRequested){document.title='УЛЕЙ · Одиночная игра';document.querySelector('header .mode').textContent='СЕКТОР VII · ОДИНОЧНАЯ ИГРА';document.querySelector('header a').href='/atelier/v10/?game=1&solo=1';document.querySelector('header a[href="/original/"]').hidden=true;document.querySelector('#online-panel strong').textContent='СЕКТОР VII · ОДИНОЧНАЯ ИГРА';$('join-fields').hidden=false;$('access').hidden=true;document.querySelector('label[for=access]').hidden=true;$('demo').textContent='Играть';document.querySelector('.panel small').textContent='НИЖНИЙ УЛЕЙ · СЕКТОР VII';document.querySelector('.panel h1').textContent='УЛЕЙ';document.querySelector('.panel p').textContent='Исследуйте сектор, разговаривайте с жителями и выполняйте поручения префекта. Одиночная игра без сервера и регистрации.';$('status').textContent='Сектор готов к запуску';document.querySelector('.keys').textContent='WASD — движение · мышь — обзор · пробел — прыжок · F — действие · J — журнал';}
let shiftHero=[],shiftR14Kit=[],shiftR18Kit=[],shiftR19Kit=[],weighKit=[];
let shiftOrigin=null,shiftOriginLabel=null,shiftFresh=false,shiftMenu=null;const shiftPresentationRequested=shiftStoryRequested&&params.get('presentation')==='1',shiftSlotsRequested=shiftPresentationRequested&&params.get('slots')==='1',shiftSlot=[1,2,3].includes(Number(params.get('slot')))?Number(params.get('slot')):1,shiftStorage=shiftSlotsRequested?shiftSlotStorage(localStorage,shiftSlot):localStorage;
if(shiftIntroRequested){
 document.body.classList.add('shift-intro-lab','shift-intro-loading');
 if(shiftStoryRequested&&!debugRequested)for(const type of ['keydown','keyup','keypress'])window.addEventListener(type,e=>{if(e.code==='Backquote'){e.preventDefault();e.stopImmediatePropagation();}},true);
 for(const type of ['keydown','keyup'])window.addEventListener(type,e=>{if(storyRuntime?.handleKey(e)){e.preventDefault();e.stopImmediatePropagation();return;}if(document.body.dataset.shiftGreyboxReady!=='true'&&[...MOVE_KEYS,'KeyE'].includes(canonicalStoryCode(e.code,activeLaunchBindings))&&!(e.code==='Space'&&e.target.closest?.('button'))){e.preventDefault();e.stopImmediatePropagation();}},true);
}
if(shiftRequested){
 document.body.classList.add('material-lab','atrium-preview');$('game').closest('details').hidden=true;
 document.title='СМЕНА VII · R1 greybox lab';document.querySelector('header .mode').textContent=shiftArtRequested?'R3 · СМЕНА VII · ART PASS':'R1 · СМЕНА VII · GREYBOX';document.querySelector('header a').hidden=true;document.querySelector('header a[href="/original/"]').hidden=true;
 document.querySelector('.panel h1').textContent=movementLab?'Тренировка движения':'Смена VII';document.querySelector('.panel small').textContent='ВНУТРЕННЯЯ ПРОВЕРКА КАРТЫ';document.querySelector('.panel p').textContent='Новый нативный грейбокс. Проверяем физические маршруты и устройство пространства, без заданий и финального арта.';$('demo').textContent='Исследовать карту';document.querySelector('.keys').textContent=movementLab?'WASD · Space прыжок · Ctrl/C присед · Shift медленно · мышь':'WASD · движение · E · тестовая дверь · мышь · обзор';
}
if(shiftStoryRequested){
 const savedShift=readShift(shiftStorage);
 const label=document.createElement('label');label.className='arrival-origin-label';label.textContent='Предыстория героя';
 const select=document.createElement('select');select.id='shift-origin';select.setAttribute('aria-label','Предыстория героя');
 const normalReplay=!debugRequested&&!shiftPresentationRequested;
 const backgroundChoices=[...ORIGINS,{id:'',name:'Без специализации (без развития навыков)',detail:'Путь без специализации. В этой смене навыки не развиваются; все базовые пути доступны.'}];
 for(const o of backgroundChoices){const option=document.createElement('option');option.value=o.id;option.textContent=o.name;select.append(option);}
 select.value=normalReplay?DEFAULT_ORIGIN:'';
 const detail=document.createElement('small');detail.id='shift-origin-detail';select.setAttribute('aria-describedby',detail.id);
 const updateOrigin=()=>{shiftOrigin=select.value||null;detail.textContent=backgroundChoices.find(o=>o.id===select.value)?.detail??'';};
 select.onchange=updateOrigin;updateOrigin();label.append(select,detail);shiftOriginLabel=label;
 if(savedShift.status==='empty')$('demo').before(label);
 const copy=shiftLaunchCopy({debug:debugRequested,art:shiftArtRequested,saveStatus:savedShift.status,bindings:readSettings().bindings});
 document.title=copy.title;document.querySelector('header .mode').textContent=copy.header;
 document.querySelector('.panel h1').textContent=copy.heading;document.querySelector('.panel small').textContent=copy.eyebrow;document.querySelector('.panel p').textContent=copy.description;
 shiftLaunchLabel=copy.cta;$('demo').textContent=copy.cta;status.textContent=copy.status;document.querySelector('.keys').textContent=copy.legend;canvas.setAttribute('aria-label',copy.canvasLabel);
 document.querySelector('.bottom details').hidden=!shiftDiagnostic.visible;
 if(debugRequested)document.body.classList.add('shift-debug');
 else if(!shiftPresentationRequested){document.body.classList.add('shift-player-launch');const legend=document.createElement('p');legend.className='shift-launch-keys';legend.textContent=copy.legend;$('demo').after(legend);}
}
if(labRequested){
 document.body.classList.add('material-lab');document.title='УЛЕЙ · P1 Material & Space Lab';
 document.querySelector('header .mode').textContent='P1 · МАТЕРИАЛЫ И ПРОСТРАНСТВО';
 document.querySelector('.panel small').textContent='ИЗОЛИРОВАННЫЙ ENGINE LAB';document.querySelector('.panel h1').textContent='Лаборатория Улья';
 document.querySelector('.panel p').textContent='Испытание настоящих коллизий лестницы и двух этажей, двери, текстур и подвижного света. Это тестовая карта, не сюжетный уровень.';
 $('demo').textContent='Запустить лабораторию';$('status').textContent='Испытательная карта готова';
 document.querySelector('.keys').textContent='WASD — движение · мышь — обзор · E — дверь · T — проверка видимости · L — смена света · Esc — курсор';
}
if(atriumRequested){
 document.body.classList.add('material-lab','atrium-preview');document.title='УЛЕЙ · Атриум VII (blockout)';
 document.querySelector('header .mode').textContent='P2 · АТРИУМ VII · ПРОТОТИП';document.querySelector('header a').hidden=true;document.querySelector('header a[href="/original/"]').hidden=true;
 document.querySelector('.panel small').textContent='ПРОСТРАНСТВЕННЫЙ ПРОТОТИП';document.querySelector('.panel h1').textContent='Атриум VII';
 document.querySelector('.panel p').textContent='Первый трёхмерный блок-аут уровня. Исследуйте посадочную площадку, мосты, лестницу и верхний ярус. Сюжет и художественная детализация ещё не добавлены.';
 $('demo').textContent='Исследовать атриум';$('status').textContent='Уровень готов к испытанию';
 document.querySelector('.keys').textContent='WASD — движение · мышь — обзор · T — проверка видимости · Esc — курсор';
}
if(campaignRequested&&params.get('fps')==='1'&&!matchMedia('(pointer: coarse)').matches)installFPSLookCapture(canvas);
const settings=readSettings(),audio=createCampaignAudio(settings);applyPresentationPreferences(settings);
if(shiftPresentationRequested)shiftMenu=setupShiftPresentation({saved:readShift(shiftStorage),settings,demo:$('demo'),originLabel:shiftOriginLabel,onFresh:()=>{if(shiftSlotsRequested){backupShiftSlot(localStorage,shiftSlot);shiftFresh=true;return;}const old=localStorage.getItem('hive.shift-vii.lab.v1');if(old!==null){const id='hive.shift-vii.backup.'+Date.now();localStorage.setItem(id,old);if(localStorage.getItem(id)!==old)throw Error('backup failed');}shiftFresh=true;}});
if(shiftStoryRequested&&!debugRequested&&!shiftPresentationRequested)shiftMenu=setupShiftReplay({storage:shiftStorage,demo:$('demo'),originLabel:shiftOriginLabel,status,onFresh:()=>{shiftFresh=true;shiftTitheMenu?.setPending(true);},onResume:()=>{shiftFresh=false;shiftTitheMenu?.setPending(false);}});
if(shiftStoryRequested&&!debugRequested&&!shiftPresentationRequested&&params.get('tithe')==='1')shiftTitheMenu=setupShiftTitheContinuation({storage:shiftStorage,demo:$('demo'),status});
if(shiftSlotsRequested){const slotButton=shiftSlotMenu(localStorage,shiftSlot,n=>{const u=new URL(location.href);u.searchParams.set('slot',String(n));location.href=u.href;});document.querySelector('.shift-title-actions').append(slotButton);}
if(shiftStoryRequested){const copy=shiftLaunchCopy({debug:debugRequested,art:shiftArtRequested});document.title=copy.title;document.querySelector('header .mode').textContent=copy.header;if(!debugRequested&&!shiftPresentationRequested)$('demo').focus({preventScroll:true});}

const arrivalLift=storyRequested?new ArrivalLiftMotion():null;
let storyOrigin=DEFAULT_ORIGIN;
if(storyRequested||chapterRequested||shiftStoryRequested)installArrivalLookGate(canvas);
if(storyRequested){
 if(params.get('standalone')!=='0')$('game').closest('details').hidden=true;
 document.title='УЛЕЙ · Прибытие';document.querySelector('header .mode').textContent='СЕКТОР VII · ПРИБЫТИЕ';
 document.querySelector('.panel h1').textContent='Прибытие';document.querySelector('.panel small').textContent='ГЛАВА I · УЛЕЙ';
 document.querySelector('.panel p').textContent='Получите пропуск. У каждого здесь своя цена ошибки. Первая сюжетная ситуация на новом нативном уровне.';
 $('demo').textContent='Новая игра';const saved=readArrivalSave();let confirmNew=false;
 const originLabel=document.createElement('label');originLabel.className='arrival-origin-label';originLabel.textContent='Предыстория героя';
 const originSelect=document.createElement('select');originSelect.id='arrival-origin';originSelect.setAttribute('aria-label','Предыстория героя');
 for(const o of ORIGINS){const opt=document.createElement('option');opt.value=o.id;opt.textContent=o.name;originSelect.append(opt);}
 originSelect.value=storyOrigin;
 const originDetail=document.createElement('small');originDetail.textContent=ORIGINS.find(o=>o.id===storyOrigin).detail;
 originSelect.addEventListener('change',()=>{storyOrigin=originSelect.value;originDetail.textContent=ORIGINS.find(o=>o.id===storyOrigin)?.detail??'';});
 originLabel.append(originSelect,originDetail);$('demo').before(originLabel);
 const later=continuation();
 if(later.status==='ready'){const b=document.createElement('button');b.type='button';b.id='hive-campaign-continue';b.className='primary';b.textContent='Продолжить · '+HIVE_CHAPTER_INDEX[later.chapter].title;$('demo').before(b);b.addEventListener('click',()=>{const url=enterCampaign();if(url)location.assign(url);else $('error').textContent='Не удалось сохранить переход.';});}
 if(saved.status==='ready'){const next=document.createElement('button');next.type='button';next.id='arrival-continue';next.className='primary';next.textContent='Продолжить';$('demo').before(next);next.addEventListener('click',()=>{storyResume=true;storyStarting=true;audio.init();start(loadDemo);});}
 $('demo').addEventListener('click',()=>{if((saved.status!=='empty'||readHiveCampaign(localStorage).status!=='empty')&&!confirmNew){confirmNew=true;$('demo').textContent='Начать заново · заменить сейв';return;}storyResume=false;storyStarting=true;audio.init();resetCampaignOnJoin=confirmNew;start(loadDemo);});
 for(const type of ['keydown','keyup'])window.addEventListener(type,event=>{if(storyRuntime?.handleKey(event)||storyStarting&&!storyRuntime&&[...MOVE_KEYS,'KeyE'].includes(canonicalStoryCode(event.code,activeLaunchBindings))){event.preventDefault();event.stopImmediatePropagation();}},true);
}

let chapterSave=null;
if(titheContinuationRequested){
 document.body.classList.add('material-lab','atrium-preview','shift-player-launch');$('game').closest('details').hidden=true;
 document.title='УЛЕЙ · Десятина';document.querySelector('header .mode').textContent='НИЖНИЙ УЛЕЙ · СКЛАД';document.querySelector('header a').hidden=true;document.querySelector('header a[href="/original/"]').hidden=true;
 document.querySelector('.panel small').textContent='СЮЖЕТНАЯ КАМПАНИЯ · НАРЯД II';document.querySelector('.panel h1').textContent='Десятина';document.querySelector('.panel p').textContent='Сверьте реальный груз и накладную, выясните, кому предназначен паёк. Решения, навыки и награды смены сохранены.';
 const keys='WASD — движение · мышь — обзор · E — действие · I — журнал · V — вид · Esc — пауза';document.querySelector('.keys').textContent=keys;const legend=document.createElement('p');legend.className='shift-launch-keys';legend.textContent=keys;$('demo').after(legend);document.querySelector('.bottom details').hidden=!shiftDiagnostic.visible;
 const back=document.createElement('button');back.type='button';back.className='shift-secondary';back.textContent='Вернуться к Смене VII';back.onclick=()=>location.assign(SHIFT_R7_URL);$('demo').after(back);
 const current=readTithe(localStorage);if(current.status==='ready'){chapterSave=current.save;titheLaunchLabel=current.save.history.length?'Продолжить Десятину':'Войти в Десятину';$('demo').onclick=()=>{if(reloadRequired){location.reload();return;}storyStarting=true;start(loadDemo);};status.textContent='Наряд готов';}
 else{titheLaunchLabel='Вернуться к Смене VII';$('demo').onclick=()=>location.assign(SHIFT_R7_URL);$('error').textContent='Сначала завершите Смену VII и выберите продолжение. Прежние записи не изменены.';back.hidden=true;}
 $('demo').textContent=titheLaunchLabel;$('demo').focus({preventScroll:true});
 if(!debugRequested)for(const type of ['keydown','keyup','keypress'])window.addEventListener(type,e=>{if(e.code==='Backquote'){e.preventDefault();e.stopImmediatePropagation();}},true);
 for(const type of ['keydown','keyup'])window.addEventListener(type,event=>{if(storyRuntime?.handleKey(event)||storyStarting&&!storyRuntime&&[...MOVE_KEYS,'KeyE'].includes(canonicalStoryCode(event.code,activeLaunchBindings))){event.preventDefault();event.stopImmediatePropagation();}},true);
}
if(r34LateRequested){
 document.body.classList.add('material-lab','atrium-preview','shift-player-launch');$('game').closest('details').hidden=true;document.querySelector('.bottom details').hidden=true;
 const chapter=HIVE_CHAPTER_INDEX[chapterId],active=readShiftCampaign(localStorage);document.title='Смена VII · '+chapter.title;document.querySelector('header .mode').textContent='СМЕНА VII · '+chapter.title.toUpperCase();document.querySelector('header a').hidden=true;document.querySelector('header a[href="/original/"]').hidden=true;
 document.querySelector('.panel h1').textContent=chapter.title;document.querySelector('.panel small').textContent='СМЕНА VII · ПРОДОЛЖЕНИЕ ЛИЧНОГО ДЕЛА';document.querySelector('.panel p').textContent='Наряд следует после проверенной Десятины. Ваши выборы и навыки перенесены из собственного дела Смены VII.';document.querySelector('.keys').textContent='WASD — движение · мышь — обзор · E — действие · I — журнал · Esc — пауза';
 const back=document.createElement('button');back.type='button';back.className='shift-secondary';back.textContent='Личное дело Смены VII';back.onclick=()=>location.assign(R34_HUB_URL);$('demo').after(back);
 if(active.status==='ready'&&active.state.chapter===chapterId){r34ExpectedRaw=localStorage.getItem(SHIFT_CAMPAIGN_KEY);$('demo').textContent=active.state.finished?'Посмотреть итог':'Продолжить · '+chapter.title;
 $('demo').onclick=async()=>{if(reloadRequired){location.reload();return;}if(r34Opening||starting||engine)return;r34Opening=true;$('demo').disabled=true;try{const next=await r34OpenLateSession(localStorage,chapterId,r34ExpectedRaw);if(next.status!=='ready'){$('error').textContent=next.message;return;}r34Lease=next.lease;chapterSave=next.save;storyStarting=true;await start(loadDemo);}finally{r34Opening=false;if(!engine)$('demo').disabled=false;}};status.textContent='Личное дело готово';}
 else{$('demo').textContent='Открыть личное дело';$('demo').onclick=()=>location.assign(R34_HUB_URL);$('error').textContent=active.status==='ready'?'Сохранение находится в другой главе.':'Сначала завершите Смену VII и Десятину. Эта ссылка не создаёт сейв.';}
 for(const type of ['keydown','keyup'])window.addEventListener(type,event=>{if(storyRuntime?.handleKey(event)||storyStarting&&!storyRuntime&&[...MOVE_KEYS,'KeyE'].includes(canonicalStoryCode(event.code,activeLaunchBindings))){event.preventDefault();event.stopImmediatePropagation();}},true);
}
if(chapterRequested&&!arrakisRequested&&!titheContinuationRequested&&!r34Flag){
 document.body.classList.add('material-lab','atrium-preview');$('game').closest('details').hidden=true;
 const chapter=HIVE_CHAPTER_INDEX[chapterId],current=readHiveCampaign(localStorage);
 document.title='УЛЕЙ · '+chapter.title;document.querySelector('header .mode').textContent='УЛЕЙ · '+chapter.title.toUpperCase();document.querySelector('header a').hidden=true;document.querySelector('header a[href="/original/"]').hidden=true;
 document.querySelector('.panel h1').textContent=chapter.title;document.querySelector('.panel small').textContent='УЛЕЙ · СЮЖЕТНАЯ КАМПАНИЯ';
 document.querySelector('.panel p').textContent='Продолжение личного дела. Предыдущие решения и награды сохранены.';
 document.querySelector('.keys').textContent='WASD — движение · мышь — обзор · E — действие · I — журнал · Esc — пауза';
 $('demo').textContent='Войти в главу';
 if(current.status==='ready'&&current.state.chapter===chapterId){chapterSave=current.save;$('demo').addEventListener('click',()=>{storyStarting=true;start(loadDemo);});}
 else {$('demo').textContent='Вернуться в главное меню';$('demo').addEventListener('click',()=>location.assign('/xash/?atrium=1&story=1'));$('error').textContent='Сначала завершите предыдущую главу.';}
 for(const type of ['keydown','keyup'])window.addEventListener(type,event=>{if(storyRuntime?.handleKey(event)||storyStarting&&!storyRuntime&&[...MOVE_KEYS,'KeyE'].includes(canonicalStoryCode(event.code,activeLaunchBindings))){event.preventDefault();event.stopImmediatePropagation();}},true);
}
if(arrakisRequested){
 document.body.classList.add('material-lab','atrium-preview','arrakis-story');$('game').closest('details').hidden=true;
 document.title='АРРАКИС · Котловина';document.querySelector('header b').textContent='АРРАКИС';document.querySelector('header .mode').textContent='ЭКСПЕДИЦИЯ · КОТЛОВИНА';document.querySelector('header a').hidden=true;document.querySelector('header a[href="/original/"]').hidden=true;
 document.querySelector('.panel small').textContent='САМОСТОЯТЕЛЬНЫЙ МИР';document.querySelector('.panel h1').textContent='Арракис';document.querySelector('.panel p').textContent='Вода, путь и Шай-Хулуд. Экспедиция в пустыню с отдельным сохранением.';
 document.querySelector('.keys').textContent='WASD — движение · мышь — обзор · E — действие · I — маршрут · Esc — пауза';
 const saved=readArrakis(localStorage);let confirmed=false;
 if(saved.status==='ready'){const b=document.createElement('button');b.className='primary';b.textContent='Продолжить экспедицию';b.id='arrakis-continue';$('demo').before(b);b.onclick=()=>{chapterSave=saved.save;arrakisFresh=false;storyStarting=true;start(loadDemo);};}
 $('demo').textContent='Новая экспедиция';$('demo').onclick=()=>{if(saved.status!=='empty'&&!confirmed){confirmed=true;$('demo').textContent='Заменить сохранение Арракиса';return;}chapterSave=newArrakis();arrakisFresh=true;storyStarting=true;start(loadDemo);};
 for(const type of ['keydown','keyup'])window.addEventListener(type,event=>{if(storyRuntime?.handleKey(event)||storyStarting&&!storyRuntime&&[...MOVE_KEYS,'KeyE'].includes(canonicalStoryCode(event.code,activeLaunchBindings))){event.preventDefault();event.stopImmediatePropagation();}},true);
}
const spaceScale=[.6,.85,1].includes(Number(params.get('quality')))?Number(params.get('quality')):storyRequested||chapterRequested?settings.quality:1;
if(spaceRequested&&shiftDiagnostic.perf){
 const pane=document.createElement('aside');pane.className='engine-perf';pane.textContent='Engine frame time: ожидание 120 кадров';document.body.append(pane);
 const update=()=>{const d=document.body.dataset.enginePerf?.split(',').map(Number);if(d)pane.textContent='Native engine · '+Math.round(1000/d[1])+' FPS · p95 '+d[2].toFixed(1)+' ms · '+canvas.width+'×'+canvas.height;};
 new MutationObserver(update).observe(document.body,{attributes:true,attributeFilter:['data-engine-perf']});
}
let menu=null,resumeMode=false;
if(campaignRequested){menu=setupCampaignMenu(settings,resume=>{resumeMode=resume;audio.init();if(reloadRequired){location.reload();return;}if(onlineGame)onlineGame.join();else start(loadDemo);});}
if(bridgeRequested)mappings['cl_dlls/client_emscripten_wasm32.wasm']='hive_client.wasm';
if(shiftRequested||storyRequested||chapterRequested)mappings['dlls/hl_emscripten_wasm32.wasm']='hive_arrival_server.wasm';
function append(s){const log=$('log');log.textContent=(log.textContent+'\n'+s).slice(-180000);log.scrollTop=log.scrollHeight;}
// Story launch progress represents stages and completed transfers, never an invented percentage.
let loadPanel=null,loadLabel=null,loadBytes=null,received=0,loadStarted=0,loadTimings=[];
function beginLoad(){if(!storyRequested&&!chapterRequested&&!shiftStoryRequested)return;received=0;loadTimings=[];loadStarted=performance.now();loadPanel=document.createElement('div');loadPanel.className='story-load';loadPanel.setAttribute('role','status');loadLabel=document.createElement('strong');loadBytes=document.createElement('small');const track=document.createElement('progress');track.setAttribute('aria-label','Подготовка игры');loadPanel.append(loadLabel,track,loadBytes);$('demo').after(loadPanel);loadPhase(1,'Карта и базовые данные');}
function loadPhase(stage,label){if(!loadPanel)return;loadTimings.push({stage,ms:Math.round(performance.now()-loadStarted)});document.body.dataset.loadPhase=String(stage);loadLabel.textContent=stage+' / 4 · '+label;}
function loadMark(name){if(loadPanel)loadTimings.push({stage:name,ms:Math.round(performance.now()-loadStarted)});}
function finishLoad(){if(assetGate)document.body.dataset.integrityStats=JSON.stringify(assetGate.stats);if(!loadPanel)return;loadPanel.remove();loadPanel=null;loadTimings.push({stage:'ready',ms:Math.round(performance.now()-loadStarted)});document.body.dataset.loadTimings=JSON.stringify(loadTimings);document.body.dataset.loadPhase='ready';document.body.dataset.loadMs=String(Math.round(performance.now()-loadStarted));$('launch').hidden=true;}
function failLoad(){if(loadPanel){loadPanel.remove();loadPanel=null;}document.body.dataset.loadPhase='error';$('launch').hidden=false;}
async function bytes(url){if(materialTransport?.has(url)){const data=await materialTransport.read(url);document.body.dataset.materialTransportMembers=String(materialTransport.stats.membersVerified);document.body.dataset.materialTransportPacks=String(materialTransport.stats.packsLoaded);if(loadPanel){received+=data.length;loadBytes.textContent=(received/1048576).toFixed(1)+' МБ проверено · подготовка ресурсов';}return data;}if(assetGate){const data=await assetGate.bytes(url);if(loadPanel){received+=data.length;loadBytes.textContent=(received/1048576).toFixed(1)+' МБ проверено · подготовка ресурсов';}return data;}const r=await fetch(url,{signal:typeof AbortSignal.timeout==='function'?AbortSignal.timeout(90000):undefined});if(!r.ok)throw Error('HTTP '+r.status+' '+url);const data=new Uint8Array(await r.arrayBuffer());if(loadPanel){received+=data.length;loadBytes.textContent=(received/1048576).toFixed(1)+' МБ получено · подготовка ресурсов';}return data;}
async function batches(entries,fn,limit=4){for(let i=0;i<entries.length;i+=limit){const settled=await Promise.allSettled(entries.slice(i,i+limit).map(fn));const failure=settled.find(x=>x.status==='rejected');if(failure)throw failure.reason;}}
async function releaseMaterialArchives(){
 if(!materialTransport)return;
 const released=await materialTransport.releaseArchives(),body=document.body;
 body.dataset.materialTransportLifecycle='released';body.dataset.materialTransportReleasedPacks=String(released.releasedArchives);body.dataset.materialTransportReleasedBytes=String(released.releasedArchiveBytes);body.dataset.materialTransportLivePacks=String(released.liveArchives);body.dataset.materialTransportLiveBytes=String(released.liveArchiveBytes);
}
function write(fs,path,data){fs.mkdirTree(path.slice(0,path.lastIndexOf('/')));fs.writeFile(path,data);}
function clean(name){const p=name.replaceAll('\\','/').replace(/^\.\//,'');if(p.startsWith('/')||p.split('/').includes('..'))throw Error('Недопустимый путь в ZIP');return p;}
function busy(on){if(menu)menu.setBusy(on);shiftMenu?.setBusy(on);shiftTitheMenu?.setBusy(on);if(shiftStoryRequested&&on)shiftLaunchLabel=$('demo').textContent||shiftLaunchLabel;$('demo').disabled=on;$('game').disabled=on;$('start').disabled=on||!$('game').files.length;if(!menu)$('demo').textContent=on?'Загрузка…':r34LateRequested?(reloadRequired?'Повторить запуск':'Продолжить · '+HIVE_CHAPTER_INDEX[chapterId].title):shiftStoryRequested?(reloadRequired?'Повторить запуск':shiftLaunchLabel):titheContinuationRequested?(reloadRequired?'Повторить запуск':titheLaunchLabel):soloRequested?'Играть':onlineRequested?'Войти в сектор':'Запустить карту';if(!on&&shiftStoryRequested&&!$('launch').hidden)$('demo').focus({preventScroll:true});}
async function authorize(){
 const r=await fetch('/xash/auth',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:$('access').value})});
 if(!r.ok)throw Error(r.status===401?'Неверный код сектора':r.status===429?'Слишком много попыток. Повторите через минуту.':'Не удалось получить доступ к сектору');
}
async function loadDemo(){
 if(shiftRequested||chapterRequested||storyRequested&&params.get('standalone')!=='0'){
  status.textContent='Загрузка автономного прототипа Улья…';
  const files=standaloneConfig(shiftRequested?(movementLab?'hive_movement_lab':shiftArtRequested?'hive_shift_vii_art':shiftStoryRequested?'hive_shift_vii_story':shiftLayout.map):chapterRequested?chapterLayout.map:undefined);
  const playerBase=shiftArtRequested&&params.get('cast')==='1'?'/xash/shift/cast/':'/xash/avatars/';
  const manifest=await fetch(playerBase+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет модели игрока');return r.json();});
  const model=manifest.find(m=>m.style==='default');
  if(!model||!/^a_[a-f0-9]{20}\.mdl$/.test(model.file))throw Error('Неверная модель игрока');
  const raw=await bytes(playerBase+model.file);
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),v=>v.toString(16).padStart(2,'0')).join('');
  if(raw.length>2**21||String.fromCharCode(...raw.slice(0,4))!=='IDST'||hash!==model.sha)throw Error('Неверная контрольная сумма модели игрока');
  files['valve/models/player.mdl']=asPlayerModel(raw);
  files['valve/models/hive/hive_player.mdl']=raw;
  await Promise.all(['gfx.wad','gfx/conchars.lmp','sprites/hud.txt','sprites/hive_hud.spr'].map(async name=>{files['valve/'+name]=await bytes('/xash/bootstrap/'+name.split('/').at(-1));}));
  document.body.dataset.bootstrap='original';
  return zipSync(files,{level:0});
 }
 try{if(soloRequested||spaceRequested)throw Error('external demo only');return await bytes(runtime('demo.zip'));}
 catch{
  status.textContent='Загрузка демоверсии Uplink из исходного репозитория…';
  const data=await bytes('https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip');
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),v=>v.toString(16).padStart(2,'0')).join('');
  if(hash!=='3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088')throw Error('Контрольная сумма демоверсии не совпадает');
  return data;
 }
}
async function start(load){
 if(r34HubRequested||r34InvalidRoute||r34LateRequested&&!r34Lease?.active)return;
 if(reloadRequired){location.reload();return;}if(starting||engine)return;starting=true;activeLaunchBindings=normalizeStoryBindings(settings.bindings);busy(true);beginLoad();$('error').textContent='';status.textContent='Загрузка карты и движка…';
 try{
  if(onlineRequested)await authorize();
  if(params.get('integrity')==='1'&&shiftStoryRequested){loadPhase(1,'Проверка ресурсов');assetGate=createAssetGate(await loadAssetInventory());document.body.dataset.integrityGate='ready';}
  // All native world modes can use exact-byte packaged TGA delivery. The
  // transport gate verifies physical archive and profile even on normal
  // no-integrity entry; old unpacked stages retain individual file loading.
  if(spaceRequested){
   const transportGate=assetGate??createAssetGate(await loadAssetInventory());
   materialTransport=null;materialTransport=await openMaterialTransport(transportGate);
   if(materialTransport)document.body.dataset.materialTransport='verified-material-transport';
  }
  if(campaignRequested||spaceRequested){
    const probe=document.createElement('canvas');const gl=probe.getContext('webgl2',{failIfMajorPerformanceCaveat:false});
    if(!gl)throw Error('WebGL 2 недоступен. Откройте игру в Chrome или Edge на компьютере с аппаратным ускорением.');
    gl.getExtension('WEBGL_lose_context')?.loseContext();
  }
  let [zip,extra,map,appearance]=await Promise.all([load(),bytes(runtime('extras.pk3')),bytes(shiftRequested?new URL('../shift/'+(movementLab?'hive_movement_lab':shiftArtRequested?'hive_shift_vii_art':shiftStoryRequested?'hive_shift_vii_story':shiftLayout.map)+'.bsp',import.meta.url):chapterRequested?new URL('../worlds/'+chapterLayout.worldId+'/'+chapterId+'/'+chapterLayout.map+'.bsp',import.meta.url):labRequested?new URL('../lab/hive_material_lab.bsp',import.meta.url):atriumRequested?new URL('../atrium/hive_atrium_vii.bsp',import.meta.url):mapUrl),avatarRequested?getAppearance():Promise.resolve(null)]);
  if(avatarRequested&&!appearance)throw Error('Сначала подготовьте образ в редакторе');playerModel=!!appearance;
  let mapName=shiftRequested?(movementLab?'hive_movement_lab':shiftArtRequested?'hive_shift_vii_art':shiftStoryRequested?'hive_shift_vii_story':shiftLayout.map):chapterRequested?chapterLayout.map:labRequested?'hive_material_lab':atriumRequested?'hive_atrium_vii':'hive_sector_07',art=[];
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
  loadPhase(2,shiftStoryRequested&&!debugRequested?'Подготовка игрового мира':'Запуск Xash3D / WebAssembly');
  engine=new Xash3D({canvas,renderer:'gles3compat',module:{
   arguments:['-windowed','-ref','webgl2','-width',String(Math.max(320,Math.round(Math.min(innerWidth,spaceRequested?2560:1920)*(campaignRequested?settings.quality:spaceRequested?(shiftPresentationRequested&&!params.has('quality')?settings.quality:spaceScale):1)))),'-height',String(Math.max(240,Math.round(Math.min(innerHeight,spaceRequested?1440:1080)*(campaignRequested?settings.quality:spaceRequested?(shiftPresentationRequested&&!params.has('quality')?settings.quality:spaceScale):1)))),'-console','-dev',(shiftRequested||storyRequested||chapterRequested)?'2':(campaignRequested||spaceRequested)&&params.get('debug')!=='1'?'0':'2',...(playerModel?['+model','hive']:[]),...(shiftRequested||chapterRequested||storyRequested&&params.get('standalone')!=='0'?['+mp_footsteps','0','+hud_draw','0']:[]),...(spaceRequested?['+host_allow_materials',params.get('materials')==='0'?'0':'2']:[]),'+map',mapName],
   locateFile:p=>runtime(mappings[p]??p),
   print:s=>{append(s);if(s.includes('HIVE_ARRIVAL_GATE_NATIVE'))document.body.dataset.arrivalGateNative='true';titheVisuals?.observe(s);storyRuntime?.onEngineLine(s);
    if(arrivalLift?.observe(s)){const l=arrivalLift.telemetry();Object.assign(document.body.dataset,{arrivalLiftStatus:l.status,arrivalLiftDelta:String(l.delta),arrivalLiftSamples:String(l.count),arrivalLiftMoving:String(l.movingObserved),arrivalLiftStarted:String(l.started)});}
    if(spaceRequested){const pose=s.match(/HIVE_LAB_POSE ([\d.\-]+) ([\d.\-]+) ([\d.\-]+) ([\d.\-]+) ([\d.\-]+) (-?\d+)/);if(pose)document.body.dataset.labPose=pose.slice(1).join(',');const light=s.match(/HIVE_LAB_LIGHT (\d)/);if(light)document.body.dataset.labLight=light[1];const trace=s.match(/HIVE_LAB_TRACE ([^\n]+)/);if(trace){document.body.dataset.labTrace=trace[1].replace(/\s+/g,',');document.body.dataset.labTraceSeq=String(Number(document.body.dataset.labTraceSeq||0)+1);}const native=s.match(/HIVE_NATIVE_POSE ([^\n]+)/);if(native)document.body.dataset.nativePose=native[1].replace(/\s+/g,',');const camera=s.match(/HIVE_CAMERA_NATIVE ([^\n]+)/);if(camera)document.body.dataset.nativeCamera=camera[1].replace(/\s+/g,',');const perf=s.match(/HIVE_ENGINE_PERF ([^\n]+)/);if(perf)document.body.dataset.enginePerf=perf[1].replace(/\s+/g,',');const fx=s.match(/HIVE_ATRIUM_FX ([^\n]+)/);if(fx)document.body.dataset.atriumFx=fx[1].replace(/\s+/g,',');const sprite=s.match(/HIVE_ATRIUM_STEAM_MODEL (0|1)/);if(sprite)document.body.dataset.atriumSteamModel=sprite[1];const permit=s.match(/HIVE_ARRIVAL_PERMIT_RENDER (0|1)/);if(permit)document.body.dataset.arrivalPermitRender=permit[1];const pm=s.match(/HIVE_ARRIVAL_PERMIT_MODEL (0|1)/);if(pm)document.body.dataset.arrivalPermitModel=pm[1];}
    if(/Can't initialize any renderer/i.test(s)){reloadRequired=true;failLoad();$('status').textContent='Графический движок не запустился';$('error').textContent='Нет подходящего графического контекста WebGL. Попробуйте открыть игру в Chrome или Edge на компьютере с включённым аппаратным ускорением.';menu?.setBusy(false);$('demo').disabled=false;$('demo').textContent='Попробовать снова';}if(/client connected at/i.test(s)){document.body.dataset.running='true';$('launch').hidden=!gameRequested&&!storyRequested&&!chapterRequested;status.textContent=soloRequested?'Карта отправлена в одиночный режим…':onlineRequested?'Карта загружена. Подключаемся к серверу…':'Карта загружена. Нажмите на игровую область.';queueMicrotask(()=>{try{for(const cmd of ['con_notifytime -1','scr_drawversion 0',...((storyRequested||chapterRequested)&&params.get('debug')!=='1'?['developer 0']:[]),...(playerModel&&!bridgeRequested?['thirdperson','cam_idealyaw 0','cam_idealpitch 10','cam_idealdist 96','cam_snapto 1']:[])])engine.em.command(cmd);}catch{/* optional */}
    if(gameRequested){
      engine.em.command('hive_ping');
      createOnlineGame(engine,appearance,canvas,art,{solo:soloRequested,campaign:campaignRequested,resume:resumeMode,settings,audio,applyAppearance:params.get('appearanceEdited')==='1'}).then(game=>{onlineGame=game;game.join();}).catch(e=>{$('error').textContent='Не удалось запустить игру: '+e.message;append(String(e));reloadRequired=true;menu?.setBusy(false);$('demo').disabled=false;status.textContent='Ошибка запуска. Попробуйте войти заново.';});
    }else if(spaceRequested){
      engine.em.command((shiftRequested||chapterRequested)?'hive_chapter_enable':labRequested?'hive_lab_enable':'hive_space_enable');
      if(chapterRequested){activateChapterLights(engine,chapterLayout.zoneId);activateChapterHero(engine,chapterHero,arrakisRequested||titheContinuationRequested?null:r34LateRequested?shiftCampaignState(chapterSave):readHiveCampaign(localStorage).state);if(!arrakisRequested)activateChapterDecor(engine,chapterLayout);if(chapterLayout.zoneId==='vox')activateVoxR33Kit(engine,voxR33Kit);if(titheContinuationRequested){titheVisuals=createTitheVisualController(engine,titheVisualEntries);titheVisuals.sync(readTithe(localStorage).state);}}
      if(atriumRequested){activateAtriumHero(engine,atriumHero);activateAtriumDecor(engine,atriumDecor);if(params.get('effects')==='0'||storyRequested&&settings.atriumEffects===false)engine.em.command('hive_atrium_fx 0');if(params.get('debug')==='1'){engine.em.command('bind F7 hive_atrium_fx_toggle');engine.em.command('bind F8 hive_atrium_particles_toggle');}}
      if(labRequested&&params.get('materialview')==='1'){
       // Fixed camera ONLY for reproducible lab image comparisons, never campaign movement.
       for(const cmd of ['hive_begin','hive_camera 0 240 82 0 90','hive_commit'])engine.em.command(cmd);
      }
      engine.em.command('bind e +use');for(const cmd of shiftDiagnostic.labKeys?['bind l hive_lab_light','bind t hive_lab_trace']:['unbind l','unbind t'])engine.em.command(cmd);engine.em.command('bind LEFTARROW +left');engine.em.command('bind RIGHTARROW +right');
      for(const cmd of ['unbind MOUSE1','unbind MOUSE2','hud_draw 0','default_fov 90','sensitivity 2',...nativeMovementCommands(movementLab?'classic':['classic','measured'].includes(params.get('movement'))?params.get('movement'):settings.movement,params.has('wheeljump')?params.get('wheeljump')==='1':settings.wheelJump,(storyRequested||chapterRequested||shiftStoryRequested)?activeLaunchBindings:null)])engine.em.command(cmd);
      document.body.dataset.labReady='true';
      if(storyRequested){loadPhase(4,'Подготовка жителей и истории');engine.em.command('hive_arrival_look 0');$('status').textContent='Загрузка жителей…';createArrivalRuntime(engine,canvas,{resume:storyResume,origin:storyOrigin,audio,settings,liftMotion:arrivalLift,onJoin:()=>{finishLoad();if(resetCampaignOnJoin){localStorage.removeItem(HIVE_CAMPAIGN_KEY);resetCampaignOnJoin=false;}}}).then(runtime=>{storyRuntime=runtime;storyStarting=false;document.body.dataset.arrivalReady='true';}).catch(e=>{failLoad();append(String(e));$('error').textContent='Не удалось запустить Прибытие: '+e.message;$('launch').hidden=false;$('demo').disabled=false;reloadRequired=true;});}
      else if(chapterRequested){loadPhase(4,'Подготовка жителей и истории');engine.em.command('hive_arrival_look 0');$('status').textContent='Загрузка жителей…';(arrakisRequested?createArrakisRuntime(engine,canvas,chapterSave,localStorage,{fresh:arrakisFresh,onLoaded:finishLoad}):titheContinuationRequested?createTitheShiftRuntime(engine,canvas,chapterSave,localStorage,{visuals:titheVisuals,onLoaded:finishLoad}):createHiveChapterRuntime(engine,canvas,chapterLayout,chapterSave,localStorage,{onLoaded:finishLoad,...(r34LateRequested?{domain:r34Lease.domain,chapterUrl:r34LateUrl,menuUrl:R34_HUB_URL}:{})})).then(runtime=>{storyRuntime=runtime;storyStarting=false;}).catch(e=>{failLoad();append(String(e));if(r34LateRequested)r34Lease?.release();$('error').textContent='Не удалось запустить главу: '+e.message;$('launch').hidden=false;$('demo').disabled=false;reloadRequired=true;});}
      else if(shiftIntroRequested){loadPhase(4,'Подготовка жителей и истории');if(shiftArtRequested){activateShiftHero(engine,shiftHero);if(params.get('readyProps')==='1')activateShiftReadyProps(engine,params.get('reconstruction')==='1',params.get('debug')==='1'?params.get('propProbe'):null);if(params.get('reconstruction')==='1'){const industrial=params.get('industrialProps')==='1';activateShiftLore(engine,industrial);if(industrial){activateShiftIndustrial(engine,weighKit.length===5);if(params.get('galleryArt')==='1'&&params.get('readyProps')==='1'){activateShiftGallery(engine,weighKit.length===5);activateShiftServiceKit(engine,shiftR14Kit);activateShiftAuthorityKit(engine,shiftR18Kit);activateShiftRecordsKit(engine,shiftR19Kit);activateWeighHall(engine,weighKit);}}}if(params.get('debug')==='1'&&params.has('shadowProbe')){engine.em.command('r_shadows '+(params.get('shadowProbe')==='1'?'1':'0'));engine.em.command('r_shadows');}activateChapterLights(engine,params.get('reconstruction')==='1'?'shift-reconstruction':'shift-art');engine.em.command('hive_shift_fx '+(settings.atriumEffects?'1':'0'));if(params.get('reconstruction')==='1'&&params.get('reconstructionFx')==='1')engine.em.command('hive_reconstruction_fx 1');}playShiftIntro(engine,canvas,{reduced:settings.reduceMotion,resume:!shiftFresh&&readShift(shiftStorage).status==='ready',readBytes:bytes,artCast:shiftArtRequested&&params.get('cast')==='1'}).then(async(presenter)=>{loadMark('cast-and-intro');if(shiftStoryRequested)storyRuntime=await createShiftRuntime(engine,canvas,{storage:shiftStorage,slot:shiftSlotsRequested?shiftSlot:null,presenter,origin:shiftOrigin,npc:params.get('npc')==='1',npcProbe:shiftDiagnostic.probe,art:shiftArtRequested,fresh:shiftFresh,presentation:shiftPresentationRequested,r14Service:shiftR14Kit.length===3,weighHall:weighKit.length===5,cinematic:params.get('cinematic')==='1'});loadMark('shift-runtime');document.body.dataset.shiftGreyboxReady='true';document.body.classList.remove('shift-intro-loading');if(shiftStoryRequested)finishLoad();}).catch(e=>{document.body.classList.remove('shift-intro-loading');append(String(e));if(shiftStoryRequested){reloadRequired=true;failLoad();busy(false);$('status').textContent='Не удалось подготовить смену';$('error').textContent=debugRequested?'Не удалось загрузить сцену: '+e.message:'Смена не загрузилась. Попробуйте открыть её снова. Сохранение не изменено.';}else $('error').textContent='Не удалось загрузить сцену: '+e.message;});}
      else if(shiftRequested){document.body.dataset.shiftGreyboxReady='true';$('status').textContent=movementLab?'Физика GoldSrc · Space прыжок · Ctrl/C присед · Shift ходьба':'Смена VII · грейбокс · дверь управления E';}
      else $('status').textContent=atriumRequested?'Атриум VII · кликните для управления':'Лаборатория · кликните в игровую область';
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
  loadPhase(3,'Материалы, модели и освещение');
  const fs=engine.em.FS;fs.mkdirTree('/rodir/valve');
  for(const [name,data] of Object.entries(files))write(fs,'/rodir/'+clean(name),data);
  if(appearance){const player=asPlayerModel(appearance.bytes);write(fs,'/rodir/valve/models/player.mdl',player);write(fs,'/rodir/valve/models/player/hive/hive.mdl',player);if(bridgeRequested)write(fs,'/rodir/valve/models/hive/local.mdl',appearance.bytes);if(shiftArtRequested)write(fs,'/rodir/valve/models/hive/hive_player.mdl',appearance.bytes);document.body.dataset.avatar=appearance.state.head;}
  if(spaceRequested&&params.get('materials')!=='0'){loadMark('textures-start');
   const materials=shiftArtRequested?(params.get('shrineArt')==='1'?[...SHIFT_MATERIALS,'AT_MARBLE','AT_MOSAIC','AT_MEDIEVAL','R14_WALL','R17_SEAT','R17_BENCH','R17_QUEUE','R17_BRASS','R18_MASON','R18_VAULT','R18_GRATE','R18_FLOOR','R18_STEEL','R18_IRON','R18_RIB','R18_BRASS','R18_LANCET_A','R18_LANCET_B','R18_LANCET_C','R19_STONE','R19_FLOOR','R19_STEEL','R19_IRON','R19_RIB','R19_BRASS','R19_FOLIO','R19_PAINT','R19_RAIL','R19_ARCH']:[...SHIFT_MATERIALS,'R14_WALL','R17_SEAT','R17_BENCH','R17_QUEUE','R17_BRASS','R18_MASON','R18_VAULT','R18_GRATE','R18_FLOOR','R18_STEEL','R18_IRON','R18_RIB','R18_BRASS','R18_LANCET_A','R18_LANCET_B','R18_LANCET_C','R19_STONE','R19_FLOOR','R19_STEEL','R19_IRON','R19_RIB','R19_BRASS','R19_FOLIO','R19_PAINT','R19_RAIL','R19_ARCH']):arrakisRequested?['AR_SAND','AR_FLOOR','AR_ROCK','AR_PLASTER','AR_COPPER','AR_DARK']:labRequested?['LAB_METAL','LAB_CONCRETE','LAB_PAINT','LAB_CLOTH','LAB_GLASS','LAB_SIGNAL']:['AT_STONE','AT_STEEL','AT_PAINT','AT_BRASS','AT_FLOOR','AT_RAIL','AT_GLASS','AT_FABRIC','AT_LIGHT','AT_COOL'];
   const plan=await planR42AtriumMaterials(mapName,map,materials,!!materialTransport&&!shiftRequested&&!arrakisRequested&&!labRequested&&!debugRequested);
   const expand=names=>names.flatMap(name=>((name==='LAB_SIGNAL'||name==='AT_LIGHT'||name==='AT_COOL')?['','_normal','_luma']:['','_normal']).filter(suffix=>suffix!=='_normal'||params.get('normals')!=='0').map(suffix=>name+suffix+'.tga'));
   const textures=expand(plan.names);document.body.dataset.materialPlanMode=plan.mode;document.body.dataset.materialPlanReason=plan.reason;document.body.dataset.materialPlanSelected=String(textures.length);document.body.dataset.materialPlanSkipped=String(expand(materials).length-textures.length);
   const packed=!materialTransport&&shiftArtRequested&&assetGate&&params.get('pack')==='1'&&params.get('normals')!=='0'?await loadShiftMaterialPack(assetGate,bytes):null;
   document.body.dataset.materialTransport=materialTransport?'verified-material-transport':packed?'verified-pack':'individual';
   await batches(textures,async file=>{
    const url=new URL(shiftArtRequested?'../shift/materials/'+file:arrakisRequested?'../worlds/arrakis/basin/materials/'+file:'../'+(labRequested?'lab':'atrium')+'/materials/'+file,import.meta.url);
    const data=packed?.[file]??await bytes(url);if(data.length>4*1024*1024)throw Error('Слишком большая текстура '+file);
    const target='/rodir/valve/materials/maps/'+mapName+'.bsp/'+file;write(fs,target,data);
    if(materialTransport?.has(url)){await materialTransport.verifyMounted(url,fs.readFile(target));document.body.dataset.materialTransportMounted=String(materialTransport.stats.mountedVerified);document.body.dataset.materialTransportMountedBytes=String(materialTransport.stats.mountedBytes);}
   });
  }
  loadMark('textures-mounted');
  if(arrakisRequested){await batches(['bk','dn','ft','lf','rt','up'],async face=>{
    const url='/xash/worlds/arrakis/basin/sky/arrakis'+face+'.tga',target='/rodir/valve/gfx/env/arrakis'+face+'.tga';write(fs,target,await bytes(url));
    if(materialTransport?.has(url)){await materialTransport.verifyMounted(url,fs.readFile(target));document.body.dataset.materialTransportMounted=String(materialTransport.stats.mountedVerified);document.body.dataset.materialTransportMountedBytes=String(materialTransport.stats.mountedBytes);}
   });await loadArrakisWorm(fs);await loadAtriumFx(fs);chapterHero=await loadChapterHero(fs,chapterLayout);}
  else if(chapterRequested){chapterHero=await loadChapterHero(fs,chapterLayout);await loadAtriumDecor(fs);if(chapterLayout.zoneId==='vox')voxR33Kit=await loadVoxR33Kit(fs);if(titheContinuationRequested)titheVisualEntries=await prepareTitheVisuals(fs,chapterLayout);}
  if(shiftArtRequested){[shiftHero]=await Promise.all([loadShiftHero(fs),loadAtriumFx(fs)]);if(params.get('reconstructionFx')==='1')await loadAuthorityScatter(fs);if(params.get('readyProps')==='1')await loadShiftReadyProps(fs);if(params.get('reconstruction')==='1'){await loadShiftLore(fs);if(params.get('industrialProps')==='1'){await loadShiftIndustrial(fs);if(params.get('galleryArt')==='1'&&params.get('readyProps')==='1'){await loadShiftGallery(fs);[shiftR14Kit,shiftR18Kit,shiftR19Kit,weighKit]=await Promise.all([loadShiftServiceKit(fs),loadShiftAuthorityKit(fs),loadShiftRecordsKit(fs),loadWeighHall(fs)]);}}}loadMark('hero-and-fx');}
  if(atriumRequested){atriumHero=await loadAtriumHero(fs);await loadAtriumFx(fs);atriumDecor=await loadAtriumDecor(fs);if(storyRequested)await loadArrivalPermit(fs);}
  write(fs,'/rodir/valve/extras.pk3',extra);write(fs,'/rodir/valve/maps/'+mapName+'.bsp',map);for(const asset of art)write(fs,'/rodir/valve/models/hive/'+asset.name+'.mdl',asset.data);document.body.dataset.art=String(art.length);document.body.dataset.hiveMap=mapName;
  write(fs,'/rodir/valve/maps/'+mapName+'_load.cfg',new TextEncoder().encode('bind w +forward\nbind a +moveleft\nbind s +back\nbind d +moveright\nbind SPACE +jump\n'+(spaceRequested?'bind e +use\nbind l hive_lab_light\n':'')));
  await releaseMaterialArchives();fs.chdir('/rodir');loadMark('engine-main');engine.main();
 }catch(error){if(r34LateRequested)r34Lease?.release();failLoad();append(String(error));$('error').textContent=titheContinuationRequested&&!debugRequested?'Склад не загрузился. Повторите запуск или вернитесь к Смене VII. Записи сохранены.':shiftStoryRequested&&!debugRequested&&!/WebGL|графическ|сохранен/i.test(error.message)?'Не удалось запустить смену. Проверьте соединение и попробуйте снова.':'Не удалось запустить: '+error.message;status.textContent='Ошибка запуска';if(campaignRequested&&!/WebGL|графическ/i.test(error.message))menu?.showRecovery();if(engine)reloadRequired=true;engine=undefined;}
 finally{await releaseMaterialArchives();starting=false;if(!engine)busy(false);}
}
if(spaceRequested){const release=()=>{if(engine&&document.body.dataset.labReady==='true')for(const cmd of RELEASE_NATIVE_MOVEMENT)engine.em.command(cmd);};window.addEventListener('blur',release);document.addEventListener('pointerlockchange',()=>{if(document.pointerLockElement!==canvas)release();});}
if(!r34HubRequested&&!r34InvalidRoute&&!campaignRequested&&!storyRequested&&!chapterRequested)$('demo').addEventListener('click',()=>{if(reloadRequired){location.reload();return;}if(onlineGame)onlineGame.join();else start(loadDemo);});$('game').addEventListener('change',()=>{$('start').disabled=!$('game').files.length;});$('start').addEventListener('click',()=>{if(campaignRequested)audio.init();start(async()=>new Uint8Array(await $('game').files[0].arrayBuffer()));});
$('fullscreen').addEventListener('click',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}catch{status.textContent='Полноэкранный режим недоступен в этом окне. Откройте страницу в браузере.';}});
document.addEventListener('fullscreenchange',()=>{$('fullscreen').textContent=document.fullscreenElement?'Выйти из полного экрана':'На весь экран';});
canvas.addEventListener('webglcontextlost',e=>{if(!shiftStoryRequested&&!chapterRequested&&!storyRequested)return;e.preventDefault();if(r34LateRequested)r34Lease?.release();reloadRequired=true;try{for(const cmd of RELEASE_NATIVE_MOVEMENT)engine?.em.command(cmd);}catch{}if(document.pointerLockElement)document.exitPointerLock();failLoad();$('launch').hidden=false;$('demo').disabled=false;$('demo').textContent='Восстановить игру';$('error').textContent='Графический контекст потерян. Перезапустите сцену; последняя запись сохранения останется.';document.body.dataset.loadPhase='context-lost';});
for(const type of ['keydown','keyup','keypress'])window.addEventListener(type,event=>{if((storyRequested||chapterRequested||shiftStoryRequested)&&type==='keyup'&&[...MOVE_KEYS,'KeyE'].includes(canonicalStoryCode(event.code,activeLaunchBindings)))return;if(event.target instanceof HTMLElement&&event.target.closest('button,input,a,summary,select,textarea')&&!(campaignRequested&&event.code==='Escape'))event.stopImmediatePropagation();},true);

if(r34HubRequested||r34InvalidRoute){document.body.classList.add('shift-player-launch');document.querySelector('.bottom details').hidden=true;document.querySelector('header a').hidden=true;document.querySelector('header a[href="/original/"]').hidden=true;document.querySelector('.keys').textContent='Выберите личное дело';document.title='УЛЕЙ · Личное дело Смены VII';document.querySelector('header .mode').textContent='СЕКТОР VII · ЛИЧНОЕ ДЕЛО';status.textContent=r34InvalidRoute?'Запрошена несовместимая глава. Сохранения не изменены.':'Выберите продолжение или новую смену';r34SetupHub(localStorage,{warning:r34InvalidRoute?'Запрошена несовместимая глава. Сохранения не изменены.':''});}
 document.body.dataset.launchUiReady='true';
