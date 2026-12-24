// R7.1 typed, ordered evidence. Pure validation only. The real runtime must
// independently authorize the physical target, present actual prop state,
// and refuse observation when native scale/stock display is not ready.
const step=(verb,field)=>Object.freeze({verb,field});
const sequence=(...parts)=>Object.freeze(parts.map(([v,f])=>step(v,f)));
export const TITHE_LABELS=Object.freeze({
 invoice:'Накладная VII · A-17 / A-17 / Б-04',
 a17:'A-17 · провизия · целая печать · текущая смена',
 b04:'Б-04 · фильтры · целая печать · текущая смена',
 a17Reading:'A-17 · фактический лот: 1 · контрольная отметка 1,00 нормы',
 duplicate:'Вторая строка A-17 · повтор той же накладной',
 filter:'Б-04 · фильтры · не относятся к распределению пайков'
});
export const FREIGHT_OBJECTS=Object.freeze({
 'tithe-open':{title:'Накладная смены',steps:sequence(['inspect','invoice'],['take','invoice'])},
 'tithe-inspect-west':{title:'Партия A-17',steps:sequence(['inspect','lot'],['inspect','contents'],['inspect','seal'],['record','cargo-a17'])},
 'tithe-inspect-east':{title:'Партия Б-04',steps:sequence(['inspect','lot'],['inspect','contents'],['inspect','seal'],['record','cargo-b04'])},
 'tithe-measure':{title:'Контрольный замер A-17',steps:sequence(['inspect','zero-reference'],['select','a17'],['measure','a17'],['inspect','reading-one'],['record','measurement']),reading:{lot:'A-17',lotCount:1,relativeMass:1,calibrated:true}},
 'tithe-measure-assisted':{title:'Техника · контрольный замер A-17',steps:sequence(['self-test','zero-reference'],['measure','a17'],['inspect','reading-one'],['record','measurement']),reading:{lot:'A-17',lotCount:1,relativeMass:1,calibrated:true}},
 'tithe-reconcile':{title:'Сверка ведомости',steps:sequence(['inspect','invoice'],['inspect','a17-reference'],['inspect','b04-reference'],['mark','a17-duplicate'],['confirm','corrected-ledger']),reading:{duplicate:'A-17',recordedLots:2,verifiedLots:1,independentLot:'Б-04'}},
 'tithe-reconcile-assisted':{title:'Знание порядков · сверка ведомости',steps:sequence(['compare','verified-references'],['mark','a17-duplicate'],['confirm','corrected-ledger']),reading:{duplicate:'A-17',recordedLots:2,verifiedLots:1,independentLot:'Б-04'}},
 'tithe-observe-stock':{title:'Проверить отметку на партии A-17',steps:sequence(['inspect','stock-indicator'],['record','cargo-outcome']),dynamic:true},
 'tithe-observe-allocation':{title:'Проверить отметку распределения',steps:sequence(['inspect','allocation-indicator'],['record','outcome']),dynamic:true}
});
for(const c of Object.values(FREIGHT_OBJECTS)){if(c.reading)Object.freeze(c.reading);Object.freeze(c);}
export const requiresFreightProof=id=>Object.hasOwn(FREIGHT_OBJECTS,id);
const equal=(a,b)=>a!==null&&b!==null&&typeof a==='object'&&typeof b==='object'&&!Array.isArray(a)&&!Array.isArray(b)&&Object.keys(a).length===Object.keys(b).length&&Object.entries(b).every(([k,v])=>a[k]===v);
function readingFor(id,state){const c=FREIGHT_OBJECTS[id];if(!c)return null;if(c.dynamic){if(!state?.decision||!state.stock?.a17)return null;return {a17:state.stock.a17.destination,lotCount:1,b04:'filters-reserved'};}return c.reading?{...c.reading}:null;}
export function verifyFreightProof(id,proof,state){
 const c=FREIGHT_OBJECTS[id];if(!c||!proof||typeof proof!=='object'||Array.isArray(proof)||!Array.isArray(proof.steps)||proof.steps.length!==c.steps.length)return false;
 const reading=readingFor(id,state);
 if(c.dynamic&&!reading)return false;
 if(Object.keys(proof).length!==(reading?2:1)||!proof.steps.every((s,i)=>equal(s,c.steps[i])))return false;
 return reading?equal(proof.reading,reading):!Object.hasOwn(proof,'reading');
}
// UI workbench model: incorrect order/field does not advance. The model
// only produces proof at the final explicit record/confirm/take operation.
export function newFreightWorkbench(id,state){if(!FREIGHT_OBJECTS[id]||FREIGHT_OBJECTS[id].dynamic&&!readingFor(id,state))throw Error('Unavailable freight workbench');return{id,index:0,steps:[],complete:false};}
export function advanceFreightWorkbench(model,verb,field,state){
 const c=FREIGHT_OBJECTS[model?.id];if(!c||model.complete||model.index!==model.steps.length||!model.steps.every((s,i)=>equal(s,c.steps[i])))return null;
 const chosen={verb,field},wanted=c.steps[model.index];
 if(!wanted||!equal(chosen,wanted))return{status:'retry',model,feedback:'Сверьте физический источник и порядок действий. Запись не принята.'};
 const steps=[...model.steps,chosen],complete=steps.length===c.steps.length,next={...model,index:steps.length,steps,complete};
 if(!complete)return{status:'progress',model:next};
 const reading=readingFor(model.id,state),proof={steps,...(reading?{reading}:{})};
 return verifyFreightProof(model.id,proof,state)?{status:'complete',model:next,proof}:null;
}
