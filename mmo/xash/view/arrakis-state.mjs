// V1 saves remain event-for-event replayable; no rewriting/migrating an old
// save on load. V2 is fresh-expedition-only: actual branch marker and typed
// native dispenser/condenser interactions. No timed water drain or combat.
import {needsArrakisObjectProof,verifyArrakisObjectProof} from './arrakis-object-proof.mjs';
export const ARRAKIS_KEY='atelier.arrakis.v1';
export const ARRAKIS_ACTIONS=Object.freeze([
 {id:'take-water',target:'water',label:'Получить две меры воды',requires:[],water:2},
 {id:'hear-guide',target:'guide',label:'Выслушать проводника',requires:['take-water']},
 {id:'route-shade',target:'shelter',label:'Идти по камню и выбрать тень',requires:['hear-guide'],route:'shade',water:0},
 {id:'route-short',target:'shelter',label:'Выбрать прямой переход, потратив меру воды',requires:['hear-guide'],route:'direct',water:-1},
 {id:'observe-worm',target:'lookout',label:'Наблюдать Шай-Хулуда с каменного уступа',requires:['hear-guide'],needsRoute:true,scene:true},
 {id:'recover-water',target:'station',label:'Собрать резерв из конденсатора',requires:['observe-worm'],needsScene:true,water:1},
 {id:'water-community',target:'station',label:'Передать резерв общине',requires:['observe-worm'],needsScene:true,decision:'community',water:-1},
 {id:'water-expedition',target:'station',label:'Оставить резерв экспедиции',requires:['observe-worm'],needsScene:true,decision:'expedition',water:0},
 {id:'finish',target:'exit',label:'Покинуть котловину',requires:['observe-worm'],needsScene:true,needsDecision:true,finish:true}
]);
const legacy=Object.fromEntries(ARRAKIS_ACTIONS.map(a=>[a.id,a]));
export const ARRAKIS_ACTIONS_V2=Object.freeze([
 {...legacy['take-water'],label:'Проверить и открыть дозатор воды',object:true},legacy['hear-guide'],legacy['route-shade'],legacy['route-short'],
 {id:'cross-shade',target:'shade-route',label:'Подтвердить каменную метку теневого маршрута',requires:['route-shade'],routeOnly:'shade',routePass:true},
 {id:'cross-direct',target:'direct-route',label:'Подтвердить метку прямого перехода',requires:['route-short'],routeOnly:'direct',routePass:true},
 {...legacy['observe-worm'],needsRoutePass:true},
 {...legacy['recover-water'],label:'Проверить давление и собрать резерв',object:true},
 {...legacy['water-community'],requires:['recover-water'],object:true},
 {...legacy['water-expedition'],requires:['recover-water'],object:true},legacy['finish']
]);
export const arrakisActions=s=>s.version===2?ARRAKIS_ACTIONS_V2:ARRAKIS_ACTIONS;
export const newArrakis=()=>({version:2,worldId:'arrakis',zoneId:'basin',history:[]});
export const newLegacyArrakis=()=>({version:1,worldId:'arrakis',zoneId:'basin',history:[]});
export function arrakisOptions(s,target=null){
 if(s.finished)return[];
 return arrakisActions(s).filter(a=>(!target||a.target===target)&&!s.used[a.id]&&a.requires.every(k=>s.used[k])&&(!a.route||!s.route)&&(!a.needsRoute||s.route)&&(!a.routeOnly||a.routeOnly===s.route)&&(!a.needsRoutePass||s.routePass)&&(!a.needsScene||s.sceneSeen)&&(!a.decision||!s.decision)&&(!a.needsDecision||s.decision)&&s.water+(a.water??0)>=0);
}
function apply(s,e){
 if(!e||s.finished)return false;
 if(e.type==='scene-complete'){
  if(e.id!=='shai-hulud'||!s.used['observe-worm']||s.sceneSeen||!['complete','skip'].includes(e.mode))return false;s.sceneSeen=true;return true;
 }
 if(e.type!=='choice')return false;const a=arrakisOptions(s,e.target).find(x=>x.id===e.action);if(!a)return false;
 if(s.version===2){if(a.object&&!verifyArrakisObjectProof(a.id,e.proof))return false;if(!a.object&&Object.hasOwn(e,'proof'))return false;}
 s.used[a.id]=true;s.water+=a.water??0;if(a.route)s.route=a.route;if(a.routePass)s.routePass=s.route;if(a.scene)s.scenePending=true;if(a.decision)s.decision=a.decision;if(a.finish)s.finished=true;return true;
}
export function arrakisState(save){
 if(![1,2].includes(save?.version)||save.worldId!=='arrakis'||save.zoneId!=='basin'||!Array.isArray(save.history)||save.history.length>40)throw Error('Invalid Arrakis save');
 const s={version:save.version,worldId:'arrakis',zoneId:'basin',water:0,used:{},route:null,routePass:null,scenePending:false,sceneSeen:false,decision:null,finished:false};
 for(const e of save.history)if(!apply(s,e))throw Error('Invalid Arrakis history');return s;
}
export function arrakisAppend(save,event){const s=arrakisState(save);if(!apply(s,event))return null;const next={...save,history:[...save.history,JSON.parse(JSON.stringify(event))]};arrakisState(next);return next;}
export function readArrakis(storage){try{const x=storage.getItem(ARRAKIS_KEY);if(!x)return{status:'empty'};const save=JSON.parse(x);return{status:'ready',save,state:arrakisState(save)};}catch{return{status:'invalid'};}}
export function writeArrakis(storage,save){try{arrakisState(save);storage.setItem(ARRAKIS_KEY,JSON.stringify(save));return true;}catch{return false;}}
