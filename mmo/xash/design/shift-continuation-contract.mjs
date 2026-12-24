// R7 preproduction contract only. Not mounted by any runtime, does not
// write storage or advance campaign, never converts a Shift save into
// fictional Arrival v4 evidence. Caller must opt into a future version.
import {shiftState} from '../view/shift-vii-domain.mjs';
import {verifyShiftObservation} from '../view/shift-actor-memory.mjs';
const clone=structuredClone;
export function prepareShiftContinuation(save,{requireObserved=true}={}){
 const state=shiftState(save);
 if(!state.finished||!['legal','witness'].includes(state.decision)||state.used.exit!==true||state.used.ration!==true||state.items.rationReceipt!==1)throw Error('Shift must be completed and ration/exit actually recorded');
 const observed=save.history.filter(e=>e.type==='choice').every(e=>verifyShiftObservation(e.target,e.observation));
 if(requireObserved&&!observed)throw Error('Unobserved legacy choice history needs an explicit migration policy');
 return {version:2,worldId:'hive',chapter:'tithe',source:{kind:'shift-vii',version:1,save:clone(save),observed},seed:{
   identity:state.persona?{kind:'earned-persona',persona:clone(state.persona)}:{kind:'unspecified',persona:null},
   progress:clone(state.progress),decision:state.decision,projection:clone(state.projection),memory:clone(state.memory),
   knownFacts:[...state.facts],optionalKnowledge:Object.keys(state.used).filter(id=>['ivo-home','rem-blackout','witness-risk','registry-deduction'].includes(id)).sort()
 },history:[]};
}
export function validateShiftContinuation(data){
 if(data?.version!==2||data.worldId!=='hive'||data.chapter!=='tithe'||data.source?.kind!=='shift-vii'||data.source.version!==1||!Array.isArray(data.history)||data.history.length!==0)throw Error('Invalid preproduction continuation');
 const expected=prepareShiftContinuation(data.source.save,{requireObserved:data.source.observed!==false});
 if(JSON.stringify(expected)!==JSON.stringify(data))throw Error('Derived seed differs from replay');
 return expected;
}
