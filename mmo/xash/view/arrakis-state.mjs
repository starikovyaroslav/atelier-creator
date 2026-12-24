// Independent event-sourced desert episode. Water is spent only on explicit
// route decisions, never on elapsed time or an inactive browser. No import
// from Hive saves, no combat, no shared inventory/reputation.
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
export const newArrakis=()=>({version:1,worldId:'arrakis',zoneId:'basin',history:[]});
export function arrakisOptions(s,target=null){
 if(s.finished)return[];
 return ARRAKIS_ACTIONS.filter(a=>(!target||a.target===target)&&!s.used[a.id]&&a.requires.every(k=>s.used[k])&&(!a.route||!s.route)&&(!a.needsRoute||s.route)&&(!a.needsScene||s.sceneSeen)&&(!a.decision||!s.decision)&&(!a.needsDecision||s.decision)&&s.water+(a.water??0)>=0);
}
function apply(s,e){
 if(!e||s.finished)return false;
 if(e.type==='scene-complete'){
  if(e.id!=='shai-hulud' ||!s.used['observe-worm']||s.sceneSeen||!['complete','skip'].includes(e.mode))return false;
  s.sceneSeen=true;return true;
 }
 if(e.type!=='choice')return false;const a=arrakisOptions(s,e.target).find(x=>x.id===e.action);if(!a)return false;
 s.used[a.id]=true;s.water+=a.water??0;if(a.route)s.route=a.route;if(a.scene)s.scenePending=true;if(a.decision)s.decision=a.decision;if(a.finish)s.finished=true;return true;
}
export function arrakisState(save){
 if(save?.version!==1||save.worldId!=='arrakis'||save.zoneId!=='basin'||!Array.isArray(save.history)||save.history.length>40)throw Error('Invalid Arrakis save');
 const s={worldId:'arrakis',zoneId:'basin',water:0,used:{},route:null,scenePending:false,sceneSeen:false,decision:null,finished:false};
 for(const e of save.history)if(!apply(s,e))throw Error('Invalid Arrakis history');
 return s;
}
export function arrakisAppend(save,event){const s=arrakisState(save);if(!apply(s,event))return null;const next={...save,history:[...save.history,JSON.parse(JSON.stringify(event))]};arrakisState(next);return next;}
export function readArrakis(storage){try{const x=storage.getItem(ARRAKIS_KEY);if(!x)return{status:'empty'};const save=JSON.parse(x);return{status:'ready',save,state:arrakisState(save)};}catch{return{status:'invalid'};}}
export function writeArrakis(storage,save){try{arrakisState(save);storage.setItem(ARRAKIS_KEY,JSON.stringify(save));return true;}catch{return false;}}
