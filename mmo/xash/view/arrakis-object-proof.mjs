// R4 typed native-object workbench contract. No time-based water loss.
// A correctly ordered player operation and exact acknowledged model state
// are separate requirements; replay verifies durable typed proof only.
const step=(verb,field,mode=null)=>Object.freeze({verb,field,...(mode?{mode}:{})});
const list=(...x)=>Object.freeze(x);
export const ARRAKIS_OBJECTS=Object.freeze({
 'take-water':Object.freeze({kind:'water',initial:'sealed',final:'filled',title:'Дозатор воды',steps:list(step('inspect','seal'),step('operate','valve','open'),step('fill','two-measures','filled'),step('confirm','dispensed')),reading:Object.freeze({measures:2,valve:'open',record:'dispensed'})}),
 'recover-water':Object.freeze({kind:'condenser',initial:'idle',final:'recovered',title:'Конденсатор',steps:list(step('inspect','pressure','inspected'),step('select','available-reserve'),step('operate','reserve-valve','recovered'),step('confirm','collected')),reading:Object.freeze({reserve:1,pressure:'stable',record:'collected'})}),
 'water-community':Object.freeze({kind:'condenser',initial:'recovered',final:'community',title:'Распределение резерва',steps:list(step('select','community','community'),step('confirm','community')),reading:Object.freeze({destination:'community',reserve:1})}),
 'water-expedition':Object.freeze({kind:'condenser',initial:'recovered',final:'expedition',title:'Распределение резерва',steps:list(step('select','expedition','expedition'),step('confirm','expedition')),reading:Object.freeze({destination:'expedition',reserve:1})})
});
export const needsArrakisObjectProof=id=>Object.hasOwn(ARRAKIS_OBJECTS,id);
const eq=(a,b)=>a!==null&&b!==null&&typeof a==='object'&&typeof b==='object'&&!Array.isArray(a)&&!Array.isArray(b)&&Object.keys(a).length===Object.keys(b).length&&Object.entries(b).every(([k,v])=>a[k]===v);
export function verifyArrakisObjectProof(id,proof){const c=ARRAKIS_OBJECTS[id];return Boolean(c&&proof&&Object.keys(proof).length===2&&Array.isArray(proof.steps)&&proof.steps.length===c.steps.length&&proof.steps.every((s,i)=>eq(s,c.steps[i]))&&eq(proof.reading,c.reading));}
export function newArrakisObject(id){if(!needsArrakisObjectProof(id))throw Error('Unknown Arrakis workbench');return {id,index:0,steps:[],complete:false};}
export function advanceArrakisObject(model,verb,field){const c=ARRAKIS_OBJECTS[model?.id];if(!c||model.complete||model.index!==model.steps.length||!model.steps.every((v,i)=>eq(v,c.steps[i])))return null;const wanted=c.steps[model.index];if(!wanted||wanted.verb!==verb||wanted.field!==field)return{status:'retry',model};const steps=[...model.steps,{...wanted}],complete=steps.length===c.steps.length,next={...model,index:steps.length,steps,complete};return{status:complete?'complete':'progress',model:next,mode:wanted.mode??null,...(complete?{proof:{steps,reading:{...c.reading}}}:{})};}
